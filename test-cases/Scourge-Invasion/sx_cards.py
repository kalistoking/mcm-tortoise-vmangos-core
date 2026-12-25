import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Scourge-Invasion/sx_cards.py"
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


# ==== the floor table: every literal teleport takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "sx_floor.tsv"), "test-cases/Scourge-Invasion/sx_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
TICK = 1.35  # one rows AI tick (1.25-1.35 s)

# the 20101 waypoints of the two cities (the module's walk targets)
SW_WP = [(-8621.02, 775.718), (-8699.78, 715.804), (-8572.44, 687.124), (-8553.13, 829.95), (-8725.09, 876.794), (-8710.36, 913.947), (-8738.43, 1038.88), (-8834.24, 939.656), (-8804.2, 866.889), (-8857.04, 743.277), (-8732.67, 720.986), (-8776.33, 668.764), (-8733.45, 544.848), (-8830.69, 629.289), (-8600.27, 524.857), (-8540.91, 456.259), (-8493.51, 399.895), (-8443.5, 335.986), (-8720.13, 424.901), (-8694.85, 398.677), (-8520.42, 669.659), (-8475.07, 620.802), (-8392.93, 661.199), (-8395.33, 573.952), (-8882.34, 576.688), (-8950.55, 864.324), (-8993.27, 816.028), (-8932.46, 959.647), (-8760.02, 977.563), (-8910.17, 791.012), (-8771.66, 610.01), (-8672.67, 866.159)]
UC_WP = [(1692.48, 612.236), (1665.3, 537.528), (1664.69, 479.597), (1628.55, 479.177), (1629.33, 437.22), (1596.46, 438.191), (1596.65, 423.41), (1550.85, 414.106), (1644.31, 413.056), (1722.57, 368.681), (1727.59, 237.923), (1663.13, 239.439), (1597.25, 372.138), (1645.28, 190.577), (1595.2, 169.716), (1595.31, 108.232), (1465.08, 109.913), (1465.2, 241.899), (1473.35, 365.046), (1437.05, 403.666), (1411.1, 428.79), (1377.59, 438.608), (1343.12, 430.564), (1316.5, 405.4), (1304.77, 368.058), (1290.14, 325.043), (1727.24, 107.836), (1528.94, 240.775), (1611.3, 255.142), (1581.88, 253.31), (1582.13, 226.596), (1609.84, 227.539), (1559.86, 240.449), (1634.53, 240.321), (1597.04, 277.407), (1594.85, 203.468), (1551.08, 196.368), (1551.22, 285.525), (1596.8, 309.93), (1640.69, 284.854), (1417.53, 244.317), (1774.75, 242.726), (1598.51, 66.3619), (1435.03, 398.605), (1494.72, 448.69)]

FS_TXT = "at -8458.3 817.7 auras"  # the create line's place of a monster summoned at the flameshocker point 1243130 (the point's own line is barred by `without`)
POINT_LINE = "seen 20100 "


def q(s):
    return "'" + s.replace(chr(92), chr(92) * 2).replace("'", chr(92) + "'") + "'"


def pick(name, every=1, mx=8):
    n = name.replace("'", "\\'")
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def lua_sx(wps, movegens=False):
    """The card's Lua helpers: the record (the dies-lines by name, the swing state, the pull clocks stamped at PLAYER_REGEN_DISABLED, the `.gps` parse,
    the `.npc aiinfo` reply, the `.event <id>` reply, the quest dialog counters), the bag scan, the follow, the loot, the quest dialog."""
    pts = "trtPts = { " + ", ".join("%g, %g" % p for p in wps) + " } "
    # The `.movegens` reading (only the card that polls it): the place's reply carries the latest stack's point move and its
    # point, and the selection's combat state as the reply lands (a poll reads the reply up to 1 s later, when a fight that
    # began after the reply would already show).
    gp = " trtGP = trtMgP trtGDX = trtMgX trtGDY = trtMgY trtGC = UnitAffectingCombat('target') and true or false" if movegens else ""
    mg = (" if string.find(m, 'movement generators stack:', 1, true) then trtMgH = (trtMgH or 0) + 1 trtMgP = false trtMgX = nil trtMgY = nil end"
          " local _, _, mpx, mpy = string.find(m, 'Point movement to %(X:([%-%d%.]+) Y:([%-%d%.]+)') if mpx then trtMgP = true trtMgX = tonumber(mpx) trtMgY = tonumber(mpy) end") if movegens else ""
    wd = ("function trtwpd(x, y) local b = 1000000 for i = 1, table.getn(trtPts), 2 do local d = math.sqrt((x - trtPts[i]) ^ 2 + (y - trtPts[i + 1]) ^ 2) "
          "if d < b then b = d end end return b end ") if movegens else ""
    return (
        "trtDie = {} trtClk = {} trtEA = {} trtArmN = nil trtGX = nil trtGY = nil trtGZ = nil trtAi = nil trtSwing = nil trtQD = 0 trtGS = 0 trtQT = nil "
        "trtS = nil trtCr = nil trtDT = nil trtPX = nil trtPY = nil trtNc = 0 trtDeb = 0 trtAd0 = nil " + pts
        + "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
        "for _, ev in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
        "'PLAYER_REGEN_DISABLED', 'QUEST_DETAIL', 'GOSSIP_SHOW' }) do trtW:RegisterEvent(ev) end "
        "trtW:SetScript('OnEvent', function() "
        "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
        "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArmN and not trtClk[trtArmN] then trtClk[trtArmN] = GetTime() trtArmN = nil end "
        "elseif event == 'QUEST_DETAIL' then trtQD = trtQD + 1 trtQT = GetTitleText() elseif event == 'GOSSIP_SHOW' then trtGS = trtGS + 1 "
        "else local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
        "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z)" + gp + " end "
        "local _, _, gg, gf = string.find(m, 'GroundZ: ([%-%d%.]+)%s+FloorZ: ([%-%d%.]+)') if gg then trtGG = tonumber(gg) trtGF = tonumber(gf) end "
        "local _, _, ev = string.find(m, 'Event (%d+): ') if ev then trtEA[tonumber(ev)] = (string.find(m, '[active]', 1, true) ~= nil) end "
        "if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end" + mg + " "
        "else local _, _, nm = string.find(m, '^(.+) dies%.') if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDT = GetTime() trtDieT[nm] = trtDT end end end end) end "
        "trtDie = {} trtDieT = {} return 'sx watch' end "
        "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
        "function trtnearpt(px, py, r, tag) if not trtGX then return 'sx ' .. tag .. ' ok=nogps end' end "
        "local d = math.sqrt((trtGX - px) ^ 2 + (trtGY - py) ^ 2) return 'sx ' .. tag .. ' ok=' .. (d <= r and 'yes' or 'no') .. ' d=' .. string.format('%.1f', d) .. ' end' end "
        "function trtwp(tag, r) if not trtGX then return 'sx ' .. tag .. ' ok=nogps end' end local b = 1000000 "
        "for i = 1, table.getn(trtPts), 2 do local d = math.sqrt((trtGX - trtPts[i]) ^ 2 + (trtGY - trtPts[i + 1]) ^ 2) if d < b then b = d end end "
        "return 'sx ' .. tag .. ' ok=' .. (b <= r and 'yes' or 'no') .. ' d=' .. string.format('%.1f', b) .. ' end' end " + wd +
        "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
        "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
        "function trtad() for i = GetNumFactions(), 1, -1 do local _, _, _, _, _, _, _, _, h, c = GetFactionInfo(i) if h and c then ExpandFactionHeader(i) end end "
        "for i = 1, GetNumFactions() do local n, _, _, _, _, v = GetFactionInfo(i) if n == 'Argent Dawn' then return v end end return -1 end "
        "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
        "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = trtNc + 1 else trtNc = 0 end return trtNc >= n end "
        "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'sx loot=none end' end local s = '' "
        "for i = 1, n do local l = GetLootSlotLink(i) s = s .. tostring(l) .. ' ' end CloseLoot() return 'sx loot=' .. n .. ' ' .. s .. 'end' end "
        "function trtacc() if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end return 'none' end "
        "function trtturn(id) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then "
        "for i = 1, GetNumQuestChoices() do local l = GetQuestItemLink('choice', i) if l and string.find(l, 'item:' .. id .. ':', 1, true) then GetQuestReward(i) return 'reward' end end "
        "GetQuestReward(1) return 'reward' end "
        "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
        "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then if GetNumActiveQuests() > 0 then SelectActiveQuest(1) return 'greeting' end return 'none' end "
        "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } if table.getn(a) > 0 then SelectGossipActiveQuest(1) return 'gossip' end end return 'none' end "
        "function trtpage() if (GossipFrame and GossipFrame:IsVisible()) or (QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible()) or "
        "(QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible()) then return 'yes' end return 'no' end "
        "return 'sx helpers'")


SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.gps`, `.list auras`, `.quest status` and `.event <id>` take the server's selection, One")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
GM_ON = [say(".gm on", "FALLBACK, a GM act: One is a GM for the hop"), w(1)]
GM_OFF = [say(".gm off", "One is a player again: no GM"), w(2)]
# (crystal entry, crystal name, quest, quest item, reward item, ender name, ender entry)
CRYSTALS = {"sw": (16431, "Cracked Necrotic Crystal", 9292, 22949, 23123, "Lieutenant Orrin", 16478),
            "uc": (16531, "Faint Necrotic Crystal", 9310, 22950, 23122, "Lieutenant Rukag", 16494)}


def hold_since(var, secs, every=0.5, mx=300, mk=None, c=None):
    """Hold until the client clock `var` is `secs` old (nothing to wait for when the clock was never set: the step goes on)."""
    return until("return %s == nil or GetTime() - %s >= %g" % (var, var, secs), every=every, mx=mx, mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def pick_new(name, mk, mx=24, until_s=None, why="the point's own monster: the other points are 22 yd or more away"):
    """Pick a living unit of the name within 11.1 yd of One (CheckInteractDistance 2) as soon as the client has it; the mark is
    the pick and `trtCr` its client time. One stands 5-10 yd from the point, every other point is 22 yd or more away, so the near
    one is the point's own new monster. `until_s` ends the try that many seconds after `trtS`."""
    n = q(name)
    stop = ("if trtS and GetTime() - trtS > %g then return true end " % until_s) if until_s else ""
    return until(stop + "if UnitName('target') == %s and UnitHealth('target') > 0 and CheckInteractDistance('target', 2) then trtCr = GetTime() return true end "
                 "TargetByName(%s, true) return false" % (n, n), every=0.5, mx=mx, mk=mk,
                 c="the %s within 11.1 yd of One is picked as soon as it is in the client (%s); the mark is the create, to 0.5 s" % (name, why))



def pick_at_point(name, mk, px, py, r=5.0, mx=150, until_s=None):
    """Pick the point's new monster of the name at its create, later in an event: by then the walkers of the other points roam
    the city and a guard's fight brings them by, and the corpse of the point's first monster may lie by One (the client drops
    a unit from the selection when it dies, so the Kill's `.npc delete` can find no selection). TargetByName takes the
    nearest unit of the name, dead or alive, so the pick checks what it got:
    - a corpse within 11.1 yd is removed (`.npc delete` on the selection, a tick after the name pick set it), so it never
      stands nearer than the new monster;
    - a living one within 11.1 yd counts only at full health, out of any fight, and with its `.gps` reply within `r` yd of
      the point (px, py): the new monster at its create, its first few yards at a walk included; any other is a walker of
      another point (i1-20261123-151209: a walker of the point 30 yd off, in a guards' fight, was picked 6.2 yd off before
      the point's create and judged as its monster; i3-20261123-160458: the first monster's corpse 1.6 yd off was the nearest
      Flameshocker for the whole window and the new one was never picked).
    `trtCr` is the client time the picked unit was first in reach and well (the reply comes a tick later); the line
    records the distance, the reads that passed over a living one and the corpses removed. `until_s` ends the try that many seconds after `trtS`."""
    n = q(name)
    stop = ("if trtS and GetTime() - trtS > %g then return true end " % until_s) if until_s else ""
    code = (stop
            + "if trtPq then if trtGX then local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
            "if d <= %g then trtCr = trtPq trtPd = d return true end trtRj = trtRj + 1 "
            "elseif GetTime() - trtPq < 2 then return false end trtPq = nil trtGX = nil TargetByName(%s, true) return false end "
            "if UnitName('target') == %s and CheckInteractDistance('target', 2) then "
            "if UnitHealth('target') <= 0 then SendChatMessage('.npc delete', 'SAY') trtPdel = trtPdel + 1 return false end "
            "if UnitHealth('target') == UnitHealthMax('target') and not UnitAffectingCombat('target') then trtPq = GetTime() trtGX = nil SendChatMessage('.gps', 'SAY') return false end "
            "trtRj = trtRj + 1 end TargetByName(%s, true) return false") % (px, py, r, n, n, n)
    return [lua("trtCr = nil trtPq = nil trtPd = nil trtRj = 0 trtPdel = 0 return 'sx %s armed'" % mk, "armed: the pick's reads"),
            until(code, every=0.5, mx=mx, mk=mk,
                  c="FALLBACK, a GM read and act: the %s nearest One by name, a corpse within 11.1 yd removed by `.npc delete`, a living one taken only at full health, "
                    "out of any fight and %g yd or less from its point by its `.gps` reply; the mark is the pick, `trtCr` the time it was first in reach" % (name, r))]

# Argent Dawn (529) in Faction.dbc: base 200 for every race (race mask 1023), so a faction first listed by the kill counts
# from 200. A Human's Diplomacy (+10 % reputation, aura 156) is added by Player::CalculateReputationGain, which rounds
# (`round_float`, Player.cpp:7990): +50 reads +55 (i1-20261121-204238: d=206 from an unlisted faction). round_float draws a
# half at random (`urand(0, 1) ? floor : ceil`, Util.h:200), so +5 reads +5 or +6 on a Human, both modes: one run's two kills
# read +5 and +6 (i3-20261122-220738 22:10:49.754 and 22:17:08.548), a C++ run's +6 and +5 (i1-20261122-122147).
AD_BASE = 200


def ad_read(gain):
    """The Argent Dawn standing against the Setup's: the line carries the change, the gain the lead's race gets, and ok."""
    lo = gain * 110 // 100
    rem = gain * 110 % 100
    hi = lo + 1 if rem >= 50 else lo
    if rem > 50:
        lo = hi
    return lread("ad", "local a = trtad() local b = trtAd0 or -1 if b < 0 then b = %d end if a < 0 then return 'sx ad d=na end' end "
                       "local lo, hi = %d, %d if UnitRace('player') == 'Human' then lo, hi = %d, %d end local d = a - b "
                       "return 'sx ad ok=' .. ((d >= lo and d <= hi) and 'yes' or 'no') .. ' d=' .. d .. ' want=' .. lo .. (hi > lo and ('-' .. hi) or '') .. ' end'"
                       % (AD_BASE, gain, gain, lo, hi),
                 "the Argent Dawn standing against the Setup's (a faction not listed at the Setup stands at its base %d, Faction.dbc 529; "
                 "a Human gains 10 %% more, a half rounded up or down at random)" % AD_BASE, wait=0.5)


def a5_poll(tag, px, py, r=7.0):
    """A5 in the client: the selected subject's place by `.gps` every 0.5 s from its pick; `trtMv0` is the first reply more than
    `r` yd from the point (px, py) it was made at: its first run. A summoned attacker first wanders a few yards at a walk (the
    default movement, wire `move 16383 walk to` 0.6-3.5 yd at the create, i1-20261121-172725), which this distance leaves out;
    the module's run covers the `r` yd in under 1 s (7.7 yd/s). The `sx a5 run` line is written at that reply's poll, so the
    card reads its time against the create's own line on the wire (the pick may lag the create when another unit stood nearer
    One); the seconds from the pick are recorded in it."""
    return [lua("trtGX = nil trtMv0 = nil return 'sx a5 armed'"),
            until("if not trtCr then return true end if trtGX then if math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) > %g then trtMv0 = GetTime() return true end trtGX = nil end "
                  "if GetTime() - trtCr > 12 then return true end SendChatMessage('.gps', 'SAY') return false" % (px, py, r), every=0.5, mx=28,
                  c="FALLBACK, a GM read: the subject's place every 0.5 s (the selection, no other pick) until it is %g yd from its point, at most 12 s from the pick" % r)] +         lread(tag, "if trtMv0 and trtCr then return 'sx a5 run dt=' .. string.format('%.2f', trtMv0 - trtCr) .. ' end' end "
                   "return 'sx a5 ok=none end'", "A5: the first reply %g yd off the point, written at its poll; the seconds from the pick are recorded" % r, wait=0.5)


def a4_poll(name):
    """A4 in the client: the walking subject's place by `.gps` and its movement by `.movegens` every 1 s, One hopping after it.
    A run is the module's point move (`MovePoint` to a waypoint, the `.movegens` line "Point movement to"); its end is the first
    reply whose `.movegens` lists no point move after replies that did, out of any fight, the run read over 20 yd. At a leg's
    end the walker takes up its default movement and wanders back toward its summon spot at a walk, so it never stands still
    (i1-20261121-172725 17:31:52.990), and its speed is no end either: a run up the winding, climbing street covered 2.1 yd in
    one second mid-run (i1-20261123-165304 16:57:54.56; the wire's run to -8552.9 832.6 107.3 took 24.6 s from 16:57:43.204),
    and a speed rule read that second as the end, 63.6 yd from a waypoint. The `.movegens` replies read are counted (`mg=` in
    the a4f line): with none, no run can be seen. The `.movegens` read is the one whose reply came before the `.gps` reply
    (both are sent in that order each poll; `trtGP` is taken at the `.gps` reply), so a late reply pairs with its own place.
    A fight (a guard pulled it, A10) stops a run short of its waypoint, and its evade home is no run: while the subject is in
    combat, and after it until a reply out of combat with no point move, nothing counts; the next run counts from zero (the walk
    picks again 2-15 s after the evade). i1-20261121-204238: a guard took the walker at 20:47:01, 6 s into its run. The fights
    seen are counted in the a4f line. The combat state is the one at the reply (`trtGC`, taken as the `.gps` reply lands), not
    at the poll that reads it up to 1 s later.
    A fight that comes in a run's last second does not hide its end. At its end a walker joins a fight in its sight at once: it
    takes on a guard that strikes another of its kind from beyond 20 yd (the AI's MoveInLineOfSight), and the guards within
    30 yd take it on (TriggerGuardsReaction, every 2 s). i1-20261123-174138: the last run reply at 17:47:13.29 stood 2.9 yd
    from the run's point (-8550.9 829.0), the wire's run ended at 17:47:13.685 (the default walk home began) and the walker
    attacked a guard 55 yd off at 17:47:13.979; the next reply was in the fight, and the run was lost. So when the first reply
    with no point move after a run's replies is in a fight, the run's last reply was out of it and stood within 4 yd of the run's
    own point (the `.movegens` line's X and Y), the end lies on those last yards whether the walker arrived or the fight cut
    them, and its distance from the nearest waypoint is at most the point's distance plus those yards; when that bound is 9 yd
    or less it is judged (`cut=` in the a4 and a4f lines), otherwise the fight is sat out as above. A fight that cuts a run
    further from its point (i1-20261123-173110: 15 yd short, by a patroller 78 yd off) leaves that run unjudged.
    A reply more than 20 yd from the one before (the replies come 1 s apart, a run covers 7.7 yd/s) is no run but a relocation:
    a walker a guard's fight left far from its home is put back at its summon spot after the evade (i1-20261123-151209: a walker
    stood still out of combat at -8623.9 779.5 after its fight, and at 15:18:18 it was at its own point, 135 yd off, in one
    second). It drops the run so far, One hops to it at once, and the count is in the a4f line. Without a pick (`trtCr`) nothing
    is polled: the selection is then no walker of this point."""
    n = q(name)
    return [lua("trtGX = nil trtPX = nil trtMv = 0 trtLost = nil trtA4F = nil trtA4C = nil trtA4N = 0 trtCh = 0 trtRel = 0 trtMgH = 0 trtMgP = nil trtRun = nil "
                "trtGC = nil trtLX = nil trtLY = nil trtLDX = nil trtLDY = nil trtCut = nil return 'sx a4 armed'", "armed: the run's reads"),
            until("if not trtCr or UnitName('target') ~= %s or UnitHealth('target') <= 0 then trtLost = true trtGX = nil return true end "
                  "if trtGX then local p = trtGP local c = trtGC "
                  "if c and not trtA4C and p == false and trtRun and trtMv >= 20 and trtLDX and math.sqrt((trtGX - trtLX) ^ 2 + (trtGY - trtLY) ^ 2) <= 20 then "
                  "local k = math.sqrt((trtLX - trtLDX) ^ 2 + (trtLY - trtLDY) ^ 2) "
                  "if k <= 4 and trtwpd(trtLDX, trtLDY) + k <= 9 then trtCut = k trtGX = trtLDX trtGY = trtLDY trtA4F = false return true end end "
                  "if c then if not trtA4C then trtA4N = trtA4N + 1 end trtA4C = true trtMv = 0 trtRun = nil end "
                  "if trtPX then local d = math.sqrt((trtGX - trtPX) ^ 2 + (trtGY - trtPY) ^ 2) "
                  "if d > 20 then trtRel = trtRel + 1 trtMv = 0 trtRun = nil trtCh = 0 SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGZ + 0.5), 'SAY') "
                  "else if d >= 4 then trtCh = trtCh + 1 if trtCh >= 3 then trtCh = 0 SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGZ + 0.5), 'SAY') end end "
                  "if trtA4C then if p == false and not c then trtA4C = nil trtMv = 0 trtRun = nil end "
                  "elseif p == true then trtRun = true trtMv = trtMv + d trtLX = trtGX trtLY = trtGY trtLDX = trtGDX trtLDY = trtGDY "
                  "elseif p == false and trtRun then if trtMv >= 20 then trtA4F = false return true end trtRun = nil trtMv = 0 end end end "
                  "trtPX = trtGX trtPY = trtGY trtGX = nil end trtMgP = nil SendChatMessage('.movegens', 'SAY') SendChatMessage('.gps', 'SAY') return false" % n,
                  every=1, mx=90, c="FALLBACK, GM reads and hops: the subject's movement (`.movegens`) and place (`.gps`) every 1 s (the selection) until a run's end is read, at most 90 s; One hops to its last place every 3 moving seconds, so it stays in his sight (a player's FollowUnit is refused on a creature); a lost selection ends it")]


# The floor under a moving unit, from its `.gps` reply: the highest of its z, the FloorZ and the GroundZ when that is at most 8 yd
# above it. A running unit's z is its spline's, a straight line between its points that can run under the floor (the Stormwind
# horror's runs out of the Cathedral's crypt are two-point lines through the floor: i1-20261122-142837 14:31:59.475, z 105.61
# under FloorZ 106.52), and a hop onto that z falls through it. A FloorZ within 2 yd of the unit's z is the WMO floor it stands
# on, and the GroundZ above it is then the terrain over that building, never its floor: the Stormwind horror on the crypt's
# stairway reads Z 88.05, FloorZ 87.32, GroundZ 92.40 (i1-20261123-034515 03:48:53.054), and a hop onto the GroundZ there
# lands in the terrain's hole over the stairway and falls to the floor under it.
FLOOR_H = ("local h = trtGZ if trtGF and trtGF > h then h = trtGF end "
           "if trtGG and trtGG > h and trtGG - trtGZ <= 8 and not (trtGF and trtGF > -100000 and math.abs(trtGZ - trtGF) <= 2) then h = trtGG end ")


def hop_to(test, tag, what, toward=None, still=False, off=2.5, floor=False, run_first=False, settle=1.5):
    """One hops to the live spot of the selected unit, `off` yd from it (toward the place `toward` when given), so a swing or a
    click that follows is in reach: `.gps` reads the selection's place and `.go xyz` lands him there (the server's own z, plus
    0.5 yd). A walker's place goes stale at a run (7.7 yd/s), so with `still` the hop waits for two replies 0.5 s apart less than
    2 yd apart (a stop, or the walk back between its legs at 2.5 yd/s); while it runs One hops to its last place every 2 s, so it
    never leaves his sight (the client drops a unit, and the selection with it, out of sight; a player's FollowUnit is refused on
    a creature, ERR_INVALID_FOLLOW_TARGET). `test` is the Lua test that the selection is the unit.
    With `floor` every hop lands on the unit's own x/y on the floor the reply names under it (`FLOOR_H`), never `off` yd away: the
    reply's floor is the floor at the unit's place only (i1-20261122-145309 14:56:42.976: a hop 2.5 yd east of the Undercity
    horror at its z -10.3 went into a step whose floor is -7.12, and One fell 60 yd). With `run_first` a stop counts only after a
    run was seen (a reply 2 yd or more from the one before), so a try after a failed pull waits for the end of the next run, not
    the walk home it is in."""
    if still and floor:
        rd = [lua("trtCh = 0 trtRn = %s trtGX = nil trtGG = nil trtGF = nil trtHX = nil return 'sx %s chase armed'" % ("false" if run_first else "true", tag)),
              until("if not (%s) then return true end if trtGX and trtGG then %s"
                    "if trtHX then if math.sqrt((trtGX - trtHX) ^ 2 + (trtGY - trtHY) ^ 2) < 2 then if trtRn then trtHX = trtGX trtHY = trtGY trtHZ = h return true end "
                    "else trtRn = true end end trtCh = trtCh + 1 if trtCh >= 4 then trtCh = 0 "
                    "SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, h + 0.5), 'SAY') end "
                    "trtHX = trtGX trtHY = trtGY trtHZ = h trtGX = nil trtGG = nil trtGF = nil end "
                    "SendChatMessage('.gps', 'SAY') return false" % (test, FLOOR_H), every=0.5, mx=90,
                    c="FALLBACK, a GM read and hops: the place of %s and the floor under it every 0.5 s (the selection) until it runs no more%s, at most 45 s; "
                      "while it runs One hops onto it, on that floor, every 2 s" % (what, " after a run" if run_first else ""))]
    elif still:
        rd = [lua("trtCh = 0 return 'sx %s chase armed'" % tag),
              until("if not (%s) then return true end if trtGX then if trtHX and math.sqrt((trtGX - trtHX) ^ 2 + (trtGY - trtHY) ^ 2) < 2 then "
                    "trtHX = trtGX trtHY = trtGY trtHZ = trtGZ return true end trtCh = trtCh + 1 if trtCh >= 4 then trtCh = 0 "
                    "SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGZ + 0.5), 'SAY') end "
                    "trtHX = trtGX trtHY = trtGY trtHZ = trtGZ trtGX = nil end "
                    "SendChatMessage('.gps', 'SAY') return false" % test, every=0.5, mx=90,
                    c="FALLBACK, a GM read and hops: the place of %s every 0.5 s (the selection) until it runs no more, at most 45 s; while it runs One hops to it every 2 s" % what)]
    else:
        rd = [say(".gps", "FALLBACK, setup: the place of %s (`.gps` reads the selection)" % what),
              until("if trtGX then trtHX = trtGX trtHY = trtGY trtHZ = trtGZ return true end return false", every=0.25, mx=40, c="the `.gps` reply, up to 10 s")]
    if floor:
        off = 0
    if toward:
        aim = "local dx = %g - trtHX local dy = %g - trtHY local d = math.sqrt(dx * dx + dy * dy) if d < 0.1 then dx = 1 dy = 0 d = 1 end " % toward
    else:
        aim = "local dx = 1 local dy = 0 local d = 1 "
    go = ("if (%s) and trtHX then %sSendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtHX + dx / d * %g, trtHY + dy / d * %g, trtHZ + 0.5), 'SAY') "
          "return 'sx %s hop=sent end' end return 'sx %s hop=none end'" % (test, aim, off, off, tag, tag))
    where = ("onto %s, on the floor under it" % what) if floor else ("%g yd from %s" % (off, what))
    return ([lua("trtGX = nil trtHX = nil return 'sx %s armed'" % tag), mark(tag)] + rd
            + [lua(go, "FALLBACK, setup: One hops %s, the shortest legal way into reach (the runner's click and swing never walk)" % where), w(settle), mark(tag + "e")])


def swing_pull(key="p", mx=20):
    """The pull as a player makes it, after a hop into reach: the hold turns One to the unit, the swing starts once after the turn,
    and the pull's clock is the client's PLAYER_REGEN_DISABLED (armed by the caller)."""
    return [FACE_ACT, A({"melee": True}, "One holds melee with the unit: turned to it and in reach; the swing is his own"), w(0.7),
            lua("return 'sx swing ' .. trtswing()", "the swing starts once, in reach, after the turn"),
            until("return trtClk.%s ~= nil" % key, every=0.5, mx=mx, c="the pull: One's swing lands and his combat starts, at most %g s; the clock is the client's" % (mx / 2.0)),
            lua("trtArmN = nil if trtClk.%s then return 'sx %s client' end return 'sx %s none'" % (key, key, key), "the clock was set by the client at the pull")]


def pull_tries(test, pick_code, tag, what, key="p", tries=3, per_try=12):
    """The pull of a walker, up to `tries` times: each try waits for the end of a run, hops onto the unit on the floor under it
    (`hop_to` with `floor`), turns, holds melee and swings, and gives the swing `per_try` / 2 s to start One's combat. A run's end
    is the only time the horror is sure to stand on a floor: from there it walks home to its point, and the Stormwind point stands
    in the Cathedral's crypt, off the navmesh, so that walk is a two-point line through the floor (i1-20261122-142837 14:32:00.008,
    106.75 down to 72.1 over 109 yd): a swing 3 s into it never landed (One held melee 3.2-4.6 yd off for 10 s, no melee line, `sx p
    none`). A later try waits for the next run's end. Every try is skipped once the pull's clock is set; the last line says whether it was.
    A swing the horror's Aura of Fear cuts (the fear lands in the frame of the swing, One flees and the melee hold walks him back
    with no swing: i1-20261123-034515 03:49:10.448) is pressed again 1.5 s after the last one while One does not swing, within the
    try's `per_try` / 2 s. Each swing records whether the unit was in a fight already (`trtPF`, a guard's pull, A10: the horror
    keeps the guard as its victim and the escorts attack the guard, i1-20261123-034515 03:49:27.187 `target 16382 -> 68`); the
    last line carries it."""
    gate = "trtClk.%s == nil and " % key
    acts = []
    for k in range(tries):
        t = tag if k == 0 else "%s%d" % (tag, k + 1)
        if k:
            acts += [A({"melee": False}, "the last try's melee hold ends before the hop: the next try holds it again on the floor"),
                     until(("if trtClk.%s then return true end " % key) + pick_code, every=0.5, mx=20,
                           c="try %d: %s is picked again by name (skipped once the pull's clock is set)" % (k + 1, what))]
        acts += hop_to(gate + "(" + test + ")", t, what, still=True, floor=True, run_first=k > 0, settle=0.5)
        acts += [FACE_ACT, A({"melee": True}, "One holds melee with %s: turned to it and in reach; the swing is his own" % what),
                 lua("if trtClk.%s == nil then trtSwT = GetTime() trtPF = UnitAffectingCombat('target') and 'yes' or 'no' return 'sx swing ' .. trtswing() .. ' fight=' .. trtPF end return 'sx swing skip'" % key,
                     "the swing starts, in reach, after the turn (skipped once the pull's clock is set); whether the unit fights already is recorded"),
                 until(("if trtClk.%s ~= nil then return true end " % key) +
                       "if not trtSwing and GetTime() - (trtSwT or 0) >= 1.5 then trtSwT = GetTime() trtPF = UnitAffectingCombat('target') and 'yes' or 'no' trtswing() end return false",
                       every=0.5, mx=per_try,
                       c="try %d: One's swing lands and his combat starts, at most %g s; a swing a fear cut is pressed again 1.5 s after the last while he does not swing; the clock is the client's" % (k + 1, per_try / 2.0))]
    acts += [lua("trtArmN = nil if trtClk.%s then return 'sx %s client fight=' .. tostring(trtPF) .. ' end' end return 'sx %s none'" % (key, key, key),
                 "the clock was set by the client at the pull; whether the unit fought already at the last swing")]
    return acts


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'sx ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=40, c="the `.npc aiinfo` reply, up to 10 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, tag="ai"):
    return [E(cls, "chat", any_=ROWS_AI, after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world) or %s (the rows world); neither, and the world cannot be judged" % (who, cls, " / ".join(ROWS_AI))),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def auras_read(tag, who):
    return [mark(tag), say(".list auras", "FALLBACK, a GM read: %s's auras as the server holds them" % who), w(2), mark(tag + "e")]


def info_read(tag, ev):
    return [mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: the event as the server holds it"), w(1.5), mark(tag + "e")]


def info_checks(tag, ev):
    return [E("Event %d: " % ev, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="G2: `.event %d` answers (the premise: the event is known)" % ev),
            F(" [active]", "chat", after=tag, before=tag + "e", premise=True,
              quote="G2: the event %d is not active before the card (an active event is a dirty world: attackers may stand anywhere and guards may be gone, A12); otherwise cannot judge, and the Restore still runs" % ev)]


def del_loop(name, mx=60):
    """`.npc delete` on every unit of the exact name, sent only while such a unit is the selection."""
    return [lua("trtDm = 0 trtDl = nil trtDn = 0 return 'sx del armed'"),
            until("if trtDl and GetTime() - trtDl < 0.7 then return false end "
                  "if UnitName('target') == %s then SendChatMessage('.npc delete', 'SAY') trtDl = GetTime() trtDn = trtDn + 1 trtDm = 0 ClearTarget() return false end "
                  "trtDm = trtDm + 1 TargetByName(%s, true) if trtDm >= 4 then return true end return false" % (q(name), q(name)), every=1, mx=mx,
                  c="FALLBACK, a GM act: `.npc delete` on every %s and corpse of the card, picked by exact name (sent only while one is the selection), at most %d s" % (name, mx)),
            lua("return 'sx del %s n=' .. trtDn .. ' end'" % name.replace(" ", "_"))]


def g4_tail(evs, base="trtE"):
    """G4: the event is read 150 s after its stop and stopped again if it is active (core note 1): the read recorded, never judged."""
    a = [until("return %s == nil or GetTime() - %s >= 152" % (base, base), every=2, mx=90, c="150 s after the stop, the next game-event pass has had its turn")]
    c = []
    for ev in evs:
        t = "g4%d" % ev
        a += [lua("trtEA[%d] = nil return 'sx g4 armed'" % ev), mark(t), say(".event %d" % ev, "FALLBACK, a GM read: G4, whether the event is active again after its stop"), w(1.5),
              lua("if trtEA[%d] then SendChatMessage('.event stop %d', 'SAY') return 'sx g4 ev%d active=yes end' end return 'sx g4 ev%d active=no end'" % (ev, ev, ev, ev),
                  "FALLBACK, a GM act: an event that is active again is stopped a second time (core note 1)"), w(3.6), mark(t + "e")]
        c.append(E("sx g4 ev%d active=" % ev, "lua", after=t, before=t + "e", mn=1,
                   quote="G4 (recorded, never judged): `.event %d` 150 s after the stop reads active or not; active again is core note 1 (the stop does not stick), and the card stops it once more" % ev))
    return a, c


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, trash, party, covers, absent=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail = setup_why, header, expect_fail
        self.trash, self.trash_why = trash
        self.party, self.covers, self.absent = party, covers, absent or []
        self.timeout = timeout_of(est)


def setup_step(spot, evs, extra_events=(), why="", pre=(), movegens=False, early=()):
    """Setup: a GM for the hop only, god mode, the helpers, the premises (the events not active), the Argent Dawn standing, then a player again with 2 s of settling."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5), lua(lua_sx(SW_WP if spot[0] == "sw" else UC_WP, movegens), "the card's Lua helpers: the record of the dies-lines, the `.gps` parse, the swing and pull clocks, the quest dialog counters"),
            lua("return trtwatch()", "the record is armed"), SELF, w(0.5),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            mark("g0"), say(FLOOR.go(0, spot[1], spot[2], spot[3], spot[4]), "FALLBACK, setup: the hop to the spot (the floor is the server's, sx_floor.tsv)"), w(8), mark("g0e")]
    chk = []
    for ev in evs:
        acts += info_read("v%d" % ev, ev)
        chk += info_checks("v%d" % ev, ev)
    for ev in extra_events:
        acts += [say(".event start %d" % ev, "FALLBACK, a GM act: the quest enders' event %d is started by hand (the ender is the module's reward path)" % ev), w(1.5)]
    acts += list(early)
    acts += [lua("trtAd0 = trtad() return 'sx ad0=' .. trtAd0 .. ' end'", "recorded: the Argent Dawn standing before the card (-1 = the faction is not listed yet)"), w(0.5)]
    acts += list(pre)
    acts += GM_OFF
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, the hop to the spot, the events not active, then One a player again", acts, chk, control=True, timeout=160)


def quest_clean(qt, qitem, ritem, where):
    """The crystal's quest and its two items are taken off One (the quest is not repeatable, C10): the Restore does it, and the
    Setup does it too, so a run cut short after its Restore (the last step's click) leaves the next run a clean character."""
    return [lua("local n = trtcount(%d) if n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') end return 'sx rwd n=' .. n .. ' end'" % (ritem, ritem), "FALLBACK, a GM act (%s): the reward item is taken out of the bags" % where), w(1),
            lua("local n = trtcount(%d) if n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') end return 'sx qit n=' .. n .. ' end'" % (qitem, qitem), "FALLBACK, a GM act (%s): the quest's source item is taken out, if it is there" % where), w(1),
            SELF, w(0.5), say(".quest remove %d" % qt, "FALLBACK, a GM act (%s): the quest is not repeatable (C10): its state is cleared" % where), w(1.5)]


def restore_names(names):
    out = []
    for n in names:
        out += del_loop(n)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
# sx-sw-flameshocker

FL_ANC = "target 16383 -> player ["
# One line per cast, at One, the Flameshocker's victim (the area Revenge writes a hit line for each unit in its reach)
FL_REV = "start 28323 by 16383 at player ["
FL_TOUCH = "start 28314 by 16383 at player ["


def gm_stop(ev, back=None):
    """The event stop read as a GM: the spawn points are invisible to a player (flags_extra 0x80), so One is a GM for the stop's
    `gone` lines, then a player again before any pick by name (a GM's pick could take a point, whose `.npc delete` would delete a
    world row). `back` is the hop to the card's spot first; the mark `eh` is the arrival."""
    a = [lua("trtE = GetTime() return 'sx e stamp'"), say(".gm on", "FALLBACK, a GM act: a GM sees the spawn points, a player never does (flags_extra 0x80)"), w(1)]
    if back:
        a += [say(back, "FALLBACK, a GM act: the hop back to the spot, where the event's points are"), mark("eh"), w(8)]
    else:
        a += [w(2)]
    a += [mark("e"), say(".event stop %d" % ev, "FALLBACK, a GM act: the event stops (the card started it; a second stop of a stopped event is harmless)"), w(3.6), mark("ee"),
          say(".gm off", "One is a player again: the removals below pick by name and never see a point"), w(2)]
    return a


def flameshocker_card():
    spot = ("sw", -8467.9, 820.3, 81.611, "10 yd east of the flameshocker point 1243130 at (-8458.27, 817.698, 81.61); the other points are 29 yd or more away")
    back = FLOOR.go(0, spot[1], spot[2], spot[3], spot[4])
    setup = setup_step(spot, [129], movegens=True, early=[
        lua("trtAdB = trtad() return 'sx adb=' .. trtAdB .. ' end'", "recorded: the Argent Dawn standing the lead came with (the last step puts it back)"), w(0.5),
        say(".modify rep 529 200", "FALLBACK, setup: the Argent Dawn standing to its base 200: a kill adds to it only up to Honored, which earlier runs pass"), w(1)])
    # ---- Fight: the event starts and its point's Flameshocker is pulled before its first run (5 s after the create, the C++ move
    # timer), in one step: the runner holds a step after its last action to cover its windows, so a separate Start step ended 3.3 s
    # later and the pull came after the walker had left (i1-20261121-172725: `sx p none`). The attackers never take a player up by
    # sight (the AI's MoveInLineOfSight returns for players), so One swings first.
    a = [mark("sm"), say(".event start 129", "FALLBACK, a GM act: the event starts by hand"), lua("trtS = GetTime() trtCr = nil return 'sx s stamp'"),
         pick_new("Flameshocker", "cr", mx=24),
         lua("trtArmN = 'p' trtSwing = nil trtDeb = 0 return 'sx p armed'", "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED)"),
         mark("pm", "the windows hang on the Flameshocker's first target line")]
    a += hop_to("UnitName('target') == 'Flameshocker' and UnitHealth('target') > 0", "hp", "the Flameshocker", toward=(spot[1], spot[2]))
    a += swing_pull("p", mx=20)
    a += [lua("if trtSwing then AttackTarget() end return 'sx swing off'", "One stops swinging after the pull: Touch needs only a victim, and the health stays over 50 % for the Revenge step")]
    a += aiinfo_read("the flameshocker")
    a += auras_read("au", "the flameshocker")
    a += [until("local n = 0 for i = 1, 16 do if UnitDebuff('player', i) then n = n + 1 end end if n > trtDeb then trtDeb = n end return trtClk.p == nil or GetTime() - trtClk.p >= 32",
                every=0.5, mx=100, c="32 s from the pull (three Touch casts have their windows); One's debuffs are counted every 0.5 s")]
    a += lread("deb", "return 'sx deb max=' .. trtDeb .. ' end'", "recorded: the most debuffs One carried (the stun of Touch among them)", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends"), mark("fe")]
    c = [E("event started 129", "chat", after="sm", within=3, mn=1, premise=True, quote="G2: `.event start 129` answers `event started 129` (the event was off); a refusal and the step cannot be judged"),
         E(FS_TXT, "wire", after="sm", within=6.85, without=[POINT_LINE], mn=1,
           quote="P1: a monster is created at the point 1243130 (-8458.27 817.698) within 6.85 s of the start: the first check 2-5 s after the point spawns, plus one rows tick (1.35 s) and 0.5 s of slack; no other point is within 29 yd"),
         F(FS_TXT, "wire", after="sm", within=1.5, without=[POINT_LINE], quote="P1: no create at the point before 1.5 s (the first check is at 2 s, less 0.5 s of slack)"),
         E("seen 16383 ", "wire", after="sm", within=6.85, mn=1, quote="P1: the created monster is a Flameshocker 16383"),
         E("sx hp hop=sent", "lua", after="hp", before="hpe", mn=1, premise=True, quote="One hopped into reach of the picked Flameshocker; otherwise the fight cannot be judged"),
         E("sx p client", "lua", after="pm", before="fe", mn=1, premise=True, quote="the pull happened and its clock is the client's; otherwise the fight cannot be judged"),
         E(FL_ANC, "wire", after="pm", before="fe", mn=1, quote="A8: the Flameshocker attacks One back (the first `target 16383 -> player` line, which every window below hangs on; the 1.5 s of the SHEET is not read: the swing's start is the client's)"),
         E("spell 28314 by 16383", "wire", anchor=FL_ANC, after="pm", plus=0, within=6.85, mn=1,
           quote="F2: Flameshocker's Touch 28314 first within 6.85 s of its first target line (the C++ timer is 5 s from its first victim, plus one rows tick and 0.5 s of slack; an instant cast, no lost tries)"),
         F("spell 28314 by 16383", "wire", anchor=FL_ANC, after="pm", plus=0, within=4.2, quote="F2: no Touch before 4.5 s (4.2 s, the window less 0.3 s)"),
         E("spell 28314 by 16383", "wire", anchor=FL_ANC, after="pm", plus=0, within=18.2, mn=2, quote="F2: a second Touch within 18.2 s (the first window plus a repeat of 5-10 s, plus a tick and 0.5 s)"),
         E("spell 28314 by 16383", "wire", anchor=FL_ANC, after="pm", plus=0, within=29.55, mn=3, quote="F2: a third Touch within 29.55 s (two repeats of 5-10 s, each with a tick and the slack)"),
         E("Flameshocker hits you", "combat", any_=["Flameshocker crits you", "Flameshocker misses you"], after="pm", before="fe", mn=1, quote="A7: the Flameshocker swings at One (the combat log; melee is not in the wire)"),
         F("sx deb max=0 end", "lua", after="deb", before="debe", quote="F3: One carries a debuff while Touch lands (the stun; its name is not read, the count is recorded in the line)"),
         E("Flameshocker's Touch", "combat", after="pm", before="fe", mn=0, mx=1000, quote="F3 (recorded): the damage lines of Touch, if any (module defect 4: its script effect has no handler)")]
    c += aiinfo_checks("FlameshockerAI", "the flameshocker")
    c.append(E("id: 28330 ", "chat", after="au", before="aue", mn=1, quote="F1: the visual 28330 is on the flameshocker (`.list auras` on it)"))
    fight = Step("Fight", "Start and fight: the event begins and the point's Flameshocker appears; One hops to it and pulls it before its first run; "
                 "it swings and casts Flameshocker's Touch on the C++ timers; the stun is on One; the AI class and the aura are read", a, c, timeout=220)

    # ---- Revenge
    # The Revenge timer counts only while the Flameshocker has a victim (the AI returns early without one), so One stays in its reach
    # through the step: `.damage` from out of reach also starts One's own swing at it (the command's damage goes through the core's
    # attack start), refused for range (i1-20261121-172725 17:30:22), and a Flameshocker without One as its victim casts no repeat.
    a = [mark("rv"), FACE_ACT, A({"melee": True}, "One holds melee with the Flameshocker: turned to it and in its reach, so it keeps him as its victim"), w(1),
         lua("if UnitName('target') == 'Flameshocker' and UnitHealth('target') > 0 and CheckInteractDistance('target', 3) then SendChatMessage('.damage ' .. math.floor(UnitHealthMax('target') * 0.6), 'SAY') return 'sx dmg sent end' end return 'sx dmg none end'",
             "FALLBACK, a GM act: `.damage` of 60 % of the Flameshocker's maximum health on the selection (it is the selection since the pull, within 9.9 yd; One has not swung since the pull)"),
         until("return UnitName('target') == 'Flameshocker' and UnitHealth('target') > 0 and UnitHealth('target') < UnitHealthMax('target') * 0.5", every=0.5, mx=16, mk="h",
               c="the read of the health under 50 %, at most 8 s; the mark is the drop, to 0.5 s"),
         lua("trtH = GetTime() return 'sx h stamp'"), hold_since("trtH", 36, mx=110, c="36 s from the drop: the first Revenge, its repeat and a repeat that met a Touch have their windows"), mark("he")]
    # A Revenge falls due in the same update as a Touch now and then: the AI casts Touch first, and the Revenge's CastSpell (not
    # triggered) is refused while the instant Touch is the current spell until the next update (spell in progress, nothing on the
    # wire), and its timer is drawn again all the same (SHEET item 9; the rows re-arm the same way). That Revenge is lost and the
    # next comes 12-15 s later, so each window below takes a Touch of the Flameshocker at One in its place, and a clause of its own
    # asks for the Revenge that follows.
    c = [E("sx dmg sent", "lua", after="rv", before="he", mn=1, premise=True, quote="the `.damage` went to the Flameshocker in reach; otherwise (it left One) Revenge cannot be judged"),
         E("spell 28323 by 16383", "wire", any_=[FL_TOUCH], after="h", within=4.35, mn=1, quote="F4: Revenge 28323 first within 4.35 s of the health drop (the C++ timer is 2 s from the drop, 1.5-3.85 s with a tick and the slack, plus the 0.5 s of the poll), or a Touch at One in that window (a Revenge due in the update that casts Touch is refused and drawn again, SHEET item 9)"),
         F("spell 28323 by 16383", "wire", after="rv", before="h", quote="F4: no Revenge before the health is under 50 % (module defect 3 is the cast while alive, not its gate)"),
         F("spell 28323 by 16383", "wire", after="h", within=0.9, quote="F4: no Revenge before 1.5 s from the drop (0.9 s from the mark: the mark is up to 0.5 s late)"),
         E(FL_REV, "wire", after="h", within=20.7, mn=1, quote="F4: a Revenge at One within 20.7 s of the drop: the first at 2 s, or, when that one met a Touch, 12-15 s later (with a tick and the slack)"),
         E(FL_REV, "wire", any_=[FL_TOUCH], anchor=FL_REV, after="h", plus=11.5, within=4.85, mn=1, quote="F4: its repeat 11.5-16.35 s after the first Revenge at One (12-15 s with a tick and the slack), or a Touch at One in that window, which takes the repeat's place (SHEET item 9)"),
         E(FL_REV, "wire", anchor=FL_REV, after="h", plus=11.5, within=20.5, mn=1, quote="F4: a repeat at all within 32 s of the first Revenge at One: on time, or 12-15 s after the Touch it met (16.35 s, then 15 s with a tick and the slack)")]
    revenge = Step("Revenge", "Revenge: below half health the Flameshocker casts Revenge 28323, then once more", a, c, timeout=140)

    # ---- Kill: One's own kill in his reach (the loot is read after the Restore, where a corpse with nothing on it cannot cut the card short)
    a = [lua("trtD0 = trtDie['Flameshocker'] or 0 trtMiss = 0 trtSm = false trtSmT = nil trtFb = 0 return 'sx k0'"), mark("k"),
         FACE_ACT, A({"melee": True}, "One holds melee with the Flameshocker: turned to it and in its reach"), w(1),
         until("if (trtDie['Flameshocker'] or 0) > trtD0 then return true end "
               "if UnitName('target') ~= 'Flameshocker' or UnitHealth('target') <= 0 then TargetByName('Flameshocker', true) trtMiss = trtMiss + 1 "
               "if trtMiss >= 6 and not trtSm then trtSm = true trtSmT = GetTime() SendChatMessage('.npc summon 16383', 'SAY') end return false end "
               "if trtSmT and GetTime() - trtSmT < 2 then return false end "
               "if CheckInteractDistance('target', 3) then SendChatMessage('.damage 99999', 'SAY') trtFb = trtFb + 1 end return false", every=2, mx=45, mk="kd",
               c="FALLBACK, a GM act: `.damage 99999` on the selected Flameshocker every 2 s, only while it is within 9.9 yd (One's own, in his reach; a far one of the same name is never hit), until \"Flameshocker dies.\" "
                 "(28623-30503 health: one blow), the count recorded; on a world with no Flameshocker one is summoned at One's feet after 12 s (`.npc summon 16383`, recorded, hit 2 s later when he faces it) so the reputation can be read"),
         w(2), lua("trtKT = trtDT return 'sx kt stamp'"), A({"melee": False}, "the melee hold ends")]
    a += lread("kr", "return 'sx kd dies=' .. ((trtDie['Flameshocker'] or 0) - trtD0) .. ' fb=' .. trtFb .. ' sm=' .. tostring(trtSm) .. ' end'", "the dies-lines of the Flameshocker, the fallback's count and whether one was summoned", wait=0.5)
    # The client drops a unit from the selection when it dies (benilla target/died.rs, OnDied's SetSelection(0, 0)), so the
    # corpse is picked by name again and removed a tick later, when the server has it as the selection.
    a += [lua("trtKdel = nil return 'sx kdel armed'"),
          until("if trtKdel then return true end if UnitName('target') == 'Flameshocker' and UnitHealth('target') <= 0 and CheckInteractDistance('target', 3) then "
                "SendChatMessage('.npc delete', 'SAY') trtKdel = true return false end TargetByName('Flameshocker', true) return false", every=0.5, mx=8,
                c="FALLBACK, a GM act: the corpse, the nearest Flameshocker by name within 9.9 yd, is removed (`.npc delete` on the selection a tick after the pick), so the Refill's pick finds the point's new monster and not the corpse; dead or gone, the point refills its slot the same way; a living one is never removed"),
          lua("return 'sx kdel ' .. (trtKdel and 'sent' or 'none') .. ' end'"), w(1.5)]
    a += ad_read(5)
    c = [E("sx kd dies=1 ", "lua", after="kr", before="kre", mn=1, quote="F8: exactly one \"Flameshocker dies.\" line (the kill; the count of the fallback `.damage` is in the line)"),
         E("sx ad ok=yes ", "lua", after="ad", before="ade", mn=1, quote="F9: the Argent Dawn standing is 5 higher after the kill, 5 or 6 on a Human (a kill gives +5 up to Honored; Diplomacy's 10 %% makes 5.5, which the core rounds up or down at random, `round_float`, Util.h:200; a faction first listed by the kill counts from its base %d; the change is in the line)" % AD_BASE)]
    kill = Step("Kill", "Kill: the Flameshocker dies in One's reach and the Argent Dawn standing rises by 5", a, c, timeout=180)

    # ---- Refill: the point's second check, then its new monster read as a player sees a walker (A1, A5, A4)
    a = lread("rk", "return 'sx rk ' .. ((trtKT and trtS and trtKT - trtS < 110) and 'early' or 'late') .. ' end'", "the death was before s + 110 s: the point's second check finds it gone", wait=0.5)
    # The pick reads 11.1 yd (CheckInteractDistance 2): from the spot 10 yd off, the create's walk of 0.6-3.5 yd away from One
    # left the new monster 12 yd off until its run came back past him, 6.7 s after the create (i1-20261121-204238: walk to
    # -8456.2 817.7, the pick at its run). TargetByName takes the nearest of the name, so One stands 1.5 yd from the point: the
    # new monster is the nearest at its create unless another unit stands within those yards (pick_at_point checks the pick).
    near = FLOOR.go(0, -8459.7, 818.1, 81.611, "1.5 yd from the flameshocker point 1243130 (-8458.27, 817.698), on the line to the spot")
    a += [say(near, "FALLBACK, setup: One hops to 1.5 yd from the point (the fight may have moved him), so the new monster is the nearest Flameshocker at its create, the create's walk included"), w(3)]
    a += [hold_since("trtS", 121.5, mx=300, mk="r", c="the window opens 121.5 s after the start (the second check is 120-180 s after the first, which came 2-5 s after the start)")]
    a += pick_at_point("Flameshocker", "r2", -8458.27, 817.698, mx=150, until_s=188)
    a += lread("r2p", "if trtCr then return 'sx r2 pick=yes d=' .. string.format('%.1f', trtPd or -1) .. ' passed=' .. trtRj .. ' del=' .. trtPdel .. ' end' end "
                      "return 'sx r2 pick=none passed=' .. (trtRj or 0) .. ' del=' .. (trtPdel or 0) .. ' end'",
               "the pick: its distance from the point, the reads that passed over a living one (`passed`) and the corpses removed (`del`)", wait=0.5)
    a += a5_poll("a5", -8458.27, 817.698)
    a += [hold_since("trtCr", 10.5, mx=40, c="One stands, no swing, for 10.5 s from the new monster's create"), mark("a1e")]
    a += a4_poll("Flameshocker")
    a += lread("a4", "if trtCut and trtGX then local b = trtwpd(trtGX, trtGY) + trtCut return 'sx a4 ok=' .. (b <= 9 and 'yes' or 'no') .. ' d=' .. string.format('%.1f', b) .. ' cut=' .. string.format('%.1f', trtCut) .. ' end' end "
                      "return trtwp('a4', 9)",
               "the run's end: its distance from the nearest 20101 waypoint of the city; a run whose last second a fight took is read from its last reply and its point, the distance then a bound (`cut=` the yards the walker still had to its point)", wait=0.5)
    a += lread("a4f", "if not trtCr then return 'sx a4f fight=false fights=0 run=nopick end' end "
                      "if trtA4F == nil and (trtA4N or 0) == 0 and not trtLost then return 'sx a4f fight=false fights=0 rel=' .. (trtRel or 0) .. ' mg=' .. (trtMgH or 0) .. ' run=none end' end "
                      "return 'sx a4f fight=' .. tostring(trtA4F) .. ' fights=' .. (trtA4N or 0) .. ' rel=' .. (trtRel or 0) .. ' mg=' .. (trtMgH or 0) .. (trtCut and (' cut=' .. string.format('%.1f', trtCut)) or '') .. ' end'",
               "whether the walker was in a fight at the judged run's end (a guard's pull, A10), the fights the poll sat out, the relocations it dropped and the `.movegens` replies it read, and `cut=` when a fight came in the run's last second; a walker in sight that made no run in the 90 s and no fight was in none; no pick, no walker", wait=0.5)
    a += [mark("rx"), lua("trtE = GetTime() return 'sx e0 stamp'"), mark("e0"),
          say(".event stop 129", "FALLBACK, a GM act: the event stops while One stands by the walker, so its removal is in his sight (P5)"), w(3.6), mark("e0e")]
    c = [E("sx rk early end", "lua", after="rk", before="rke", mn=1, premise=True, quote="the Flameshocker died before s + 110 s; otherwise the point's second check may have come first and the Refill cannot be judged"),
         F(FS_TXT, "wire", after="rk", before="r", without=[POINT_LINE], quote="P2: no new monster at the point before 121.5 s from the start (the second check is 120-180 s after the first)"),
         E(FS_TXT, "wire", after="r", within=65.35, without=[POINT_LINE], mn=1,
           quote="P2: a new Flameshocker is created at the point between 121.5 and 186.85 s of the start (the second check 120-180 s after the first, which came 2-5 s after the start; plus a tick and 0.5 s of slack) because its own monster was dead and removed"),
         E("sx r2 pick=yes ", "lua", after="r", before="r2pe", mn=1, premise=True, when=[FS_TXT], when_log="wire",
           quote="the point's new monster was picked: a create at the point came, and the nearest Flameshocker was a living one at full health, out of any fight, within 5 yd of the point "
                 "(a walker of another point that stood nearer One through the new monster's stay is passed over, and the walk cannot be judged; with no create the clause is not asked and P2 says it)"),
         F(FS_TXT, "wire", after="r2p", before="a1e", without=[POINT_LINE], premise=True,
           quote="the pick is the point's new monster: no monster is created at the point after the pick (a walker of another point standing hale at this one before the create would be picked in its place; the walk then cannot be judged)"),
         F(FL_ANC, "wire", after="r2", before="a1e", quote="A1: no `target 16383 -> player`: the new Flameshocker never attacks a player by itself, One a few yards off for 10 s, no swing"),
         E("sx a5 run ", "lua", anchor=FS_TXT, after="r", plus=4.0, within=5.0, mn=1,
           quote="A5: the first run 4.0-9.0 s after the create's line at the point: the first `.gps` reply 7 yd or more from the point, written at its poll (the C++ timer is a fixed 5 s from the create; "
                 "the run covers the 7 yd in under 1 s at 7.7 yd/s; less 0.5 s of slack and the create's 3.5 yd at most of a walk, plus the 0.5 s poll and its reply, one rows tick and the slack; "
                 "the create's few yards at a walk are the default movement, not the run; the seconds from the pick are in the line)"),
         E("sx a4f fight=false ", "lua", after="a4f", before="a4fe", mn=1, premise=True,
           quote="A4: the walker was in no fight at the judged run's end (a guard pulls a walker in its 30 yd, A10, and its run then stops short of the waypoint; the poll sits a fight and its evade out and judges the next run, the fights it sat out are in the line; "
                 "a fight that came in the run's last second, its last reply out of the fight and within 4 yd of its point, leaves the end judged from that reply and the point, `cut=` in the line, "
                 "and a relocation, a jump of over 20 yd between two replies 1 s apart, is no run, counted as `rel`; a walker that stayed in sight and made no run in the poll's 90 s, in no fight, was in none: `run=none` (with `mg=0` no `.movegens` reply came, and no run could be seen), and A4 reads its missing run; "
                 "with no pick, `run=nopick`, no walker was judged and A4 reads the missing pick); otherwise A4 cannot be judged"),
         E("sx a4 ok=yes", "lua", after="a4", before="a4e", mn=1,
           quote="A4: the run ends within 9 yd of a 20101 waypoint (the run goes to a random point within 5 yd of one; its end is the first 1 s reply whose `.movegens` lists no point move after a run's replies, and after the run the walker walks back at 2.5 yd/s, up to 4 yd more by that reply; "
                 "when that reply is in a fight, the end lies within the last yards between the run's last reply, out of the fight and at most 4 yd from the run's point, and that point, and the bound read is the point's distance plus those yards, `cut=`; the 32 positions are the generator's table); the distance is recorded in the line"),
         E("move 16383 ", "wire", after="a1e", before="rx", mn=0, mx=1000, quote="A5 (recorded): the walker's moves (the 2-15 s pauses are not a gap read)"),
         E("gone 16383", "wire", after="e0", within=3, mn=1, quote="P5: the point's own monster, the walker by One, leaves the world within 3 s of `.event stop 129` (the point leaving the world removes it, dead or alive)")]
    refill = Step("Refill", "Refill: the point's second check summons a new Flameshocker at its spot; it ignores One, makes its first run at 5 s and ends it at a waypoint; the event stops by it", a, c, timeout=320)

    # ---- Restore
    a = gm_stop(129, back=back)
    a += restore_names(["Flameshocker"])
    a += [SELF, w(0.5)]
    g4a, g4c = g4_tail([129])
    a += g4a + [mark("rx2")]
    c = [E(POINT_LINE, "wire", after="eh", before="e", mn=0, mx=1000,
           quote="P5, G2 (recorded): back at the spot as a GM (a GM sees the points), a spawn point seen here after the Refill's stop is core note 1 (the stop does not stick) or a stop that failed; the horror cards judge the points' removal")] + g4c
    rest = Step("Restore", "Restore: back at the spot as a GM, no spawn point is left; the event is stopped once more, the card's own units are removed, the event is read 150 s later", a, c, timeout=480)

    # ---- Loot: after the Restore, a Flameshocker of One's own (a summon at his feet, the event stopped) is killed in his reach and
    # its corpse clicked. Its loot is all chances and it has no gold (creature_loot_template 16383: the Necrotic Rune 34.89 %,
    # six items at 1 % each, a 100 % reference whose 102 items share 1 %, the Minion's Scourgestone only under condition 17;
    # gold_min/gold_max 0): at the default drop rates about 6 corpses in 10 are empty (5 of 15 lab runs, i1 and i3, on the
    # summon's own guid). No client read tells an empty corpse before the click (the lootable flag is the viewer's, with no Lua
    # for it), so the click goes on with no service (`no_service = "continue"`, trt.log `click no-service on`), a premise reads
    # it, and the step is then not judged, never red; the corpse is removed as a looted one is. The client drops a dying unit
    # from the selection, so the corpse is picked again by name (the nearest dead Flameshocker within 11.1 yd: the summon fell
    # at One's feet after the Restore removed the event's units) before `.gps` reads its place for the hop.
    a = [lua("trtCr = nil trtS = GetTime() trtD0 = trtDie['Flameshocker'] or 0 return 'sx lo armed'"), mark("lo"),
         say(".npc summon 16383", "FALLBACK, setup: a Flameshocker of the card's own at One's feet (the event is stopped and its units are removed); it leaves the world when its corpse decays"),
         pick_new("Flameshocker", "lc", mx=12, until_s=6, why="the summon at One's feet: the event's units are gone"),
         FACE_ACT, A({"melee": True}, "One holds melee with it: turned to it and in its reach"), w(1),
         lua("if UnitName('target') == 'Flameshocker' and UnitHealth('target') > 0 and CheckInteractDistance('target', 3) then SendChatMessage('.damage 99999', 'SAY') return 'sx ldmg sent end' end return 'sx ldmg none end'",
             "FALLBACK, a GM act: `.damage 99999` on the selected Flameshocker in One's reach (one blow; the kill is One's, so its loot is his)"),
         until("return (trtDie['Flameshocker'] or 0) > trtD0", every=0.5, mx=16, c="\"Flameshocker dies.\", at most 8 s"), w(1),
         A({"melee": False}, "the melee hold ends")]
    a += lread("lk", "return 'sx lk dies=' .. ((trtDie['Flameshocker'] or 0) - trtD0) .. ' end'", "the dies-line of the summoned Flameshocker", wait=0.5)
    a += [until("if UnitName('target') == 'Flameshocker' and UnitHealth('target') <= 0 and CheckInteractDistance('target', 2) then return true end "
                "TargetByName('Flameshocker', true) return false", every=0.5, mx=8,
                c="the corpse picked again by name, as a player selects it (the client dropped it from the selection at its death): the nearest dead Flameshocker within 11.1 yd, at most 4 s")]
    a += hop_to("UnitName('target') == 'Flameshocker' and UnitHealth('target') <= 0", "lh", "the corpse", off=1.5)
    a += [A({"click": "Flameshocker", "no_service": "continue"}, "the player's click on the corpse, 1.5 yd off, opens its loot; an empty corpse has nothing to open, trt.log says `click no-service on` and the card goes on"), w(1.5)]
    a += lread("lt", "return trtloot()", "the loot window's items recorded and the window closed without taking (F8: random)", wait=0.5)
    a += del_loop("Flameshocker", mx=20)
    a += [SELF, w(0.5), lua("if trtAdB and trtAdB >= 0 then SendChatMessage('.modify rep 529 ' .. trtAdB, 'SAY') end return 'sx adb back'",
                            "FALLBACK, restore: the Argent Dawn standing back to the one the lead came with"), w(1)]
    c = [E("sx ldmg sent", "lua", after="lo", before="lte", mn=1, premise=True, quote="the summoned Flameshocker was hit in One's reach; otherwise the loot cannot be judged"),
         E("sx lk dies=1 end", "lua", after="lk", before="lke", mn=1, premise=True, quote="the summoned Flameshocker died by One's blow; otherwise the loot cannot be judged"),
         E("sx loot=", "lua", after="lt", before="lte", mn=1, quote="F8: the loot window opens (the items are random and recorded in the line)"),
         F("sx loot=none end", "lua", after="lt", before="lte", quote="F8: the loot window holds items (an empty read is a window that did not open)"),
         F("click no-service on", "trt", after="lhe", before="lt", premise=True,
           quote="the corpse holds loot: the click on it opens a loot window, no trt.log `click no-service on` (its loot is all chances and it has no gold, so about 6 corpses in 10 are empty and have nothing to open); otherwise the loot cannot be judged")]
    loot = Step("Loot", "Loot: after the Restore, a Flameshocker summoned at One's feet dies by his blow and its corpse is looted", a, c, timeout=90)
    return [setup, fight, revenge, kill, refill, rest, loot]


FACE_ACT = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
# sx-sw-guards

G189 = "0xf1300000440000bd"  # the Stormwind City Guard 68 of the world row guid 189 (HIGHGUID_UNIT 0xF130, entry 68 << 24, low 189), as the wire brackets it
G12088 = "0xf1300007b8002f38"  # the Stormwind City Patroller 1976 of the world row guid 12088, whose patrol starts 6.8 yd from the guard 189


def guards_card():
    spot = ("sw", -8509.6, 700.0, 97.216, "22 yd north-east of the Stormwind City Guard 189 at (-8528.64, 689.028, 97.65), on its terrace (0.4 yd lower): beyond the guard's own aggro radius, inside the module's 30 yd")
    setup = setup_step(spot, [129])
    # ---- Summon: the attacker made 22 yd from the guard
    a = [lua("trtD0 = trtDie['Flameshocker'] or 0 trtCr = nil return 'sx gd0'"), mark("gh"),
         until("if UnitName('target') == 'Stormwind City Guard' and UnitHealth('target') > 0 then return true end TargetByName('Stormwind City Guard', true) return false", every=0.5, mx=8,
               c="the guard is picked by its exact name (the only Stormwind City Guard within 45 yd of the spot is the guard 189; the patroller has another name)")]
    a += lread("gq", "local ok = UnitName('target') == 'Stormwind City Guard' and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) "
                     "return 'sx gd here=' .. (ok and 'yes' or 'no') .. ' end'", "the guard 189 stands within 28 yd of One (at its post 22 yd off)", wait=0.5)
    a += [mark("sm"),
         say(".npc summon 16383", "FALLBACK, a GM act: a Flameshocker is summoned at One, 22 yd from the guard (no flameshocker point stands within 50 yd of a real guard on its floor, and the event is not started: the attacker's AI is the same)"),
         pick_new("Flameshocker", "cr", mx=12, why="the summon at One's feet"), w(0.5)]
    a += aiinfo_read("the flameshocker")
    a += [hold_since("trtCr", 14, mx=60, c="14 s from the create: the guards' pull (2 s) and the first fight, its yell and its garrison guards"), mark("fx")]
    c = [E("sx gd here=yes", "lua", after="gq", before="gqe", mn=1, premise=True,
           quote="the guard 189 is at its post (a C++ run before the fix of item 1 removes it until the world restarts, so a rerun then cannot be judged)"),
         E("target 68 -> 16383 [%s -> " % G189, "wire", after="sm", within=4.0, mn=1,
           quote="A10: the guard 189 targets the Flameshocker within 4.0 s of the summon: the module's 2 s check pulls every guard within 30 yd (1 threat, no faction check), plus one rows tick, 0.5 s of slack and the summon's reply; "
                 "22 yd is outside the guard's own aggro radius (about 15 yd for a level 60 target), so the pull is the module's"),
         F("target 68 -> 16383 [%s -> " % G189, "wire", after="sm", within=1.5,
           quote="A10: no pull by the guard 189 before 1.5 s (the module's first check is 2 s after the create, less 0.5 s of slack); an earlier one is the guard's own aggro and A10 cannot be told from it"),
         E("target 1976 -> 16383 [", "wire", after="sm", before="fx", mn=0, mx=1000, quote="A10 (recorded): the patroller 1976, if its patrol is within 30 yd, is pulled too"),
         E("Scourge spotted in the Cathedral of Light!", "chat", any_=["I just saw a Scourge!"], after="sm", before="fx", mn=0, mx=1000,
           quote="A11 (recorded, random): the first guard's yell (kept 1 in 11)"),
         E("seen 68 ", "wire", after="sm", before="fx", mn=0, mx=1000, quote="A11 (recorded, random): the garrison guards 68 created at the first guard (half the time, 0-3)")]
    c += aiinfo_checks("FlameshockerAI", "the flameshocker")
    summon = Step("Summon", "Summon: a Flameshocker appears 22 yd from the guard; the module pulls the guard within 2 s; the yell and the garrison guards recorded", a, c, timeout=90)

    # ---- Guard: the attacker dies and leaves the world; the guard stays
    a = [mark("gk"), lua("trtFb = 0 return 'sx gk armed'"),
         until("if (trtDie['Flameshocker'] or 0) > trtD0 then return true end "
               "if UnitName('target') ~= 'Flameshocker' or UnitHealth('target') <= 0 then TargetByName('Flameshocker', true) return false end "
               "SendChatMessage('.damage 99999', 'SAY') trtFb = trtFb + 1 return false", every=2, mx=30, mk="kd",
               c="FALLBACK, a GM act: `.damage 99999` on the selected Flameshocker every 2 s until \"Flameshocker dies.\" (28623-30503 health: one blow), the count recorded")]
    a += lread("gd", "return 'sx gk dies=' .. ((trtDie['Flameshocker'] or 0) - trtD0) .. ' fb=' .. trtFb .. ' end'", "the dies-lines of the Flameshocker and the fallback's count", wait=0.5)
    a += [lua("trtKD = trtDieT['Flameshocker'] return 'sx kd stamp'"),
          hold_since("trtKD", 36, mx=120, mk="a12", c="36 s from the death: every guard is out of combat and the garrison guards (30 s out of combat) are gone")]
    a += del_loop("Flameshocker", mx=20)
    a += [w(4), mark("a12e")]
    c = [E("sx gk dies=1 ", "lua", after="gd", before="gde", mn=1, premise=True, quote="the Flameshocker died once (the FALLBACK's count is in the line); otherwise the guard's state cannot be judged"),
         E("gone 16383", "wire", after="gk", before="a12e", mn=1, premise=True, quote="the Flameshocker left the world (its corpse `.npc delete`d, or its own corpse time)"),
         F("gone 68 [%s]" % G189, "wire", after="gk", before="a12e",
           quote="A12 (module defect 1, the FIXED behaviour, DECISIONS 2: the fix comes with the rows package; red on a C++ world until it is built, no expect_fail): the guard 189 stays in the world when the attacker it fought leaves it out of combat"),
         E("gone 1976 [%s]" % G12088, "wire", after="gk", before="a12e", mn=0, mx=1000,
           quote="A12 (recorded): the patroller 1976 leaving now is the same removal if it was the first guard to fight, or its patrol out of sight")]
    guard = Step("Guard", "Guard: the Flameshocker dies and its corpse leaves the world; the guard that fought it stays at its post", a, c, timeout=180)

    # ---- Restore
    a = [mark("rs")] + del_loop("Flameshocker", mx=20) + [SELF, w(0.5)]
    c = [E("sx del Flameshocker n=", "lua", after="rs", mn=1, quote="recorded: the Flameshockers still left removed")]
    rest = Step("Restore", "Restore: any Flameshocker of the card left is removed (the event never ran)", a, c, timeout=60)
    return [setup, summon, guard, rest]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
# the horror cards: sx-sw-horror, sx-uc-horror

HORRORS = [(16394, "Pallid Horror"), (16382, "Patchwork Terror")]
H_ANY = ["seen 16382 "]
# The point draws either entry (50/50, `sie:110`); both run the same PallidHorrorAI. Every clause names both entries at once
# (`any`, or a text both lines share) and is never split per entry under a `when`: a `when` is read in the clause's own window,
# and the entry's only own line, its create, lies before every window after the pick (i1-20261122-124521: the Fight's and the
# Kill's guarded clauses all n/a, the steps cannot-judge), while a clause anchored on the entry that did not come is
# cannot-judge before its `when` is read.
FEAR_ANC = "spell 28315 by "  # the Aura of Fear's pulse: only the horror carries the aura 28313 (`sie:456`), either entry
# One's first swing the server resolves (a hit, a miss or a dodge: every one writes a melee line), the pull: the horror's target line
# follows it within a frame. Not his "attack start": the server sends that for a swing that never lands, so a try that found the
# horror under the floor would place the window (i1-20261122-142837 14:32:03.319, no melee line after it). One strikes only the horror.
PULL_ANC = "melee by player on 163"

def horror_card(city):
    cry, cname, quest, qitem, ritem, ender, eentry = CRYSTALS[city]
    sw = city == "sw"
    ev = 129 if sw else 130
    if sw:
        spot = ("sw", -8493.5, 932.3, 72.709, "10 yd east of the pallid point 1242909 at (-8500.55, 925.267, 72.05)")
        ender_hop = (0, -8954.2, 544.4, 95.47, "20 yd from Lieutenant Orrin at (-8954.22, 524.365, 96.36)")
        ptxt = "at -8500.6 925.3 auras"  # the create line's place of a unit made at the pallid point 1242909 (as the wire rounds it: i1-20261121-173943 17:42:27.063)
        pxy = (-8500.55, 925.267)
    else:
        spot = ("uc", 1689.2, 637.7, 9.937, "10 yd east of the pallid point 1243014 at (1679.22, 637.734, 11.41)")
        ender_hop = (0, 1737.1, 259.3, 61.951, "20 yd from Lieutenant Rukag at (1737.11, 239.345, 62.68)")
        ptxt = "at 1679.2 637.7 auras"  # the create line's place of a unit made at the pallid point 1243014 (f32 rounded)
        pxy = (1679.22, 637.734)
    setup = setup_step(spot, [ev, 80], extra_events=[80], pre=quest_clean(quest, qitem, ritem, "the Setup"))
    HTEST = "(UnitName('target') == 'Pallid Horror' or UnitName('target') == 'Patchwork Terror') and UnitHealth('target') > 0"
    pick_h = ("local t = UnitName('target') if (t == 'Pallid Horror' or t == 'Patchwork Terror') and UnitHealth('target') > 0 then %s return true end "
              "TargetByName('Pallid Horror', true) if UnitName('target') ~= 'Pallid Horror' then TargetByName('Patchwork Terror', true) end return false")

    # ---- Start: a GM for the first 4 s (the points are invisible to a player), then a player before any monster comes
    a = [say(".gm on", "FALLBACK, a GM act: a GM sees the spawn points (flags_extra 0x80: a player never does), so their creation is read"), w(1),
         mark("sm"), say(".event start %d" % ev, "FALLBACK, a GM act: the event starts by hand"), lua("trtS = GetTime() trtCr = nil return 'sx s stamp'"), w(3),
         say(".gm off", "One is a player again before the horror comes (12 s at the earliest): a pick by name never takes a point"), w(2)]
    if not sw:
        c4 = [E("seen 16383 ", "wire", after="sm", within=6.85, per_unit=True, mn=4,
                quote="P1: four Flameshockers are created within 6.85 s of the start, one at each of the four points within 5 yd of the pallid point (the first check 2-5 s, plus a tick and 0.5 s of slack)"),
              F("seen 16383 ", "wire", after="sm", within=1.5, quote="P1: no Flameshocker is created before 1.5 s")]
    a += [until("return GetTime() - trtS >= 11", every=0.5, mx=40, mk="hs", c="11 s: the pallid point's first check is 12-30 s, so the horror and its escorts come after this mark (the points' Flameshockers come before)"),
          until(pick_h % "trtCr = GetTime()", every=0.5, mx=70, mk="cr", c="the horror or terror is picked as soon as it is in the client, at most 35 s (the first check is at 12-30 s); the mark is the create, to 0.5 s"), w(0.5),
          lua("trtGX = nil return 'sx gps armed'"), mark("gp"), say(".gps", "FALLBACK, a GM read: the horror's place (the selection), before its first move 5 s after the create"), w(1.5),
          lua("return trtnearpt(%g, %g, 3, 'p3')" % pxy, "the horror's distance from the pallid point"), w(0.5), mark("gpe")]
    a += aiinfo_read("the horror")
    a += auras_read("au", "the horror")
    a += [hold_since("trtCr", 9.5, mx=40, c="9.5 s from the create: the horror's first move (5 s) and the escorts' follow have their windows"), mark("cx")]
    if sw:
        # F6 in the client, in its own step (the Escort) right after the Start's 9.5 s: the horror's place, then the nearest
        # Flameshocker's (TargetByName picks the nearest of the name).
        ea = [lua("trtGX = nil return 'sx f6h armed'"), mark("f6"),
              say(".gps", "FALLBACK, a GM read: the horror's place (the selection) after its first run began"), w(1.5),
              lua("return trtnearpt(%g, %g, 7, 'f6h')" % pxy, "the horror's distance from its pallid point"), w(0.5),
              lua("trtGX = nil TargetByName('Flameshocker', true) return 'sx f6e pick'",
                  "the Flameshocker nearest to One is the selection (an escort left at the point is 10 yd from him)"), w(0.5),
              say(".gps", "FALLBACK, a GM read: the nearest Flameshocker's place (the selection)"), w(1.5),
              lua("if UnitName('target') ~= 'Flameshocker' then return 'sx f6e none end' end return trtnearpt(%g, %g, 3, 'f6e')" % pxy,
                  "that Flameshocker's distance from the pallid point"), w(0.5), mark("f6x")]
    c = [E("event started %d" % ev, "chat", after="sm", within=3, mn=1, premise=True, quote="G2: `.event start %d` answers `event started %d` (the event was off); a refusal and the Start cannot be judged" % (ev, ev)),
         E(POINT_LINE, "wire", after="sm", within=3, mn=1, quote="G2, P3: a spawn point 20100 is seen within 3 s of the start (One is a GM: a player never sees a point)"),
         E("seen 20099 ", "wire", after="sm", within=3, mn=1, quote="G2, P3: the pallid spawn point 20099 is seen within 3 s of the start"),
         E("seen 16394 ", "wire", any_=H_ANY, after="sm", within=31.85, mn=1,
           quote="P3: a Pallid Horror 16394 or a Patchwork Terror 16382 is created within 31.85 s of the start (the first check 12-30 s after the point spawns, plus a tick and the slack)"),
         F("seen 16394 ", "wire", any_=H_ANY, after="sm", within=11.5, quote="P3: no horror before 11.5 s (the first check is at 12 s, less 0.5 s of slack)"),
         E("sx p3 ok=yes", "lua", after="gp", before="gpe", mn=1, quote="P3: the horror stands within 3 yd of the pallid point just after its create (within 2 yd in the SHEET: the read is up to 1.5 s late; the distance is in the line)"),
         E(ptxt, "wire", anchor=ptxt, after="hs", plus=0, within=0.5, per_unit=True, mn=5,
           quote="H1: five units are created together at the pallid point's own place: the horror and the four escorts 16383 its constructor summons there (the point itself, at the same place, is invisible to a player); the place, not the entry, is the anchor, so a walker coming into sight cannot set it"),
         E("Kel'Thuzad say to tell you... DIE!", "chat", any_=["No worry, we find you."], after="hs", within=20.85, mn=1,
           quote="H4: the horror's yell 12326 \"Kel'Thuzad say to tell you... DIE!\" or 12343 \"No worry, we find you.\" reaches the client within the horror's window (sent from the constructor before the creature is in the map, module defect 5; benilla, unverified; the 0.5 s of the SHEET is not read: the create's own line is not an anchor)"),
         E("id: 28126 ", "chat", after="au", before="aue", mn=1, quote="H2: the purple visual 28126 is on the horror (`.list auras`)"),
         E("id: 28313 ", "chat", after="au", before="aue", mn=1, quote="H2: the Aura of Fear 28313 is on the horror (`.list auras`)")]
    if sw:
        c += [E("move 16394 run to", "wire", any_=["move 16382 run to"], after="cr", within=6.85, mn=1,
                quote="A5: the horror's (16394 or 16382) first run within 6.85 s of its pick (the base AI's first pick is a fixed 5 s after the create, plus a tick and 0.5 s of slack; the pick lags the create by up to 0.5 s; "
                      "the few yards at a walk at the create are the default movement, not the module's run: i1-20261121-173943 17:42:27.104)"),
              F("move 16394 run to", "wire", any_=["move 16382 run to"], after="cr", within=4.0, quote="A5: no run of the horror before 4.0 s from its pick (5 s less the pick's 0.5 s and the slack)")]
        ec = [E("event started %d" % ev, "chat", after="sm", within=3, mn=1, premise=True,
                quote="the card's own start made this horror (the event was off before it); otherwise a horror of an earlier invasion stands anywhere and F6 cannot be judged"),
              E("sx f6h ok=no ", "lua", after="f6", before="f6x", mn=1,
                quote="A5, F6: the horror has run off its point when the escorts are read (more than 7 yd from the pallid point 9.5 s after its create; its run is the module's walk, so on a rows world it waits on SX-WALK)"),
              E("sx f6e ok=no ", "lua", after="f6", before="f6x", mn=1, premise=True, any_=["sx f6e ok=yes ", "sx f6e none"],
                quote="the escorts' read was made (the nearest Flameshocker's place by `.gps`, or none in the client); otherwise F6 cannot be judged"),
              F("sx f6e ok=yes ", "lua", after="f6", before="f6x",
                quote="F6: the four escorts follow the horror on its run (no walk of their own while it lives, `sie:383-403`): 9.5 s after the create the Flameshocker nearest to One "
                      "(he stands 10 yd from the pallid point where the five were made) is not within 3 yd of that point; the city's own Flameshockers come from points 29 yd and more away. "
                      "The wire cannot say it: the escorts and the city's Flameshockers are one entry 16383, and its moves do not say where a unit was made. "
                      "The Stormwind mmtiles rebuilt with the city's floors give the follow its path (i1-20261123-034515: the horror 51.9 yd off, the nearest escort 58.3 yd off its point); "
                      "the Undercity escorts follow (i1-20261122-145309 14:56:24.796)")]
    if not sw:
        c = c[:1] + c4 + c[1:]
    c += aiinfo_checks("PallidHorrorAI", "the horror")
    start = Step("Start", "Start: the event begins; the points, the horror, its four escorts and its yell appear; the AI class and the auras are read; the horror makes its first run", a, c, timeout=160)

    steps = [setup, start]
    if sw:
        steps.append(Step("Escort", "Escort: 9.5 s after the create the horror has run off its point and its four escorts have followed it (F6, alone in its step; on a rows world the run waits on SX-WALK)",
                          ea, ec, timeout=40))

    # ---- Fight (Stormwind; the Undercity card swings once in its Kill)
    def anc(e):
        return "target %d -> player [" % e
    if sw:
        a = [lua("trtArmN = 'p' trtSwing = nil trtDeb = 0 trtPF = nil trtSwT = nil return 'sx p armed'", "armed: the pull's clock is set in the client at PLAYER_REGEN_DISABLED"),
             mark("pm"),
             until(pick_h % "", every=0.5, mx=20, c="the horror is picked by name (it is the selection already)")]
        a += pull_tries(HTEST, pick_h % "", "fh", "the horror")
        a += [hold_since("trtClk.p", 24, mx=80, c="24 s from the pull: One within 10 yd feels two fears 8.15-11.85 s apart"), mark("fe")]
        c = [E("sx fh hop=sent", "lua", after="fh", before="fhe", mn=1, premise=True, quote="One hopped into reach of the horror where its run ended; otherwise (it left his sight) the fight cannot be judged"),
             E("sx p client", "lua", after="pm", before="fe", mn=1, premise=True, quote="the pull happened and its clock is the client's; otherwise the fight cannot be judged"),
             E("sx p client fight=no ", "lua", any_=["sx p client fight=nil "], after="pm", before="fe", mn=1, premise=True,
               quote="the horror was in no fight at One's swing (a guard of level 40 or more within 30 yd pulls a passing horror, A10, `sie:166-194`; it then keeps the guard as its victim and "
                     "its escorts attack the guard: i1-20261123-034515 03:49:27.187 `target 16382 -> 68`); otherwise A8 and F6 cannot be judged")]
        c += [E(anc(16394), "wire", any_=[anc(16382)], after="pm", before="fe", mn=1,
                quote="A8: the horror attacks One back (`target 16394 -> player` or `target 16382 -> player`; the 1.5 s of the SHEET is not read: the swing's start is the client's)"),
              E("target 16383 -> player [", "wire", anchor=PULL_ANC, after="pm", plus=0, within=3.7, per_caster=True, mn=4,
                quote="F6: each of the four escorts targets One within 3.7 s of his pull (the horror's own target line follows the pull within a frame, i1-20261122-124521 12:48:50.446; "
                      "then their next update, plus a tick, the slack and a lost frame): they attack the horror's victim. Counted per escort (the line's first guid): the city's own "
                      "Flameshockers ignore a player (`sie:219-220`) and One strikes only the horror"),
              E(FEAR_ANC, "wire", anchor=FEAR_ANC, after="pm", plus=8.15, within=3.7, mn=1,
                quote="H3: the Aura of Fear's fear 28315 repeats 8.15-11.85 s after the previous one (the aura's period is 10 s, plus a tick and 0.5 s of slack)"),
              F(FEAR_ANC, "wire", anchor=FEAR_ANC, after="pm", plus=0.3, within=7.85,
                quote="H3: no second fear before 8.15 s after the first (one pulse writes a line per unit it hits, at one time)")]
        steps.append(Step("Fight", "Fight: One pulls the horror; its escorts attack One and the Aura of Fear repeats every 10 s", a, c, timeout=300))

    # ---- Kill
    names = " or ".join(n for _, n in HORRORS)
    a = [lua("trtD0 = (trtDie['Pallid Horror'] or 0) + (trtDie['Patchwork Terror'] or 0) trtFb = 0 trtKD = nil trtDmT = nil return 'sx k0'"), mark("k")]
    if not sw:
        a += [lua("trtArmN = 'p' trtSwing = nil trtPF = nil trtSwT = nil return 'sx p armed'", "armed: the pull's clock is set in the client at PLAYER_REGEN_DISABLED"),
              until(pick_h % "", every=0.5, mx=20, c="the horror is picked by name")]
        a += pull_tries(HTEST, pick_h % "", "kh", "the horror") + [mark("pq")]
    else:
        a += [FACE_ACT, A({"melee": True}, "One holds melee with the horror: turned to it and in its reach (it fights him since the Fight)"), w(1)]
    a += [until("if (trtDie['Pallid Horror'] or 0) + (trtDie['Patchwork Terror'] or 0) > trtD0 then return true end "
                "local t = UnitName('target') if not ((t == 'Pallid Horror' or t == 'Patchwork Terror') and UnitHealth('target') > 0) then "
                "TargetByName('Pallid Horror', true) if UnitName('target') ~= 'Pallid Horror' then TargetByName('Patchwork Terror', true) end return false end "
                "if trtDmT and GetTime() - trtDmT < 2 then return false end if not CheckInteractDistance('target', 3) then return false end trtDmT = GetTime() "
                "SendChatMessage('.damage 99999', 'SAY') trtFb = trtFb + 1 return false", every=0.5, mx=180, mk="kd",
                c="FALLBACK, a GM act: `.damage 99999` on the selected horror every 2 s, only while it is within 9.9 yd (in One's reach: from farther the command also starts his swing, refused for range), "
                  "until its \"dies.\" line (100716 health: two blows), the count recorded; the death is looked for every 0.5 s"),
          lua("trtKD = trtDieT['Pallid Horror'] or trtDieT['Patchwork Terror'] return 'sx kd stamp'", "the horror's death time, the client's (the crystal's 30 s count from it)"),
          hold_since("trtKD", 1.5, mx=10, mk="h6", c="1.5 s from the death: the end of H6's window"), A({"melee": False}, "the melee hold ends")]
    a += [say(".gm on", "FALLBACK, a GM act: One leaves every threat list, so the escorts drop him, evade and then walk by themselves (F7), and no stun of Flameshocker's Touch cuts the crystal's 30 s"), w(3),
          say(".gm off", "One is a player again for the clicks: the escorts ignore a player (MoveInLineOfSight) and their threat lists were cleared by the evade"), w(1)]
    a += lread("kr", "return 'sx kd dies=' .. ((trtDie['Pallid Horror'] or 0) + (trtDie['Patchwork Terror'] or 0) - trtD0) .. ' fb=' .. trtFb .. ' end'", "the dies-lines of the horror and the fallback's count", wait=0.5)
    a += [lua("trtCrC = nil trtCm = 0 return 'sx crystal armed'"),
          until("if UnitName('target') == %s then trtCrC = GetTime() return true end TargetByName(%s, true) trtCm = trtCm + 1 "
                "if trtCm == 8 then SendChatMessage('.npc summon %d', 'SAY') end return false" % (q(cname), q(cname), cry), every=0.5, mx=40, mk="cq",
                c="the crystal is picked by name as soon as it is in the client, at most 20 s; FALLBACK, a GM act: on a world where no crystal came one is summoned after 4 s (`.npc summon %d`, recorded), so the quest can be read" % cry)]
    a += ad_read(50)
    a += [mark("kx")]
    c = [E("sx kd dies=1 ", "lua", after="kr", before="kre", mn=1, quote="H6: exactly one \"dies.\" line of the %s (the kill; the fallback's count is in the line)" % names)]
    if not sw:
        c += [E("target 16394 -> player [", "wire", any_=["target 16382 -> player ["], after="k", before="kx", mn=1,
                quote="A8: the horror attacks One back after his swing (`target 16394 -> player` or `target 16382 -> player`; the 1.5 s of the SHEET is not read: the swing's start is the client's)")]
    c += [E("seen %d " % cry, "wire", after="k", before="h6", mn=1,
            quote="H6: the %s crystal %d is created by 1.5 s after the horror's \"dies\" line, whichever entry it is (the mark is up to 0.5 s late; the C++: at the corpse, %s, in the death's own update, so its create can come a frame before the dies line and the window opens at the kill's start; the SHEET's 1 s plus the slack; the 2 yd are not read)" % (
                "Cracked Necrotic" if sw else "Faint Necrotic", cry, "zone 1519: Stormwind City" if sw else "any other zone: Undercity"))]
    c += [E("sx ad ok=yes ", "lua", after="ad", before="ade", mn=1, quote="H7: the Argent Dawn standing is 50 higher after the kill, 55 on a Human (up to Exalted; Diplomacy's 10 %%; a faction first listed by the kill counts from its base %d; the change is in the line; the horror gives no loot, which is not read: a click on a corpse with nothing to loot would stop the run)" % AD_BASE)]
    if sw:
        c += [E("gone 16383", "wire", after="k", before="kx", mn=0, mx=1000, quote="H5 (recorded, F7): the escorts leaving the world with the horror's corpse: its time is open check 6.6, the lines are recorded")]
    steps.append(Step("Kill", "Kill: the horror dies, the crystal appears at its corpse and the Argent Dawn standing rises by 50; One is a GM for 3 s, so the escorts drop him", a, c, timeout=180 if sw else 360))

    # ---- Crystal
    qt = quest
    a = [mark("q0"), lua("trtQD = 0 trtGS = 0 trtQT = nil return 'sx q armed'"),
         until("if UnitName('target') == %s then return true end TargetByName(%s, true) return false" % (q(cname), q(cname)), every=0.5, mx=8, c="the crystal is the selection (picked in the Kill)")]
    a += hop_to("UnitName('target') == %s" % q(cname), "qh", "the crystal", off=1.5)
    a += [mark("q"), A({"click": cname}, "the player's click on the crystal, 1.5 yd off (gossip hello): the quest's details page if the quest can be taken"), w(2)]
    a += lread("c2", "return 'sx c2 qd=' .. trtQD .. ' title=' .. tostring(trtQT) .. ' end'", "C2: the QUEST_DETAIL count and the page's title (benilla, unverified)", wait=0.5)
    a += [until("return trtacc() == 'accepted'", every=1, mx=10, mk="acc", c="the lead presses Accept on the details page"), w(1)]
    a += lread("c4", "return 'sx c4 item=' .. trtcount(%d) .. ' end'" % qitem, "C4: the source item %d in the bags" % qitem, wait=0.5)
    a += [SELF, w(0.5), mark("st"), say(".quest status %d" % qt, "FALLBACK, a GM read: the server's own quest state"), w(2), mark("ste")]
    a += [hold_since("trtKD", 29.0, mx=120, mk="cz", c="29 s from the horror's death: the crystal's death window opens (its 30 s start at its summon in the horror's JustDied)")]
    a += lread("czr", "return 'sx cz lag=' .. ((trtKD and GetTime() - trtKD - 29 <= 1.0) and 'ok' or 'late') .. ' end'", "the window's mark came on time (the quest's reads ended before it)", wait=0.5)
    a += [hold_since("trtKD", 32.35, mx=40, c="32.35 s: the death window is closed"), mark("qx")]
    c = [E("sx c2 qd=1 ", "lua", after="c2", before="c2e", mn=1, any_=["sx c2 qd=2 "], quote="C2: one QUEST_DETAIL (the details page of %d) within 2 s of the click (the title is in the line; benilla, unverified)" % qt),
         E("sx c4 item=1 end", "lua", after="c4", before="c4e", mn=1, quote="C4: the accept gives the source item %d, which is the quest's required item" % qitem),
         E("Quest ID: %d - [COMPLETE]" % qt, "chat", after="st", before="ste", mn=1, quote="C3, C4: `.quest status %d` reads [COMPLETE] (the accept completes the quest at once: the item is the required one)" % qt),
         E("sx cz lag=ok", "lua", after="czr", before="czre", mn=1, premise=True, quote="the crystal's death window opened on time (the horror's death was stamped and the quest's reads ended within 28 s of it); otherwise C1 cannot be judged"),
         F("gone %d" % cry, "wire", after="q0", before="cz", quote="C1: the crystal does not leave the world before 29 s from the horror's death"),
         E("gone %d" % cry, "wire", after="cz", before="qx", mn=1,
           quote="C1: the crystal kills itself 30 s after its summon and leaves at once (TEMPSUMMON_CORPSE_DESPAWN): `gone` 29.0-32.35 s from the horror's \"dies\" line (30 s plus a tick and 0.5 s of slack, less 1 s for the client's stamp)"),
         E("Cracked Necrotic Crystal dies" if sw else "Faint Necrotic Crystal dies", "combat", after="q0", before="qx", mn=0, mx=1000,
           quote="C1 (recorded): the crystal's \"dies\" line, if the client prints one for a unit that leaves at once")]
    if sw:
        c.append(E("move 16383 ", "wire", after="q0", before="qx", per_unit=True, mn=1,
                   quote="F7: the escorts walk by themselves when the horror is dead (the base walk, A4): at least one escort moves after the horror's death (the stops' places are not read)"))
    steps.append(Step("Crystal", "Crystal: One clicks the crystal, accepts the quest (complete at once); the crystal leaves 30 s after the horror's death", a, c, timeout=200))

    # ---- Turn-in
    a = [mark("t0"), say(FLOOR.go(*ender_hop[:4], ender_hop[4]), "FALLBACK, a GM act: the hop to 20 yd of %s (the walk is more than 90 s: the SHEET's own fallback; the floor is the server's)" % ender), w(8),
         lua("trtQD = 0 trtGS = 0 return 'sx t armed'"),
         until("local n = %s if UnitName('target') ~= n then TargetByName(n, true) return false end return true" % q(ender), every=0.5, mx=30, c="%s is picked by name (the event 80 has made him)" % ender),
         ]
    a += hop_to("UnitName('target') == %s" % q(ender), "th", ender, off=2.0)
    a += [mark("t"), A({"click": ender}, "the player's click on %s, 2 yd off (the quest ender)" % ender), w(2),
         until("local r = trtturn(%d) return r == 'reward'" % ritem, every=1, mx=20, mk="tin", c="the lead completes the quest and takes the reward %d (the dialog's own pages)" % ritem), w(2)]
    a += lread("c7", "return 'sx c7 item=' .. trtcount(%d) .. ' end'" % ritem, "C7: the reward item %d in the bags" % ritem, wait=0.5)
    a += [SELF, w(0.5), mark("st2"), say(".quest status %d" % qt, "FALLBACK, a GM read: the server's own quest state"), w(2), mark("st2e")]
    c = [E("seen %d " % eentry, "wire", after="t0", before="t", mn=1, premise=True, quote="G7: %s %d is in sight at his post (the event 80 started in the Setup; a creature: its create line on the hop); otherwise the turn-in cannot be judged" % (ender, eentry)),
         E("sx c7 item=1 end", "lua", after="c7", before="c7e", mn=1, quote="C7: the reward item %d is in the bags after the turn-in (no XP, money or reputation is read)" % ritem),
         E("Rewarded: Yes", "chat", after="st2", before="st2e", mn=1, quote="C7: `.quest status %d` reads \"Rewarded: Yes\"" % qt)]
    steps.append(Step("Turn-in", "Turn-in: %s completes the quest and One takes the reward" % ender, a, c, timeout=200))

    # ---- Restore: One is a GM (a GM sees the points) for the stops, then a player for the removals by name
    back = FLOOR.go(0, spot[1], spot[2], spot[3], spot[4])
    a = [lua("trtE = GetTime() return 'sx e stamp'"), say(".gm on", "FALLBACK, a GM act: One is a GM for the stops (a GM sees the spawn points)"), w(1),
         mark("e80"), say(".event stop 80", "FALLBACK, a GM act: the quest enders' event stops (the card started it)"), w(3.6), mark("e80e"),
         say(back, "FALLBACK, a GM act: the hop back to the spot, where the event's points are"), w(8),
         mark("e"), say(".event stop %d" % ev, "FALLBACK, a GM act: the event stops (the card started it)"), w(3.6), mark("ee"),
         say(".gm off", "One is a player again: the removals below pick by name and never see a point"), w(2)]
    a += restore_names(["Flameshocker", "Pallid Horror", "Patchwork Terror", cname])
    a += quest_clean(qt, qitem, ritem, "the Restore")
    g4a, g4c = g4_tail([ev, 80])
    a += g4a
    c = [E("gone %d" % eentry, "wire", after="e80", before="e80e", mn=1, quote="P5, G2: %s is gone within 3.6 s of `.event stop 80` (the ender is the event's)" % ender),
         E("gone 20100", "wire", after="e", before="ee", mn=1, quote="P5, G2: a spawn point is gone within 3.6 s of `.event stop %d` (read as a GM: a player never sees a point)" % ev),
         E("gone 20099", "wire", after="e", before="ee", mn=1, quote="P5, G2: the pallid spawn point is gone within 3.6 s of the stop"),
         E("gone 16383", "wire", after="e", before="ee", mn=0, mx=1000, quote="P5, H5 (recorded): the escorts and the points' Flameshockers in sight leave with the stop (the walkers may be out of sight; SX-OWNSUMMON)")] + g4c
    steps.append(Step("Restore", "Restore: the events stop as a GM, the units of the card go, the reward and the quest are taken back, the events are read 150 s later", a, c, timeout=520))

    # ---- Again (C5), after the Restore: a crystal with the quest complete in the log offers a player nothing, on both modes. The
    # crystal is a quest giver only (npc flags 2, no gossip bit) and its one quest cannot be taken, so its quest status for him is
    # none and the 1.12 client shows the plain pointer and sends no gossip hello (its quest giver gate, benilla
    # target/cursor_mode.rs `questgiver_has_quest`): the module's GossipHello (`sie:504-519`), C++ or fixed, is never reached by a
    # player. A click there makes the runner stop the card (`nothing to do: no service`, i1-20261122-124521 12:53:13 and
    # i1-20261122-130845), so the step reads the server's flags instead of clicking, as the Duskwood corpse card reads the lootable bit.
    a = [SELF, w(0.5), say(".quest add %d" % qt, "FALLBACK, setup: the quest is in the log as the crystal's accept leaves it (its source item given, complete at once)"), w(2),
         mark("st3"), say(".quest status %d" % qt, "FALLBACK, a GM read: the server's own quest state"), w(2), mark("st3e"),
         lua("trtCr = nil trtS = GetTime() return 'sx c5 stamp'"),
         say(".npc summon %d" % cry, "FALLBACK, setup: a crystal at One's feet (the horror's is gone); its own AI kills it 30 s later"),
         pick_new(cname, "c5p", mx=12, until_s=6, why="the summon at One's feet: the event's units are gone"),
         lua("if UnitName('target') == %s then return 'sx c5 picked' end return 'sx c5 none'" % q(cname), "the summoned crystal is the selection"),
         mark("c5"), say(".npc info", "FALLBACK, a GM read: the crystal's npc flags (the selection), in place of a click that would stop the card"), w(2), mark("c5e")]
    a += quest_clean(qt, qitem, ritem, "the end") + del_loop(cname, mx=20)
    c = [E("Quest ID: %d - [COMPLETE]" % qt, "chat", after="st3", before="st3e", mn=1, premise=True, quote="the quest is complete in the log, as the crystal's accept leaves it; otherwise C5 cannot be judged"),
         E("sx c5 picked", "lua", after="st3e", before="c5", mn=1, premise=True, quote="the summoned crystal is the selection for the read; otherwise C5 cannot be judged"),
         E("npcFlags: 2.", "chat", after="c5", before="c5e", mn=1,
           quote="C5 (both modes): with the quest in the log the crystal offers One nothing: it is a quest giver only (npc flags 2, no gossip bit 1), and a quest giver whose one quest "
                 "he cannot take has no service for a 1.12 client (the plain pointer, no gossip hello sent; the click of i1-20261122-124521 12:53:13 found no service). "
                 "So neither the C++ gossip nor the core's greeting page is ever reached by a player's click (D11 has no player-visible side)")]
    steps.append(Step("Again", "Again: after the Restore, a crystal with the quest complete in the log is a quest giver only, so a player's click finds no service on it", a, c, timeout=90))
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
# the headers

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1, mod-event-scourge-invasion loaded: the spawn points, the attackers, the crystal) and on a rows world (rows run: i3, the module not loaded). "
    "i1 and i3 are defaults: ANY LAB WORLD, LINUX OR WINDOWS (w2 / w1 included), ALONE ON THE WORLD: `.event start` is world-wide (every player of the world meets the invasion, and the stop does not stick, core note 1), "
    "and a C++ run of the guards card before the fix of item 1 takes a city guard out of the world until it restarts; the `expect_fail` keys i3 and w1 stay as the rows mode's names and i1, i2 and w2 as the C++ mode's. "
    "The world picks the mode; the card neither cleans nor switches it, and the AI read (`mark(\"ai\")`) records the attacker's class as the world proof (W2). "
    "`depends` holds the module, the rows updates of the two rows packages (`sx-rows`, ids 5502701-5502799, update 20261118860000; `sx-rows-2`, update 20261119070000: the escorts' follow distance and the crystal's kill amount in the forms of core batch 7, which every world has) and the harness crate; both are applied on the rows worlds. "
    "Quote keys: P / A / F / H / C / G / W = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; SX-<name> = a core request or data item still open (KNOWN FAILS). "
    "Setup is the shortest legal way to the subject: god mode, one hop to the spot, the premises (the events not active), then a player again with 2 s of settling "
    "(a GM is sent unspawned objects, which leave at the next visibility pass); the event is started by hand in the card's first step after the Setup (the Start, or the flameshocker card's Fight) and the attackers come on their own timers. "
    "THE SPAWN POINTS 20099 / 20100 ARE INVISIBLE TO A PLAYER (flags_extra 0x80): a clause on a point is read while One is a GM (the start of the horror cards, every stop), and every pick by name or `.npc delete` runs while he is a player, "
    "since a GM's pick could take a point (named \"Pallid Horror\" / \"Flameshocker\", subname Spawn Point) and `.npc delete` on it deletes a world row. "
    "The client's texts, pages and titles are benilla's and unverified until a first run records them. Every timer is read on the wire or the combat log in a window of the C++ range, plus one rows tick (1.35 s), plus 0.5 s of slack; "
    "a window is closed on a mark inside its own step or on the first attack line of the fight (`anchor_on`). Which of the monsters is the subject is told by the client's pick by name within 11.1 yd of One, who stands 10 yd from its point (every other point is 22 yd or more away); "
    "the wire's lines of the other points' monsters are in the windows too, which is said at every clause that it touches. "
    "A kill is a recorded FALLBACK `.damage` after the timed abilities are judged; deaths are counted by \"X dies.\" lines only. "
    "A `click` on a unit that never comes would stop the run (and with it the Restore): where a rows world has no such unit a recorded FALLBACK `.npc summon` puts one there first. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")


def event_lines(cid, ev, others, enders=False):
    mine = "game_event %d%s" % (ev, " and game_event 80 (the quest enders)" if enders else "")
    s = ("THE EVENT IN THE LAB: this card ALONE ON ITS WORLD for its own global state: %s and the units the event spawns over the whole city (the points, the attackers, the escorts, the crystal, the ender); NOT WITH %s. "
         "The event's own game_event window cannot start it during the run (G1), but it DOES restart it within one to two minutes of a `.event stop` (core note 1, G4: `.event stop` does not stick; the core request SX-EVSTOP is open): "
         "the Restore stops, reads `.event <id>` about 150 s later and stops again if it is active, so after a card set 230 may need to restart the world. A summon outlives its event's stop only as a corpse: the Restore removes what the card made." % (mine, others))
    return s


def header_for(cid):
    ef = "i3 and w1"
    if cid == "sx-sw-flameshocker":
        return [
            "Lead faction: One (Alliance content: the attack on Stormwind City; the Flameshocker is faction 1634, hostile to both)",
            event_lines(cid, 129, "sx-sw-guards and sx-sw-horror (the Stormwind cards: game_event 129, and the walkers reach the guard of the guards card)"),
            "WHAT THE RESTORE UNDOES: the event is stopped twice (the Refill's stop by the walker, then the Restore's as a GM at the spot), every Flameshocker and corpse of the exact name is `.npc delete`d as a player (sent only while one is the selection), "
            "the event is read 150 s later and stopped again if it is active; then the Loot step kills and loots a Flameshocker of its own (a summon at One's feet) and removes it (an empty corpse, about 6 in 10, is clicked with no service, the Loot step is then not judged and the corpse is removed all the same). What stays: the Argent Dawn standing (+5 for each kill), the loot not taken (the window is closed), One's place, god mode (no `.god off`, as in every card).",
            "THE FIGHT: one step starts the event, picks the point's new Flameshocker within 11.1 yd as it is created (P1, 2-5 s), hops One 2.5 yd from it (`.gps` on the selection, then `.go xyz`) and swings once, so it is pulled before its first run (5 s) and fights at its point "
            "(the attackers never take a player up by sight: One swings first); One stops swinging after the pull and stands 32 s: Touch 28314 first at 4.5-6.85 s from the Flameshocker's first target line, two repeats (each 5-10 s), "
            "the stun debuff counted (F3); the AI class and the aura 28330 are read; then, One holding melee (the Revenge timer runs only while it has a victim), `.damage` of 60 % of its health in his reach and Revenge 28323 at 1.5-3.85 s from the drop, one repeat 12-15 s later, or, when a Revenge falls due in the update that casts a Touch (refused, its timer drawn again: SHEET item 9), a Touch at One in its window and the Revenge 12-15 s after that (F4; it is cast while alive, module defect 3: the card judges the C++ as it is); "
            "then the kill in One's reach (a recorded FALLBACK `.damage 99999`, sent only while the selection is within 9.9 yd), the corpse removed (picked again by name, since the client drops a dying unit from the selection; so the point refills with a new monster, not its corpse) and the Argent Dawn +5, +5 or +6 on a Human (F8, F9; the half is rounded at random; a faction first listed by the kill counts from its base 200). "
            "The Refill hops One to 1.5 yd from the point and reads the point's second check: a new monster at the point 121.5-186.85 s from the start (P2; it needs the kill before s + 110 s, a premise); One picks it at its create "
            "(the nearest by name; a corpse in reach is removed, a living one counts only at full health, out of any fight and within 5 yd of the point by `.gps`, as the other points' walkers roam by then; "
            "premises: with a create the pick is made, and no create follows the pick) and stands 10 s with no swing (A1), its first run 4.0-9.0 s after the create's line (A5: the first `.gps` reply 7 yd from the point), "
            "One hops after it to its run's end, which lies within 9 yd of a 20101 waypoint (A4; the end is the first `.movegens` reply with no point move after the run's; a guard's fight and its evade are sat out and the next run judged, a relocation of over 20 yd in a second is no run; a run's end in a fight cannot be judged unless the fight came in its last second, its last reply out of it within 4 yd of the run's point: then the end is bounded by that reply and the point), and the event stops by it: the walker leaves with its point (P5). "
            "After the Restore the Loot step kills a summoned Flameshocker in One's reach, picks its corpse again by name and clicks it 1.5 yd off (F8); its loot is all chances with no gold, and an empty corpse (a click with no service, which goes on) leaves the Loot step not judged (a premise), never red.",
            "KNOWN FAILS: (1) the rows packages `sx-rows` and `sx-rows-2` are applied on the rows worlds: the points, the Flameshocker, its aura, Touch, Revenge, its corpse and the refill are rows equal to the module, "
            "so the Fight, Revenge and Kill steps carry no `expect_fail`; the Kill's reputation clause is read from a Flameshocker the card summons by FALLBACK on a world that has none, and the Loot step's loot from its own summon on every world (the loot and the reputation are rows equal on both modes). "
            "(2) SX-WALK, a core request still open: the walk (A4, A5) is the module's own, which the rows cannot say (the visited-set memory and the 200 yd cell), so the Refill carries `expect_fail` on %s naming SX-WALK until it lands; "
            "its other clauses are the rows' (P2: the point's own monster is object data on the point; P5: a living walker leaves with its point). "
            "(3) SX-OWNSUMMON, a core request still open: a point's DEAD summon stays until its corpse goes (the rows take only a living one out with its point); no clause of this card reads it. "
            "(4) D9 (a reset's timers) is equal on rows (a precise in-combat timer that keeps its time and counts only under its condition), no core request. (5) SX-EVSTOP: core note 1, the Restore's second stop. "
            "(6) Module defects are notes: the card judges the C++ as it is (item 3: Revenge while alive; item 4: Touch has no damage part)." % ef,
            "SHEET POINTS NOT FOLLOWED: (1) G2's \"a point is seen\" at the start is read by the horror cards only (the SHEET assumed visible points; here One is a player at the start, the point is invisible to him); "
            "(2) the Calm of the SHEET (One 10 yd off, then A1 and A4 on the first monster) moved to the Refill's new monster: the first one walks 95 yd off at 5 s, faster than One runs, so it is pulled before it walks; "
            "(3) A4 is read at a run's end found by `.gps` every 1 s while One hops after the walker (20 yd covered in running seconds, then a second under 4 yd; it never stands still: at a leg's end it walks back toward its summon spot), within 9 yd, the 32 waypoints are the generator's table; "
            "A5 is the first reply 7 yd from the point (the create's few yards at a walk are not the module's run); (4) the swing stops after the pull: the 32 s stand gives the third Touch its whole window and keeps the health over 50 % for Revenge; "
            "(5) A8's 1.5 s is not read: the swing's start is the client's; (6) the loot is read from a summon of the card's own after the Restore, recorded, and the window closed without taking; (7) the Restore sends no `.god off`; (8) the spot's floor and the absence of a guard within 40 yd are the open check 6.4 (a read the lab has not made: `trash` says so). About 11 min.",
        ]
    if cid == "sx-sw-guards":
        return [
            "Lead faction: One (Alliance content: the attack on Stormwind City and its guards)",
            "THE GUARD IN THE LAB: this card is NOT WITH sx-sw-flameshocker and sx-sw-horror on one world (their event's walkers reach the guard 189: the waypoint 1242899 is 21 yd from it, and a fight of theirs would be in this card's windows) and with no other card that fights near the guard. "
            "It starts no event (`.event 129` not active is a premise). A C++ run before the fix of item 1 removes the guard 189 (or the patroller 1976) from the world until the world restarts: the Summon step's premise then stops a rerun as cannot-judge, and 230 restarts the world.",
            "WHAT THE RESTORE UNDOES: every Flameshocker and corpse of the card is `.npc delete`d (the Guard step removes the one it killed; the Restore takes any left). "
            "What stays: a real guard the module removed (item 1, before the fix): it is back only with a restart of the world; One's place at the spot, god mode.",
            "THE FIGHT: a Flameshocker is summoned at One, 22 yd from the guard 189 at (-8528.64, 689.028, 97.65) on its terrace: outside the guard's own aggro radius, inside the module's 30 yd. The guard 189 must target it 1.5-4.0 s after the summon (A10, the module's 2 s check; "
            "an earlier pull would be the guard's own aggro); the yells and the garrison guards 68 are recorded (A11, random); after 14 s One kills it (a recorded FALLBACK `.damage 99999`), waits 36 s (every guard out of combat, the garrison guards gone) and removes its corpse: "
            "the guard 189 must stay in the world (A12, the FIXED behaviour).",
            "KNOWN FAILS: (1) SX-GUARDPULL, a core request still open: the guards' pull every 2 s with no faction check (A10) and the guard yell and garrison (A11) are the module's, which the rows cannot say "
            "(the rows packages `sx-rows` and `sx-rows-2`, applied on the rows worlds, leave a guard to its own aggro): the Summon step carries `expect_fail` on %s naming SX-GUARDPULL until it lands. "
            "(2) A12 (the guard removal, module defect 1) is judged as its FIXED behaviour (DECISIONS 2: the fix comes with the rows package): red on a C++ world until it is built, with no `expect_fail`; on rows there is no removal, so it is green there. "
            "If the patroller 1976 was the first guard to fight, the C++ removes it and not the guard 189: its `gone` is recorded and the verdict reads it. "
            "(3) D9 is equal on rows, no core request. (4) Module defects are notes: item 2 (the inverted help check) is not read here; the help case itself is off in the rows (sight aggro off) and not read either." % ef,
            "SHEET POINTS NOT FOLLOWED: (1) no real guard stands 30-45 yd from a flameshocker point on one floor, so the attacker is summoned by FALLBACK 22 yd from the guard 189 (open check 6.5 answered by the creature data: the guard 189 and its terrace) instead of led there from a point; "
            "the attacker's AI is the module's either way, and its first 2 s check is the clock; (2) the guard's guid is not read by `.npc info`: the world row 189 gives it (0xf1300000440000bd on the wire), and the Summon step's premise picks the guard by name within 28 yd; "
            "(3) the distance is the spot's (22 yd), not a `.gps` read; (4) the Restore sends no `.god off`. About 4 min.",
        ]
    if cid == "sx-sw-horror":
        return [
            "Lead faction: One (Alliance content: the attack on Stormwind City, quest 9292)",
            event_lines(cid, 129, "sx-sw-flameshocker, sx-sw-guards (game_event 129 and its walkers) and sx-uc-horror (game_event 80)", True),
            "WHAT THE RESTORE UNDOES: as a GM, `.event stop 80` at Orrin's post (Orrin gone within 3.6 s), the hop back, `.event stop 129` (the points gone); then as a player every Flameshocker, Pallid Horror, Patchwork Terror and crystal is `.npc delete`d, "
            "the reward item 23123 and the source item 22949 are taken out of the bags (`.additem` with a negative count), `.quest remove 9292` (the quest is not repeatable, C10), the events are read 150 s later and stopped again if active; "
            "the Again step after it takes the quest and the item off once more and removes its crystal, and the Setup does the same first, so a run cut short at the Again step's click leaves the next run a clean character. "
            "What stays: the Argent Dawn standing (+50), One's place at the spot, god mode (no `.god off`).",
            "THE FIGHT: the Start is read as a GM for its first 4 s (the points), then as a player: the horror (P3, 12-30 s), the five units made at the pallid point's own place together (the horror and its four escorts, H1), its yell (H4), its auras (H2), its first run at 5 s (A5); the Escort step right after it is the four escorts' follow alone (F6: a client read 9.5 s after the create, whether the Flameshocker nearest to One still stands within 3 yd of the pallid point; the wire cannot tell the escorts from the city's Flameshockers, one entry); "
            "the Fight hops One onto the horror, on the floor `.gps` names under it, where its run ends (`.gps` on the selection; while it runs One hops after it, so it stays in his sight) and swings, up to three tries, each at a run's end (its walk home to the crypt point is a line through the floor); it reads the horror's and the escorts' target lines (A8, F6) and two Aura of Fear casts 8.15-11.85 s apart (H3); the Kill is a recorded FALLBACK `.damage 99999` in One's reach until its \"dies.\" line, the crystal 16431 within 1.5 s (H6), the Argent Dawn +50, +55 on a Human (H7; a faction first listed by the kill counts from its base 200); "
            "One is a GM for 3 s after the kill (the escorts drop him and walk, F7, and no stun cuts the crystal's 30 s); the Crystal step is the quest as a player clicks it 1.5 yd off (the details page, the accept, the item, [COMPLETE]), and the crystal leaves 29.0-32.35 s after the horror's death (C1); "
            "the Turn-in is Orrin's (a hop to 2 yd of him, then the click); after the Restore, the Again step reads a summoned crystal's npc flags with the quest complete in the log (C5). Every clause names both horror entries at once (16394 or 16382, the point's 50/50 draw); none is split per entry under a `when`, which is read in the clause's own window where the entry's create line never is.",
            "KNOWN FAILS: (1) the rows packages `sx-rows` and `sx-rows-2` are applied on the rows worlds: the horror, its escorts (their follow distance and attack), the yell, the auras, the Aura of Fear, the crystal and its 30 s (its kill amount) and the quest pages are rows equal to the module, "
            "so the Fight, Kill and Turn-in steps carry no `expect_fail`. "
            "(2) SX-WALK, a core request still open: the horror's first run (A5, in the Start) and the escorts' walk after its death (F7, in the Crystal) are the module's walk, which the rows cannot say: "
            "the Start and the Crystal carry `expect_fail` on %s naming SX-WALK until it lands. "
            "(3) the escorts' follow (F6) stands alone in the Escort step: green on a C++ world since the Stormwind mmtiles were rebuilt with the city's floors (i1-20261123-034515); "
            "on a rows world it reads the horror's run, the module's walk, so the Escort carries `expect_fail` on i3 and w1 naming SX-WALK with the Start, and no other clause is judged under it. "
            "(4) SX-OWNSUMMON, a core request still open: the escorts' corpses leaving with the horror (H5) are recorded, never judged. "
            "(5) C5 (module defect 6, D11) has no side a player sees: with the quest in the log the crystal (npc flags 2, a quest giver only) has no service for a 1.12 client, which sends no gossip hello, so neither the C++ gossip nor the fixed one is reached; "
            "the Again step reads the flags on both modes instead of a click that stops the run (`nothing to do: no service`, i1-20261122-124521), with no `expect_fail`. "
            "(6) D9 is equal on rows, no core request; SX-EVSTOP: core note 1, the Restore's second stop. (7) Module defect 5 (the yell sent before the creature is in the map) is a note: if the yell never reaches the client on C++, H4 stays red and 231 records it." % ef,
            "SHEET POINTS NOT FOLLOWED: (1) H1 is read as five creates at the pallid point's own place within 0.5 s (the horror and its escorts; the entry of each is not on the same text), not as four escorts within 3 yd of the horror; H4's 0.5 s is the horror's window; "
            "(2) the 2 yd of P3 are read as 3 yd by one `.gps` just after the create; the 2 yd of H6 and the 7 yd of F6 are not read (the wire's text carries no distance); (3) the horror's loot is not read (a click on a corpse with nothing to loot would stop the run); C5 is read on a crystal the card summons after the Restore, with the quest added by `.quest add` (complete at once, as the accept leaves it), by its npc flags and not by a second click (see KNOWN FAILS 2); "
            "(4) the Turn-in is the SHEET's FALLBACK hop to 20 yd of Orrin (the walk is 606 yd, over 90 s); (5) C1 is read on the wire (`gone`): the crystal leaves at once with its death, its \"dies\" line is recorded; "
            "(6) the Escort step is one client read 9.5 s after the create, not reads every 2 s for 10 s; (7) the Restore sends no `.god off`; (8) the pallid point's second check (15-17 min) is not waited for (P4, DECISIONS 4); (9) the Stormwind City Guard of the row 2567534 stands 37 yd from the pallid point: a horror that walks by a guard is pulled (A10) and the verdict reads it. About 10 min.",
        ]
    return [
        "Lead faction: Orko (Horde content: the attack on Undercity, quest 9310; the Horde branch of the module)",
        event_lines(cid, 130, "sx-sw-horror (game_event 80) and any Undercity card near Sylvanas (waypoint 1243060)", True),
        "WHAT THE RESTORE UNDOES: as a GM, `.event stop 80` at Rukag's post (Rukag gone within 3.6 s), the hop back, `.event stop 130` (the points gone); then as a player every Flameshocker, Pallid Horror, Patchwork Terror and crystal is `.npc delete`d, "
        "the reward item 23122 and the source item 22950 are taken out of the bags, `.quest remove 9310`, the events are read 150 s later and stopped again if active; the Again step after it and the Setup do the quest's clean-up too (as in the Stormwind card). "
        "What stays: the Argent Dawn standing (+50), One's place, god mode.",
        "THE FIGHT: the Start is read as a GM for its first 4 s (the points), then as a player: four Flameshockers at the four points within 5 yd of the pallid point (P1, 1.5-6.85 s), then the horror (P3) and the five units made at its place (H1); "
        "the Kill hops One onto the horror, on the floor `.gps` names under it, where its run ends (One hops after it while it runs) and is his swing at it (A8, up to three tries, each at a run's end), then a recorded FALLBACK `.damage 99999` in his reach, and the Faint Necrotic Crystal 16531 appears (H6, the else branch: Undercity is not zone 1519); One is a GM for 3 s after the kill (the escorts drop him); the Crystal step is quest 9310 and the crystal's 30 s (C1), the Turn-in is Rukag's; after the Restore the Again step reads C5 on a summoned crystal.",
        "KNOWN FAILS: (1) the rows packages `sx-rows` and `sx-rows-2` are applied on the rows worlds and say every clause of this card (it has no walk clause, so SX-WALK is not read here, and the Undercity escorts follow): no step carries an `expect_fail`, on %s or on a C++ world. "
        "(2) C5 is read here too by the crystal's npc flags after the Restore, on both modes (a quest giver only with the quest in the log: no service for a 1.12 client, so no click; D11 has no side a player sees). (3) D9 is equal on rows, no core request; SX-EVSTOP: core note 1, the Restore's second stop; SX-OWNSUMMON: the escorts' corpses leaving with the horror are not read. "
        "(4) Module defects are notes; this card meets item 5 (the yell before the creature is in the map, H4)." % ef,
        "SHEET POINTS NOT FOLLOWED: (1) A8's 1.5 s is not read: the swing's start is the client's; "
        "(2) the zone read of H6 (`.gps`, open check 6.3) is not made: the crystal's entry 16531 is the judge; (3) the Turn-in is the SHEET's FALLBACK hop to 20 yd of Rukag (the walk is 400 yd); (4) the escorts' follow and the horror's loot are not read (the Stormwind card reads them); "
        "(5) H1 as in the Stormwind card (five creates at the pallid point's place); (6) the Restore sends no `.god off`. About 7 min.",
    ]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------
# the cards

CARDS = []
COVERS = ["modules/mod-event-scourge-invasion/", "sql:world.game_event:129-130", "sql:world.game_event_creature:129-130",
          "sql:world.creature_template:16383,16394,16382,16431,16531,20099,20100", "sql:world.quest_template:9292,9310"]
RF = lambda *steps: {"i3": list(steps), "w1": list(steps)}  # noqa: E731
# the Stormwind horror: the walk clauses (A5 in the Start and the Escort, F7 in the Crystal) on the rows worlds, SX-WALK
HORROR_EF = {"i3": ["Start", "Escort", "Crystal"], "w1": ["Start", "Escort", "Crystal"]}


def make_all():
    CARDS.append(Card("sx-sw-flameshocker", "Stormwind", "Scourge Invasion: the Stormwind flameshocker point, its Flameshocker's walk, Touch, Revenge and loot, and the point's refill",
                      flameshocker_card(), 560,
                      "the fixed cost of the run: god mode, the hop to the spot 10 yd from the flameshocker point 1243130, the premise that event 129 is not active, then the event is started in the Fight step and stopped in the Restore",
                      header_for("sx-sw-flameshocker"), RF("Refill"),
                      ("n/a", "no real guard or native stands within 40 yd of the spot by the world's creature data read for this card (the nearest guard 68 is 52 yd from the nearest point); the open check 6.4 of the SHEET confirms it on the lab world"),
                      "One", COVERS))
    CARDS.append(Card("sx-sw-guards", "Stormwind", "Scourge Invasion: a Stormwind City Guard pulled by the attacker, the yells and the garrison guards, and the guard left in the world",
                      guards_card(), 240,
                      "the fixed cost of the run: god mode, the hop to the spot 22 yd from the Stormwind City Guard 189, the premise that event 129 is not active; the event is never started",
                      header_for("sx-sw-guards"), RF("Summon"),
                      ("n/a", "the guard 189 and the patroller 1976 (its patrol starts 21 yd from the spot) are the card's subjects; the world's creature data has no other unit within 30 yd of the spot but the waypoint 1242899 at 32 yd"),
                      "One", COVERS))
    CARDS.append(Card("sx-sw-horror", "Stormwind", "Scourge Invasion: the Stormwind pallid point, the horror with its escorts, its fear, its crystal and quest 9292",
                      horror_card("sw"), 720,
                      "the fixed cost of the run: god mode, the hop to the spot 10 yd from the pallid point 1242909, the premise that events 129 and 80 are not active, event 80 started for the quest ender, then event 129 is started in the Start step",
                      header_for("sx-sw-horror"), HORROR_EF,
                      ("n/a", "the flameshocker points 1242908 and 1242907 stand 29 and 43 yd from the spot: their Flameshockers come 2-5 s after the start, walk off at 5 s, ignore a player and assist only within 10 yd, so they are no premise and break no forbid; the Stormwind City Guard of the row 2567534 stands 37 yd from the pallid point, 24 yd higher (outside the module's 30 yd); no native within 40 yd by the creature data read for this card (open check 6.4)"),
                      "One", COVERS, absent=[9292]))
    CARDS.append(Card("sx-uc-horror", "Undercity", "Scourge Invasion: the Undercity pallid point, four Flameshockers, the horror with its escorts, the Faint Necrotic Crystal and quest 9310",
                      horror_card("uc"), 600,
                      "the fixed cost of the run: god mode, the hop to the spot 10 yd from the pallid point 1243014, the premise that events 130 and 80 are not active, event 80 started for the quest ender, then event 130 is started in the Start step",
                      header_for("sx-uc-horror"), {},
                      ("n/a", "the four flameshocker points 1243015-1243018 stand within 5 yd of the pallid point, so four Flameshockers come first and are the card's own; no native is listed by the creature data read for this card (open check 6.4)"),
                      "Orko", COVERS, absent=[9310]))


def render(c):
    text = render_one(c)
    if c.party != "One":
        text = re.sub(r"\bOne\b", c.party, text)
    return text


def render_one(c):
    L = []
    L.append("# GENERATED by test-cases/Scourge-Invasion/sx_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Scourge-Invasion/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1, the world with mod-event-scourge-invasion loaded. Rows run: i3, the world with the module not loaded. Those are defaults: the card runs on any C++ / rows lab world, Linux or Windows (w2 / w1 included), ALONE on the world (`.event start` is world-wide).")
    L.append("# Plays like a player: the walk, the pull, the swings, the loot and the quest's clicks; GM only for the setup (`.gm`, `.god`, `.go` to the spot), the event, the kill and the Restore, and the reads")
    L.append("# (`.npc aiinfo`, `.list auras`, `.gps`, `.event <id>`, `.quest status`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-event-scourge-invasion"')
    L.append("exclusive_world = true")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sx"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Scourge-Invasion"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Scourge-Invasion"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-scourge-invasion/", "core:sql/database_updates/world/20261118860000_world.sql",
              "core:sql/database_updates/world/20261119070000_world.sql", "trt:crates/trt/"]:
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
    if c.absent:
        L.append("[setup]")
        L.append("quests_absent = %s" % tv(c.absent))
        L.append("")
    for st in finish(c.steps[0], c.steps[1:]):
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
    make_all()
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
