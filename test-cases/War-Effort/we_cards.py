import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/War-Effort/we_cards.py"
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

FLOOR = FL.Floors(os.path.join(HERE, "we_floor.tsv"), "test-cases/War-Effort/we_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
TICK = 1.35  # one rows AI tick (1.25-1.35 s)


def q(s):
    return "'" + s.replace(chr(92), chr(92) * 2).replace("'", chr(92) + "'") + "'"


def pickl(*a, **k):
    return [pick(*a, **k)]


def pick(name, every=1, mx=8):
    n = name.replace("'", chr(92) + "'")
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


# ---------------------------------------------------------------------------------------------------------------------------------------- the Lua blocks
# Block 1: the record. The client's own events: the dies-lines by name, the combat flag with its two clocks, the monster says, the system replies the
# card reads (`.gps`, `.wareffort info`, `.wareffortget`, `.event <id>`, `.npc aiinfo`), the dialog counters.
LUA_A = (
    "trtDie = {} trtDieT = {} trtClk = {} trtArmN = nil trtGX = nil trtGY = nil trtGZ = nil trtGG = nil trtGF = nil trtAi = nil trtSay = {} trtCur = {} trtC0 = {} trtI0 = {} trtB = {} "
    "trtWeS = nil trtWeG = nil trtEA = {} trtCB = {} trtCmb = false trtCmbT = nil trtOutT = nil trtGS = 0 trtGT = '' trtQD = 0 trtT0 = nil trtNc = 0 trtS0 = nil trtG0 = nil "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, ev in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_REGEN_DISABLED', 'PLAYER_REGEN_ENABLED', "
    "'QUEST_DETAIL', 'GOSSIP_SHOW', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_RAID_BOSS_EMOTE' }) do trtW:RegisterEvent(ev) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_REGEN_DISABLED' then trtCmb = true trtCmbT = GetTime() if trtArmN and not trtClk[trtArmN] then trtClk[trtArmN] = GetTime() trtArmN = nil end "
    "elseif event == 'PLAYER_REGEN_ENABLED' then trtCmb = false trtOutT = GetTime() "
    "elseif event == 'QUEST_DETAIL' then trtQD = trtQD + 1 "
    "elseif event == 'GOSSIP_SHOW' then trtGS = trtGS + 1 trtGT = tostring(GetGossipText()) "
    "elseif string.find(event, 'MONSTER', 1, true) or event == 'CHAT_MSG_RAID_BOSS_EMOTE' then table.insert(trtSay, { GetTime(), tostring(arg1) }) "
    "else local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, gg, gf = string.find(m, 'GroundZ: ([%-%d%.]+)%s+FloorZ: ([%-%d%.]+)') if gg then trtGG = tonumber(gg) trtGF = tonumber(gf) end "
    "local _, _, s = string.find(m, '^Stage: .-%((%d+)%)') if s then trtWeS = tonumber(s) end "
    "local _, _, g = string.find(m, '^Gong Ring Time: .-%((%d+)%)') if g then trtWeG = tonumber(g) end "
    "local _, _, id, cur = string.find(m, '%[(%d+)%] Current %[(%d+)%]') if id then trtCur[tonumber(id)] = tonumber(cur) end "
    "local _, _, ev = string.find(m, 'Event (%d+): ') if ev then trtEA[tonumber(ev)] = (string.find(m, '[active]', 1, true) ~= nil) end "
    "if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "if string.find(m, 'Kalimdor', 1, true) then table.insert(trtSay, { GetTime(), m }) end "
    "else local _, _, nm = string.find(m, '^(.+) dies%.') if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieT[nm] = GetTime() end end end end) end "
    "return 'we watch' end "
    "return 'we helpers a'")

# Block 2: the reads and the player's way through a dialog.
LUA_B = (
    # a monster line (substring) by the client's clock against trtT0, stamped just before the command that starts the timer
    "function trtsaid(tag, sub, lo, hi) local b = nil for i = 1, table.getn(trtSay) do if string.find(trtSay[i][2], sub, 1, true) then b = trtSay[i][1] break end end "
    "if not b then return 'we ' .. tag .. ' ok=none end' end if not trtT0 then return 'we ' .. tag .. ' ok=noclock end' end "
    "local d = b - trtT0 return 'we ' .. tag .. ' ok=' .. ((d >= lo and d <= hi) and 'yes' or 'no') .. ' dt=' .. string.format('%.2f', d) .. ' end' end "
    "function trtnsay(tag, sub) local n = 0 for i = 1, table.getn(trtSay) do if string.find(trtSay[i][2], sub, 1, true) then n = n + 1 end end return 'we ' .. tag .. ' n=' .. n .. ' end' end "
    # the last `.gps` reply against a point
    "function trtat(tag, px, py, r) if not trtGX then return 'we ' .. tag .. ' ok=nogps end' end "
    "local d = math.sqrt((trtGX - px) ^ 2 + (trtGY - py) ^ 2) return 'we ' .. tag .. ' ok=' .. (d <= r and 'yes' or 'no') .. ' d=' .. string.format('%.1f', d) .. ' end' end "
    # the last `.gps` reply against the nearest of a list of points
    "function trtatany(tag, r, pts) if not trtGX then return 'we ' .. tag .. ' ok=nogps end' end local b = 1000000 "
    "for i = 1, table.getn(pts), 2 do local d = math.sqrt((trtGX - pts[i]) ^ 2 + (trtGY - pts[i + 1]) ^ 2) if d < b then b = d end end "
    "return 'we ' .. tag .. ' ok=' .. (b <= r and 'yes' or 'no') .. ' d=' .. string.format('%.1f', b) .. ' end' end "
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the player's dialog: the available quest by a substring of its title, the accept, the turn-in step by step
    "function trtavail(sub) if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } local n = 0 "
    "for i = 1, table.getn(a), 2 do n = n + 1 if string.find(tostring(a[i]), sub, 1, true) then SelectGossipAvailableQuest(n) return 'avail' end end end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), sub, 1, true) then SelectAvailableQuest(i) return 'avail' end end end return 'none' end "
    "function trtacc() if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end return 'none' end "
    "function trtturn() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward(0) end return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtqf() if (QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible()) or (QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible()) "
    "or (QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible()) then return 'yes' end return 'no' end "
    "function trtq(t) for i = 1, GetNumQuestLogEntries() do local q, l, tag, h, c, done = GetQuestLogTitle(i) if q == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
    # the page as the player reads it: the text, the quest lines (titles), the active ones
    "function trtgossip(tag) local t = '' local av = '' local ac = '' "
    "if GossipFrame and GossipFrame:IsVisible() then t = tostring(GetGossipText()) local a = { GetGossipAvailableQuests() } "
    "for i = 1, table.getn(a), 2 do av = av .. '[' .. tostring(a[i]) .. ']' end local c = { GetGossipActiveQuests() } "
    "for i = 1, table.getn(c), 2 do ac = ac .. '[' .. tostring(c[i]) .. ']' end "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = tostring(GetGreetingText()) "
    "for i = 1, GetNumAvailableQuests() do av = av .. '[' .. tostring(GetAvailableTitle(i)) .. ']' end "
    "for i = 1, GetNumActiveQuests() do ac = ac .. '[' .. tostring(GetActiveTitle(i)) .. ']' end "
    "elseif QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = 'quest detail ' .. tostring(GetTitleText()) "
    "else return 'we ' .. tag .. ' closed end' end t = string.gsub(t, '%s+', ' ') "
    "return 'we ' .. tag .. ' avail=' .. av .. ' active=' .. ac .. ' text=' .. t .. ' qf=' .. trtqf() .. ' end' end "
    "return 'we helpers b'")


def lua_chunks():
    return [lua(LUA_A, "the card's Lua helpers: the record of the dies-lines, the combat flag, the monster says and the system replies"),
            lua(LUA_B, "the card's second block of Lua helpers: the monster lines against a clock, the `.gps` read against a point, the bag scan, the player's dialog"),
            lua("return trtwatch()", "the record is armed")]


SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.gps`, `.quest add`, `.quest remove`, `.quest status` take the server's selection")
GM_ON = [say(".gm on", "FALLBACK, a GM act: the lead is a GM for the hop"), w(1)]
GM_OFF = [say(".gm off", "the lead is a player again: no GM"), w(2)]


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def hold_since(var, secs, every=0.5, mx=400, mk=None, c=None):
    """Hold until the client clock `var` is `secs` old."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=mx, mk=mk, c=c)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there."""
    return [SELF, w(0.5), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"), w(2), mark(mk)]


def hop_to(name, tag, what):
    """The lead hops onto the live spot of the selected unit: `.gps` reads the selection's place and the floor under it, `.go xyz` lands there.
    The z is the highest of the unit's z, the `.gps` FloorZ and its GroundZ (when that is at most 8 yd above the unit), plus 0.5 yd: a running
    unit's z is its spline's, a straight line between its points that can run under the terrain (i3-20261122-111159 10:20:04: z -5.4 over the
    ground -3.8; i1-20261122-082312 07:33:15: z 1.4 over 2.3), and a hop onto that z falls through the floor."""
    hz = ("local h = trtGZ if trtGF and trtGF > h then h = trtGF end if trtGG and trtGG > h and trtGG - trtGZ <= 8 then h = trtGG end ")
    return [lua("trtGX = nil trtGG = nil trtGF = nil return 'we %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, setup: the place of %s and the floor under it (`.gps` reads the selection)" % what),
            until("return trtGX ~= nil and trtGG ~= nil", every=0.25, mx=40, c="the `.gps` reply with its floor line, up to 10 s"),
            lua("if UnitName('target') == %s and UnitHealth('target') > 0 and trtGX then %sSendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, h + 0.5), 'SAY') return 'we %s hop=sent' end return 'we %s hop=none'"
                % (q(name), hz, tag, tag), "FALLBACK, setup: the lead hops onto the live spot of %s, on the floor under it (the shortest legal way to the subject)" % what), w(2), mark(tag + "e")]


def gps_pick(name, tag, what):
    """The place of a unit picked by name, read by `.gps` (no hop): the reply is in trtGX / trtGY."""
    return pickl(name, every=0.5, mx=16) + [w(0.5), lua("trtGX = nil return 'we %s armed'" % tag), mark(tag),
                                          say(".gps", "FALLBACK, a GM read: the place of %s (the selection)" % what),
                                          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s")]


def hop_near(name, toward=None, still=False, off=2.5):
    """The lead hops `off` yd from the live spot of the selected unit (toward the point `toward` when given), so the click that follows is in
    reach: `.gps` reads the selection's place and `.go xyz` lands him there (the server's z plus 0.5 yd). A player's FollowUnit is refused on a
    creature (ERR_INVALID_FOLLOW_TARGET), and the runner's click stops the run on a unit out of reach (5.56 yd), so the hop comes first. With
    `still` (a walker) the hop waits for three `.gps` replies 0.5 s apart within 0.5 yd of each other (he stands at a waypoint; his walk is
    1.25 yd a read), hopping onto him every 2 s while he walks so he never leaves sight; at most 90 s."""
    n = q(name)
    test = "UnitName('target') == %s and UnitHealth('target') > 0" % n
    if still:
        rd = [lua("trtCh = 0 trtSt = 0 trtGX = nil trtHX = nil return 'we chase armed'"),
              until("if not (%s) then TargetByName(%s, true) return false end if trtGX then if trtHX and math.sqrt((trtGX - trtHX) ^ 2 + (trtGY - trtHY) ^ 2) < 0.5 then "
                    "trtSt = trtSt + 1 else trtSt = 0 end trtHX = trtGX trtHY = trtGY trtHZ = trtGZ trtGX = nil if trtSt >= 2 then return true end "
                    "trtCh = trtCh + 1 if trtCh >= 4 then trtCh = 0 SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtHX, trtHY, trtHZ + 0.5), 'SAY') end end "
                    "SendChatMessage('.gps', 'SAY') return false" % (test, n), every=0.5, mx=180,
                    c="FALLBACK, a GM read and hops: the place of %s every 0.5 s (the selection) until he stands at a waypoint, at most 90 s; while he walks the lead hops onto him every 2 s" % name)]
    else:
        rd = [lua("trtGX = nil trtHX = nil return 'we hop armed'"), say(".gps", "FALLBACK, a GM read: the place of %s (`.gps` reads the selection)" % name),
              until("if trtGX then trtHX = trtGX trtHY = trtGY trtHZ = trtGZ return true end return false", every=0.25, mx=40, c="the `.gps` reply, up to 10 s")]
    if toward:
        aim = "local dx = %g - trtHX local dy = %g - trtHY local d = math.sqrt(dx * dx + dy * dy) if d < 0.1 then dx = 1 dy = 0 d = 1 end " % toward
    else:
        aim = "local dx = 1 local dy = 0 local d = 1 "
    go = ("if (%s) and trtHX then %sSendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtHX + dx / d * %g, trtHY + dy / d * %g, trtHZ + 0.5), 'SAY') "
          "return 'we hop=sent end' end return 'we hop=none end'" % (test, aim, off, off))
    return rd + [lua(go, "FALLBACK, a GM act: the lead hops %g yd from %s, the shortest legal way into reach (the runner's click never walks)" % (off, name)), w(1.5)]


def near_click(name, guid, c, toward=None, still=False):
    """The player's way to a click on a unit: selected, the hop into reach (`hop_near`), then the click."""
    return [pick(name, every=0.5, mx=16), w(0.5)] + hop_near(name, toward, still) + [A({"click": guid}, c), w(1)]


def close_dlg():
    return [lua("CloseGossip() CloseQuest() TargetUnit('player') return 'we closed'", "the dialog is closed and the lead selects himself"), w(1)]


def accept(name, guid, sub, toward=None):
    """The accept as a player does it: click, the quest line of the gossip page, the details page, Accept."""
    return near_click(name, guid, "the click on %s opens its page" % name, toward) + [
        until("return trtavail(%s) == 'avail'" % q(sub), every=1, mx=12, c="the lead picks the quest line of the page (a title with %s)" % sub),
        until("return trtacc() == 'accepted'", every=1, mx=12, c="the details page is up: the lead accepts"), w(1)] + close_dlg()


def turn_in(name, guid, mk, toward=None, still=False):
    """The turn-in as a player does it: click, the active quest, the progress page (Continue), the reward page (Complete); `mk` is the reward.
    A walker's pause at a waypoint is 5 s, so his pages are turned every 0.5 s."""
    ev = 0.5 if still else 1
    return near_click(name, guid, "the click on %s opens its page" % name, toward, still) + [
        until("return trtturn() == 'reward'", every=ev, mx=int(15 / ev), mk=mk, c="the lead turns the quest in (the page's active quest, Continue, Complete), the mark is the reward"), w(2)] + close_dlg()


def stage_read(tag):
    return [lua("trtWeS = nil trtWeG = nil return 'we stage armed'"), mark(tag), say(".wareffort info", "FALLBACK, a GM read: G1, the war effort's stage and the gong ring time"), w(3), mark(tag + "e")]


HORDE = "1"  # the commands' team is a number (ExtractUInt32): 0 Alliance, 1 Horde; a word fails the extraction and reads as 0


def team_txt(team):
    return " of the Horde (team 1)" if team == HORDE else ""


def counter_get(item, team=""):
    return [say(".wareffortget %d%s" % (item, (" " + team) if team else ""), "FALLBACK, a GM read: the stock counter %d%s" % (item, team_txt(team))), w(1.5)]


def counter_set(item, n, team=""):
    """The set also records the value as the counter's base: `counter_delta` reads the gain against the last value the card set (the
    Setup's record `trtC0` is the value before the card, which only the Restore uses)."""
    return [say(".wareffortset %d %d%s" % (item, n, (" " + team) if team else ""), "FALLBACK, a GM act: the stock counter %d%s is set to %d" % (item, team_txt(team), n)), w(1.5),
            lua("trtCB[%d] = %d return 'we base c%d=%d'" % (item, n, item, n), "the base of the counter's gain is the value just set")]


def qstatus_rewarded(qid, quote, after, before):
    """`.quest status` prints `Quest ID: <id> - [<STATUS>] - Rewarded: Yes|No (...)` (Commands.cpp, QuestStatusToString): a rewarded quest is
    COMPLETE (or NONE) with Rewarded: Yes."""
    return E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % qid, "chat", any_=["Quest ID: %d - [NONE] - Rewarded: Yes" % qid], after=after, before=before, mn=1, quote=quote)


def ev_read(tag, ev):
    return [lua("trtEA[%d] = nil return 'we ev armed'" % ev), mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: G2, the game event %d as the server holds it" % ev), w(1.5),
            lua("local v = trtEA[%d] return 'we %s ev%d active=' .. ((v == nil) and 'none' or (v and 'yes' or 'no')) .. ' end'" % (ev, tag, ev),
                "the event's state as the reply read it (yes, no; none when no `.event` reply came)"), w(1), mark(tag + "e")]


def ev_check(tag, ev, active, quote, premise=False):
    return E("we %s ev%d active=%s end" % (tag, ev, "yes" if active else "no"), "lua", after=tag, before=tag + "e", mn=1, premise=premise, quote=quote)


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'we ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=40, c="the `.npc aiinfo` reply, up to 10 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, tag="ai"):
    return [E(cls, "chat", any_=ROWS_AI, after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world) or %s (the rows world); neither, and the world cannot be judged" % (who, cls, " / ".join(ROWS_AI))),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npc_flags_read(tag, what):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: the npc flags of %s as the server holds them" % what), w(2), mark(tag + "e")]


def bag_arm(items):
    return lua("trtB = {} " + " ".join("trtB[%d] = trtcount(%d)" % (i, i) for i in items) + " return 'we bag armed'", "the bag counts before the turn-in")


def bag_read(tag, items, what):
    body = " .. ' ' .. ".join("'d%d=' .. (trtcount(%d) - trtB[%d])" % (i, i, i) for i in items)
    return lread(tag, "return 'we %s ' .. %s .. ' end'" % (tag, body), what, wait=0.5)


def quest_status(tag, qid, what):
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def setup_core(spot, pre_wait=8):
    """The shared first actions of every Setup: a GM for the hop only, visible, the helpers, the premise that the stage is COLLECTION (the card
    moves it), the start values recorded (stage, gong time) for the Restore; the hop to the spot is the caller's."""
    a = [mark("s0"), say(".gm on", "FALLBACK, setup: a GM for the hop"), w(1),
         say(".gm visible on", "FALLBACK, setup: the lead is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches the lead as any player"), w(0.5)]
    a += lua_chunks() + [SELF, w(0.5)]
    a += [say(".wareffort setstage 0", "FALLBACK, setup: a stage left behind by an earlier card goes back to COLLECTION"), w(3)]
    for team in (0, 1):
        for item in (2840, 8831, 4304, 6887, 14529):   # the saved counters 30024-30033, which an earlier card or run leaves behind
            a += [say(".wareffortset %d 0 %d" % (item, team), "FALLBACK, setup: the shared stock counter %d of team %d starts empty" % (item, team)), w(0.5)]
    a += stage_read("v0")
    a += [lua("trtS0 = trtWeS trtG0 = trtWeG return 'we rec stage=' .. tostring(trtS0) .. ' gong=' .. tostring(trtG0) .. ' end'",
              "recorded: the stage and the gong ring time before the card (the Restore puts them back)"), w(1)]
    return a


def setup_checks():
    return [E("Stage: Collection", "chat", after="v0", before="v0e", mn=1, premise=True,
              quote="G1: `.wareffort info` prints \"Stage: Collection\" before the card (the card moves the stage and judges only from COLLECTION; otherwise cannot judge, and the Restore still runs)"),
            E("we rec stage=0 ", "lua", after="v0", mn=1, premise=True, quote="G1: the start stage was read (0, COLLECTION); the Restore puts it back"),
            FERR("s0", "a console error while the Setup plays")]


def restore_stage():
    return [lua("if trtS0 then SendChatMessage('.wareffort setstage ' .. trtS0, 'SAY') return 'we r stage=' .. trtS0 end SendChatMessage('.wareffort setstage 0', 'SAY') return 'we r stage=0'",
                "FALLBACK, restore: the stage back to the one the Setup read (COLLECTION, 0), which stops the card's events"), w(3)]


def restore_counters(items):
    out = []
    for (item, team) in items:
        t = (" " + team) if team else ""
        out += [lua("if trtC0[%d] then SendChatMessage('.wareffortset %d ' .. trtC0[%d] .. '%s', 'SAY') return 'we r c%d=' .. trtC0[%d] end return 'we r c%d=none'" % (item, item, item, t, item, item, item),
                    "FALLBACK, restore: the stock counter %d back to the value the Setup read" % item), w(1.5)]
    return out


def restore_items(items):
    out = []
    for i in items:
        out += [lua("local n = trtcount(%d) - (trtI0[%d] or 0) if n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') end return 'we r item%d=' .. n" % (i, i, i, i),
                    "FALLBACK, restore: the items the card gave (the bought, the rewards) are taken out of the bags"), w(1.5)]
    return out


def items_record(items):
    return lua("trtI0 = {} " + " ".join("trtI0[%d] = trtcount(%d)" % (i, i) for i in items) + " return 'we i0 recorded'", "recorded: the bag counts before the card")


def collector_reset(name):
    """The collector killed and respawned (the quest-giver flag the module removed at the goal never comes back by itself, C10): a pick by exact name, a GM line sent only while it is the selection. Two seconds after the `.die` the selection is no longer the collector (the lab runs), so the corpse is picked again by name before the `.respawn`."""
    return [pick(name, every=0.5, mx=16), w(0.5),
            lua("if UnitName('target') == %s and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'we r die sent' end return 'we r die none'" % q(name),
                "FALLBACK, restore: the collector is killed (a line sent only while it is the selection)"), w(2),
            pick(name, every=0.5, mx=16), w(0.5),
            lua("if UnitName('target') == %s then SendChatMessage('.respawn', 'SAY') return 'we r respawn sent' end return 'we r respawn none'" % q(name),
                "FALLBACK, restore: and respawned, so its quest-giver flag is back"), w(3), SELF, w(0.5)]


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, trash, party, covers, absent=None, companion=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail = setup_why, header, expect_fail
        self.trash, self.trash_why = trash
        self.party, self.covers, self.absent = party, covers, absent or []
        self.companion = companion
        self.timeout = timeout_of(est)


def spell_checks(sp, anc, pm, who, rows_note, record=False):
    """The windows of one timed spell from the anchor line: the first in [lo, hi] (the SHEET's range already holds the rows tick), a forbid before it, and the Nth by a
    count at the cumulative upper edge. `record` makes the clauses plain reads (a chance or a spell the card does not judge)."""
    sid, name, flo, fhi, rhi, nrep = sp
    txt = "spell %d by %d" % (sid, who)
    out = []
    if record:
        out.append(E(txt, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=45, mn=0, mx=99,
                     quote="%s: %s (%d) is cast (recorded, not asserted: the window opens at %g s from the first attack line)" % (rows_note, name, sid, flo)))
        return out
    out.append(E(txt, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=fhi, mn=1,
                 quote="%s: %s (%d) is cast within %g s of the boss's first attack line (the C++ timer, one rows tick of %g s and 0.5 s on each side: %g-%g s)" % (rows_note, name, sid, fhi, TICK, flo, fhi)))
    out.append(F(txt, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=round(flo - 0.1, 2),
                 quote="%s: no %s (%d) before %g s (the first window opens at %g s)" % (rows_note, name, sid, flo - 0.1, flo)))
    # a cast is counted by its `start` line: a spell that hits two targets (Cleave, Thunderclap) has a `spell` line per target
    stx = "start %d by %d" % (sid, who)
    for k in range(1, nrep + 1):
        win = round(fhi + k * rhi, 2)
        out.append(E(stx, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=win, mn=k + 1,
                     quote="%s: %d casts of %s (%d, counted by the `start` lines) within %g s (the first window plus %d repeats of up to %g s)" % (rows_note, k + 1, name, sid, win, k, rhi)))
    return out


def counters_record(items, team=""):
    body = " ".join("trtC0[%d] = trtCur[%d]" % (i, i) for i in items)
    cnt = " ".join("if trtC0[%d] then n = n + 1 end" % i for i in items)
    return lua("local n = 0 %s %s return 'we rec cnt=' .. n .. ' end'" % (body, cnt), "recorded: the stock counters before the card (the Restore puts them back)")


def counter_delta(tag, item, team=""):
    return [lua("trtCur[%d] = nil return 'we %s armed'" % (item, tag)), mark(tag),
            say(".wareffortget %d%s" % (item, (" " + team) if team else ""), "FALLBACK, a GM read: the stock counter %d after the turn-in" % item), w(2),
            lua("return 'we %s d%d=' .. tostring((trtCur[%d] or -1) - (trtCB[%d] or trtC0[%d] or -1000000)) .. ' end'" % (tag, item, item, item, item),
                "the counter against the last value the card set (else the one the Setup recorded)"), w(1), mark(tag + "e")]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# we-collector-if

SN = "Sergeant Stonebrow"
IF_AT = (-4930.9, -1230.05)  # the card's spot in front of him: every hop to a click lands on this side
SNOWFALL = "Field Marshal Snowfall"


def resight(far, spot, tag):
    """The piles the server holds spawned: the lead hops out of sight and back, and the `go+` lines of the arrival (between `tag` and
    `tag`e) are the spawned piles. A pile spawned while the lead stands in sight is a separate clause (the in-sight `go+`)."""
    return [say(far, "FALLBACK, a GM act: the hop out of sight of the piles"), w(6),
            say(spot, "FALLBACK, a GM act: and back (the wire's `go+` lines of this arrival are the piles the server holds spawned)"), mark(tag), w(8), mark(tag + "e")]


def collector_if():
    spot = FLOOR.go(0, -4930.9, -1230.05, 501.64, "8 yd in front of Sergeant Stonebrow (guid 110004), Ironforge")
    far = FLOOR.go(0, -5582.0, -526.0, 400.76, "Kharanos, out of sight of the Ironforge piles, for the re-sight hop")
    items = [2840, 21436, 21509]
    a = setup_core(spot)
    a += [items_record(items)]
    for it in (2840, 3575, 12359):
        a += counter_get(it)
    a += [counters_record([2840, 3575, 12359]), w(1)]
    a += counter_set(2840, 100) + counter_set(3575, 0) + counter_set(12359, 0)
    a += [SELF, w(0.5)]
    for qid in (8795, 8492, 8493):
        a += [say(".quest remove %d" % qid, "FALLBACK, setup: the quest is out of the log and not rewarded, so the card starts from the beginning of the chain"), w(1)]
    a += [say(".additem 2840 60", "FALLBACK, setup: sixty Copper Bars for the three turn-ins (the goods the quests ask for)"), w(1.5)]
    a += [say(spot, "FALLBACK, setup: the hop to the spot, 8 yd in front of Sergeant Stonebrow (the floor is the server's, we_floor.tsv)"), w(8)]
    a += GM_OFF
    a += [mark("hold0"), w(65), mark("hold0e")]
    a += pickl(SN) + [w(0.5)] + aiinfo_read("Sergeant Stonebrow") + [SELF, w(0.5)]
    chk = setup_checks() + [E("we rec cnt=3 end", "lua", after="v0", mn=1, premise=True, quote="G1: the three stock counters were read (2840, 3575, 12359); the Restore puts them back")]
    chk += aiinfo_checks("npc_AQwar_collectorAI", "Sergeant Stonebrow (15383)")
    setup = Step("Setup", "Setup: the stage read, the counters recorded and set (2840 to 100, the bar type's other two to 0), the quests out, sixty bars in the bag, the hop to Stonebrow, the piles down", a, chk, control=True, timeout=240)

    # Herald
    a = [SELF, w(0.5), say(".quest add 8795", "FALLBACK, a GM act: the herald quest is given (the herald stands in another part of the city; the shortest legal way is the quest itself)"), w(1),
         say(".quest complete 8795", "FALLBACK, a GM act: and completed, so the turn-in is the player's click"), w(1)]
    a += turn_in(SNOWFALL, 110000, "hr", toward=IF_AT, still=True) + quest_status("hq", 8795, "C15: the herald quest as the server holds it")
    chk = [qstatus_rewarded(8795, "C15: the herald quest 8795 is rewarded (the turn-in at Field Marshal Snowfall: the lead hopped to him at a waypoint and clicked)", "hq", "hqe")]
    herald = Step("Herald", "Herald: quest 8795 turned in at Field Marshal Snowfall, who walks his waypoints (the lead hops to him where he stands and clicks)", a, chk, timeout=200)

    # Gossip
    a = [mark("g0")] + near_click(SN, 110004, "the click on Sergeant Stonebrow opens his page", IF_AT) + [w(1)]
    a += lread("g1", "return trtgossip('g1')", "C8: the page as the player reads it: the text and the quest lines", wait=0.5) + close_dlg()
    chk = [E("I need more copper bars!", "lua", after="g1", before="g1e", mn=1, quote="C8: the page carries the progress text 7824 \"I need more copper bars!\" (the stock is below the goal)"),
           E("Needs Copper Bars", "lua", after="g1", before="g1e", mn=1,
             quote="C8, C15: the quest line 8492 stands on the page (the herald quest is rewarded, 8492 is the next of the chain)")]
    gossip = Step("Gossip", "Gossip: a click on Sergeant Stonebrow: the progress text and the quest line 8492", a, chk, timeout=120)

    # Turn-in
    a = [mark("t1"), bag_arm([21436, 21509])] + accept(SN, 110004, "Needs Copper Bars", IF_AT) + turn_in(SN, 110004, "rt1", IF_AT)
    a += bag_read("b1", [21436, 21509], "C14: the bag's gain after the turn-in: 10 of 21436 and 1 of 21509")
    a += [SELF, w(0.5)] + counter_delta("a1", 2840) + quest_status("q1", 8492, "C15: quest 8492 as the server holds it") + [mark("t1e")]
    chk = [E("we b1 d21436=10 d21509=1 end", "lua", after="b1", before="b1e", mn=1, quote="C14: the first quest of the pair gives 10 x 21436 and 1 x 21509 (the world row)"),
           E("we a1 d2840=20 end", "lua", after="a1", before="a1e", mn=1, quote="C9: the stock counter 2840 is the value the Setup set (100) plus 20: Current [120]"),
           F("we a1 d2840=40 end", "lua", after="a1", before="a1e", quote="D19: never +40, the turn-in is counted once (the hook returns true on the C++ world; the rows' script does not run twice)"),
           qstatus_rewarded(8492, "C14, C15: quest 8492 is rewarded", "q1", "q1e"),
           F("emote 4 by 15383", "wire", after="t1", before="t1e", quote="C9: no cheer before the goal")]
    turnin = Step("Turn-in", "Turn-in: quest 8492 accepted and turned in at Sergeant Stonebrow: the reward, the counter + 20, never + 40", a, chk, timeout=240)

    # Repeat
    a = [mark("t2"), bag_arm([21436, 21509])] + accept(SN, 110004, "Needs More Copper Bars", IF_AT) + turn_in(SN, 110004, "rt2", IF_AT)
    a += bag_read("b2", [21436, 21509], "C14: the bag's gain after the repeatable turn-in: 1 of 21436 and 1 of 21509")
    a += [SELF, w(0.5)] + counter_delta("a2", 2840) + [mark("t2e")]
    chk = [E("we b2 d21436=1 d21509=1 end", "lua", after="b2", before="b2e", mn=1, quote="C14: the repeatable quest gives 1 x 21436 and 1 x 21509"),
           E("we a2 d2840=40 end", "lua", after="a2", before="a2e", mn=1, quote="C9: the stock counter 2840 is the value the Setup set (100) plus 40: Current [140]"),
           F("emote 4 by 15383", "wire", after="t2", before="t2e", quote="C9: no cheer before the goal")]
    repeat = Step("Repeat", "Repeat: the repeatable quest 8493 accepted and turned in: the reward 1 + 1, the counter + 40", a, chk, timeout=240)

    # Goal
    a = [lua("trtT0 = GetTime() return 'we goal armed'"), mark("gl")] + counter_set(2840, 14980) + [hold_since("trtT0", 66, mk="gl65"), mark("gle")]
    a += resight(far, spot, "gs")
    a += [say(".additem 2840 20", "FALLBACK, a GM act: twenty bars for the last turn-in"), w(1.5), mark("t3"), bag_arm([21436])]
    a += accept(SN, 110004, "Needs More Copper Bars", IF_AT) + turn_in(SN, 110004, "rg", IF_AT)
    a += [SELF, w(0.5)] + counter_delta("a3", 2840)
    a += [mark("cm")] + near_click(SN, 110004, "the click on Sergeant Stonebrow at the goal opens his page", IF_AT) + [w(1)]
    a += lread("g3", "return trtgossip('g3')", "C8: the page at the goal: the complete text, no quest line, no quest frame", wait=0.5) + close_dlg() + [mark("t3e")]
    chk = [E("go+ 180780", "wire", after="gl", before="gle", mn=1,
             quote="C6: at 14980 of 41000 (tier 1) the pile 180780 is spawned within the collector's 60 s tick, seen by the lead who stands in sight"),
           F("go+ 180781", "wire", after="gl", before="gle", any_=["go+ 180782", "go+ 180783", "go+ 180784"],
             quote="C4: and no pile of a higher tier (180781-180784): the tier is the stock's fifth, 1"),
           E("go+ 180780", "wire", after="gs", before="gse", mn=1,
             quote="C4: the server holds the pile 180780 spawned at tier 1 (the `go+` lines of the lead's arrival back in sight)"),
           F("go+ 180781", "wire", after="gs", before="gse", any_=["go+ 180782", "go+ 180783", "go+ 180784"],
             quote="C4: and holds no pile of a higher tier spawned"),
           E("we a3 d2840=20 end", "lua", after="a3", before="a3e", mn=1, quote="C9: the stock counter reads 15000: the 14980 the Goal set plus 20"),
           E("emote 4 by 15383", "wire", after="rg", before="t3e", within=3.5, mn=1, quote="C9: at the goal Sergeant Stonebrow cheers (emote 4) within 3 s of the turn-in"),
           E("We have all the copper bars that we need.", "lua", after="g3", before="g3e", mn=1, quote="C8: at the goal the page carries the complete text 7823"),
           E("we g3 avail= active= ", "lua", after="g3", before="g3e", mn=1, quote="C8: no quest line on the page at the goal"),
           E("qf=no end", "lua", after="g3", before="g3e", mn=1, quote="C8: no quest frame at the goal"),
           E("emote 2 by 15383", "wire", after="cm", before="g3e", mn=1, quote="C8: the bow (emote 2) at the click at the goal")]
    goal = Step("Goal", "Goal: the stock set to 14980: tier 1 piles, then the last turn-in reaches the goal: the cheer, the complete text and the bow", a, chk, timeout=400)

    # Day
    a = [lua("trtT0 = GetTime() return 'we day armed'"), mark("da"), say(".wareffort setstage 2", "FALLBACK, a GM act: G1, the stage MOVE_1 (event 54 starts, day 1: tier 5)"), w(5)]
    a += ev_read("e54", 54) + ev_read("e22", 22) + [hold_since("trtT0", 67, mk="da65"), mark("dae")]
    a += resight(far, spot, "ds")
    chk = [E("go+ %d" % p, "wire", after="da", before="dae", mn=1,
             quote="C5, C6: on day 1 (stage 2) the tier is 5: the pile %d is spawned within 65 s of the stage change, seen by the lead who stands in sight" % p) for p in (180781, 180782, 180783, 180784)]
    chk += [E("go+ %d" % p, "wire", after="ds", before="dse", mn=1,
              quote="C5: on day 1 the server holds the pile %d spawned (the `go+` lines of the lead's arrival back in sight)" % p) for p in (180780, 180781, 180782, 180783, 180784)]
    chk += [F("go- 180780", "wire", after="da", before="dae", quote="C5: the pile 180780 stays (it is of every tier)"),
            ev_check("e54", 54, True, "G2: the game event 54 is active at stage 2"), ev_check("e22", 22, True, "G2: the game event 22 (the collectors) is active at stage 2")]
    day = Step("Day", "Day: the stage to 2: the tier by the day (5): all five piles", a, chk, timeout=240)

    # Day 5
    a = [lua("trtT0 = GetTime() return 'we day5 armed'"), mark("db"), say(".wareffort setstage 6", "FALLBACK, a GM act: G1, the stage MOVE_5 (day 5: tier 1)"), hold_since("trtT0", 67, mk="db65"), mark("dbe")]
    a += [say(far, "FALLBACK, a GM act: the hop out of sight of the piles (a pile that is out of tier is not sent again)"), w(6),
          say(spot, "FALLBACK, a GM act: and back (the wire's `go+` lines of this arrival are the piles the server holds spawned)"), mark("rs"), w(8), mark("rse")]
    chk = [E("go+ 180780", "wire", after="rs", before="rse", mn=1, quote="C5, C6: on day 5 (stage 6) the tier is 1: the pile 180780 is spawned when the lead is back in sight"),
           F("go+ 180781", "wire", after="rs", before="rse", any_=["go+ 180782", "go+ 180783", "go+ 180784"],
             quote="C5, C6: and no other pile (the out-of-tier ones are despawned, none sent on the arrival)")]
    day5 = Step("Day 5", "Day 5: the stage to 6: the tier by the day (1): only the first pile when the lead is back in sight", a, chk, timeout=240)

    # Restore
    a = [SELF, w(0.5)] + restore_stage() + restore_counters([(2840, ""), (3575, ""), (12359, "")])
    for qid in (8795, 8492, 8493):
        a += [say(".quest remove %d" % qid, "FALLBACK, restore: the quest is out of the log and not rewarded (the next run starts the same)"), w(1)]
    a += restore_items([2840, 21436, 21509]) + collector_reset(SN)
    a += [lua("return 'we hold1 armed'"), mark("hold1"), w(65), mark("hold1e")]
    a += [lua("trtWeS = nil trtCur[2840] = nil trtCur[3575] = nil trtCur[12359] = nil return 'we back armed'"), mark("rb"), say(".wareffort info", "FALLBACK, a GM read: the stage after the Restore"), w(2)]
    a += counter_get(2840) + counter_get(3575) + counter_get(12359)
    a += [lua("local ok = (trtWeS == trtS0) and (trtCur[2840] == trtC0[2840]) and (trtCur[3575] == trtC0[3575]) and (trtCur[12359] == trtC0[12359]) return 'we rb back=' .. (ok and 'yes' or 'no') .. ' end'",
              "the stage and the three counters against the values the Setup read"), w(1), mark("rbe")]
    a += pickl(SN) + [w(0.5)] + npc_flags_read("rf", "Sergeant Stonebrow") + [SELF, w(0.5)] + ev_read("e54b", 54)
    chk = [E("we rb back=yes end", "lua", after="rb", before="rbe", mn=1, quote="G1: the stage and the stock counters are what the Setup read"),
           E("npcFlags: 3.", "chat", after="rf", before="rfe", mn=1, quote="C10: Sergeant Stonebrow is respawned with his quest-giver flag (npcFlags 3)"),
           ev_check("e54b", 54, False, "G2: the game event 54 is not active after the Restore (stage 0)"),
           E("go-", "wire", after="hold1", before="hold1e", mn=0, mx=99, quote="C6: the piles after the Restore are the stock's (100: tier 0), recorded, not asserted")]
    restore = Step("Restore", "Restore: the stage and the counters back, the quests and items out, Stonebrow respawned, the piles read after a tick", a, chk, timeout=300)
    return [setup, herald, gossip, turnin, repeat, goal, day, day5, restore]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# we-collector-org

MAUG = "Grunt Maug"
UMALA = "Sergeant Umala"
GORCHUK = "Warlord Gorchuk"
MAUG_AT = (1658.26, -4110.67)  # the spot in front of Grunt Maug: every hop to a click on him lands on this side
UMALA_AT = (1585.32, -4174.46)  # the same for Sergeant Umala (and Warlord Gorchuk, whose waypoints run past her)


def collector_org():
    spot_t = FLOOR.go(1, 1658.26, -4110.67, 34.04, "8 yd in front of Grunt Maug (guid 111005), Orgrimmar")
    spot_l = FLOOR.go(1, 1585.32, -4174.46, 39.5, "8 yd in front of Sergeant Umala (guid 111011), Orgrimmar")
    items = [3576, 21438, 21510]
    a = setup_core(spot_t)
    a += [items_record(items)]
    for it in (3576, 4304):
        a += counter_get(it, HORDE)
    a += [counters_record([3576, 4304]), w(1)]
    a += counter_set(3576, 100, HORDE)
    a += [SELF, w(0.5)]
    for qid in (8792, 8542, 8543):
        a += [say(".quest remove %d" % qid, "FALLBACK, setup: the quest is out of the log and not rewarded, so the card starts from the beginning of the chain"), w(1)]
    a += [say(".additem 3576 40", "FALLBACK, setup: forty Tin Bars for the two turn-ins"), w(1.5)]
    a += [say(spot_t, "FALLBACK, setup: the hop to the spot, 8 yd in front of Grunt Maug (the floor is the server's, we_floor.tsv)"), w(8)]
    a += [until("if UnitName('target') ~= 'Grunt Maug' then TargetByName('Grunt Maug', true) return false end return true", every=1, mx=8), w(0.5),
          lua("if UnitName('target') == 'Grunt Maug' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') end return 'we p die'",
              "FALLBACK, setup: Grunt Maug dies and is respawned, so an earlier card leaves no flag or gossip on him"), w(2),
          until("if UnitName('target') ~= 'Grunt Maug' then TargetByName('Grunt Maug', true) return false end return true", every=0.5, mx=16),
          say(".respawn", "FALLBACK, setup: the selected Grunt Maug comes back"), w(3)]
    a += GM_OFF
    a += pickl(MAUG) + [w(0.5)] + aiinfo_read("Grunt Maug") + [SELF, w(0.5)]
    chk = setup_checks() + [E("we rec cnt=2 end", "lua", after="v0", mn=1, premise=True, quote="G1: the stock counters 3576 and 4304 (Horde) were read; the Restore puts them back")]
    chk += aiinfo_checks("npc_AQwar_collectorAI", "Grunt Maug (15460)")
    setup = Step("Setup", "Setup: the stage read, the Horde counters recorded (3576 set to 100), the quests out, forty bars in the bag, the hop to Grunt Maug", a, chk, control=True, timeout=200)

    # Herald
    a = [SELF, w(0.5), say(".quest add 8792", "FALLBACK, a GM act: the herald quest is given (the herald stands in another part of the city; the shortest legal way is the quest itself)"), w(1),
         say(".quest complete 8792", "FALLBACK, a GM act: and completed, so the turn-in is the player's click"), w(1)]
    a += turn_in(GORCHUK, 111000, "hr", toward=UMALA_AT, still=True) + quest_status("hq", 8792, "C15: the herald quest as the server holds it")
    chk = [qstatus_rewarded(8792, "C15: the herald quest 8792 is rewarded (the turn-in at Warlord Gorchuk: the lead hopped to him at a waypoint and clicked)", "hq", "hqe")]
    herald = Step("Herald", "Herald: quest 8792 turned in at Warlord Gorchuk, who walks his waypoints (the lead hops to him where he stands and clicks)", a, chk, timeout=200)

    # Turn-in
    a = [say(spot_t, "FALLBACK, a GM act: back to Grunt Maug (Warlord Gorchuk is 100 yd off; the walk is the Herald's)"), w(6), mark("t1"), bag_arm([21438, 21510])]
    a += near_click(MAUG, 111005, "the click on Grunt Maug opens his page", MAUG_AT) + [w(1)]
    a += lread("g1", "return trtgossip('g1')", "C8: the page as the player reads it: the progress text 7870 and the quest lines (recorded)", wait=0.5) + close_dlg()
    a += accept(MAUG, 111005, "Needs Tin Bars", MAUG_AT) + turn_in(MAUG, 111005, "rt1", MAUG_AT)
    a += bag_read("b1", [21438, 21510], "C14: the bag's gain after the turn-in: 10 of 21438 and 1 of 21510")
    a += [SELF, w(0.5)] + counter_delta("a1", 3576, HORDE) + [mark("t1e")]
    chk = [E("Needs Tin Bars", "lua", after="g1", before="g1e", mn=1, quote="C8, C15: the quest line 8542 stands on the page (the herald quest is rewarded)"),
           E("we b1 d21438=10 d21510=1 end", "lua", after="b1", before="b1e", mn=1,
             quote="C14: the first quest of the pair gives 10 x 21438 and 1 x 21510 (the world row 8542; the SHEET named 21509 for the second item)"),
           E("we a1 d3576=20 end", "lua", after="a1", before="a1e", mn=1, quote="C9, C18: the Horde stock counter 3576 is the value the Setup set (100) plus 20"),
           F("we a1 d3576=40 end", "lua", after="a1", before="a1e", quote="D19: never +40, the turn-in is counted once"),
           F("emote 4 by 15460", "wire", after="t1", before="t1e", quote="C9: no cheer before the goal")]
    turnin = Step("Turn-in", "Turn-in: the page of Grunt Maug, then quest 8542 accepted and turned in: the reward, the counter + 20, never + 40", a, chk, timeout=300)

    # Repeat
    a = [mark("t2"), bag_arm([21438, 21510])] + accept(MAUG, 111005, "Needs More Tin Bars", MAUG_AT) + turn_in(MAUG, 111005, "rt2", MAUG_AT)
    a += bag_read("b2", [21438, 21510], "C14: the bag's gain after the repeatable turn-in: 3 of 21438 and 1 of 21510")
    a += [SELF, w(0.5)] + counter_delta("a2", 3576, HORDE) + [mark("t2e")]
    chk = [E("we b2 d21438=3 d21510=1 end", "lua", after="b2", before="b2e", mn=1,
             quote="C14: the repeatable quest 8543 gives 3 x 21438 and 1 x 21510 (the world row; the SHEET said 1 + 1)"),
           E("we a2 d3576=40 end", "lua", after="a2", before="a2e", mn=1, quote="C9, C18: the stock counter 3576 is the value the Setup set (100) plus 40"),
           F("emote 4 by 15460", "wire", after="t2", before="t2e", quote="C9: no cheer before the goal")]
    repeat = Step("Repeat", "Repeat: the repeatable quest 8543 accepted and turned in: the reward, the counter + 40", a, chk, timeout=240)

    # Leather
    a = GM_ON + [say(spot_l, "FALLBACK, a GM act: the hop to Sergeant Umala, 8 yd in front of her (the Thick Leather collector)"), w(8)] + GM_OFF
    a += [lua("trtT0 = GetTime() return 'we leather armed'"), mark("lt")] + counter_set(4304, 13333, HORDE)
    a += pickl(UMALA) + [w(0.5)] + npc_flags_read("lf0", "Sergeant Umala at once after the set (the 60 s tick has not run)")
    a += [hold_since("trtT0", 66, mk="lt65")] + pickl(UMALA) + [w(0.5)] + npc_flags_read("lf1", "Sergeant Umala after the tick, before any click (a click at the goal takes the flag too)")
    a += [mark("cm")] + near_click(UMALA, 111011, "the click on Sergeant Umala at the goal opens her page", UMALA_AT) + [w(1)]
    a += lread("g5", "return trtgossip('g5')", "C8, C11: the page at the goal: the complete text 7846 (the Alliance id in the Horde column), recorded; no quest line", wait=0.5) + close_dlg()
    a += [SELF, w(0.5), mark("lte")]
    chk = [E("npcFlags: 3.", "chat", after="lf0", before="lf0e", mn=1, premise=True,
             quote="C3: the premise: before the collector's 60 s tick the quest-giver flag still stands (npcFlags 3); otherwise cannot judge"),
           E("npcFlags: 1.", "chat", after="lf1", before="lf1e", mn=1,
             quote="C3: after the 60 s tick the quest-giver flag is gone (npcFlags 1: the gossip flag stays), within 66 s of the set and before any click (the gossip hello at the goal also takes it, `we:373-375`)"),
           E("emote 2 by 15522", "wire", after="cm", before="g5e", mn=1, quote="C8: the bow (emote 2) at the click at the goal"),
           E("we g5 avail= active= ", "lua", after="g5", before="g5e", mn=1, quote="C8: no quest line on the page at the goal"),
           E("we g5 ", "lua", after="g5", before="g5e", mn=1, quote="C11: the complete text of the page is recorded (the first 200 characters of the page's text are in the line)")]
    leather = Step("Leather", "Leather: the thick-leather stock set to the goal: the quest-giver flag gone after the tick, then the complete text and the bow at the click", a, chk, timeout=300)

    # Restore: nothing in it can stop the run (no click); the page after it is read in a step of its own
    a = [SELF, w(0.5)] + restore_stage() + restore_counters([(3576, HORDE), (4304, HORDE)])
    a += collector_reset(UMALA)
    for qid in (8792, 8542, 8543):
        a += [say(".quest remove %d" % qid, "FALLBACK, restore: the quest is out of the log and not rewarded (the next run starts the same)"), w(1)]
    a += restore_items([3576, 21438, 21510])
    a += [lua("trtWeS = nil trtCur[3576] = nil trtCur[4304] = nil return 'we back armed'"), mark("rb"), say(".wareffort info", "FALLBACK, a GM read: the stage after the Restore"), w(2)]
    a += counter_get(3576, HORDE) + counter_get(4304, HORDE)
    a += [lua("local ok = (trtWeS == trtS0) and (trtCur[3576] == trtC0[3576]) and (trtCur[4304] == trtC0[4304]) return 'we rb back=' .. (ok and 'yes' or 'no') .. ' end'",
              "the stage and the two counters against the values the Setup read"), w(1), mark("rbe")]
    a += pickl(UMALA) + [w(0.5)] + npc_flags_read("rf", "Sergeant Umala") + [SELF, w(0.5)]
    chk = [E("we rb back=yes end", "lua", after="rb", before="rbe", mn=1, quote="G1: the stage and the Horde stock counters are what the Setup read"),
           E("npcFlags: 3.", "chat", after="rf", before="rfe", mn=1, quote="C10: Sergeant Umala is respawned with her quest-giver flag (npcFlags 3: `Creature::SetDeathState` JUST_ALIVED puts the template's flags back)")]
    restore = Step("Restore", "Restore: the stage and the counters back, Sergeant Umala respawned, the quests and items out", a, chk, timeout=300)

    # After: the page after the Restore (a click can stop the run, so it comes after everything the Restore puts back)
    a = [mark("rc")] + near_click(UMALA, 111011, "the click on Sergeant Umala after the Restore opens her page", UMALA_AT) + [w(1)]
    a += lread("g6", "return trtgossip('g6')", "C8, C11: the page after the Restore: the progress text again (recorded)", wait=0.5) + close_dlg()
    chk = [E("we g6 ", "lua", after="g6", before="g6e", mn=1, quote="C8: the page after the Restore is read (recorded, the text and the quest lines are in the line)")]
    after = Step("After", "After: a click on Sergeant Umala after the Restore: her page (recorded)", a, chk, timeout=120)
    return [setup, herald, turnin, repeat, leather, restore, after]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# we-crystal

CRYSTAL = "Resonating Crystal"
CR_E = 15769
TWO_PICK = lua("TargetByName('Two', true) return 'two picked'", "FALLBACK: the bot selected for the GM line")
# the camp of the Silithus crystal 112008 (event 65): 15757, 15758 and 15759 (creature_template)
CAMP_NAMES = ("Supreme Silithid Flayer", "Supreme Anubisath Warbringer", "Qiraji Lieutenant General")
CAMP_NAME = {15757: "Qiraji Lieutenant General", 15758: "Supreme Anubisath Warbringer", 15759: "Supreme Silithid Flayer",
             15818: "Lieutenant General Nokhor"}
# Its spawn rows (sql/base tw_world_creature.sql, each one in game_event_creature of event 65), as (guid, entry): every one spawns on the
# crystal's own spot -7310.71 619.718 on map 1 and wanders from it (`wander_distance` 50 for 15759, 40 for 15758, 20 for 15757 and
# 15818); 112920 (pool 3110) and 112921 (pool 3111) are pool members, so a world may spawn either or neither. The respawn is 600 s
# (15759), 720 s (15758) and 900 s (15757, 15818), so a unit the Setup kills does not come back within the card. Its timer outlives
# the event's stop: a rerun on the same world within 15 min of the last run's kills spawns such a unit dead (unseen, nothing to kill)
# and it comes alive mid-card at its timer; the premise-forbids then mark the run not judged.
CAMP_ROWS = ((112920, 15818), (112921, 15757)) + tuple((g, 15759) for g in range(112922, 112934)) + ((112934, 15758), (112935, 15758))


def poll_until(code_when, secs, mk=None, c=None):
    """A hold that runs `code_when` (a Lua statement list) every 0.25 s until the client clock trtT0 is `secs` old."""
    return until("%s return trtT0 ~= nil and GetTime() - trtT0 >= %g" % (code_when, secs), every=0.25, mx=int(secs * 4 + 40), mk=mk, c=c)


def kill_each(live, n, names=(), what="a living enemy", tab_first=False):
    """Kills one unit at a time, never by an area hit: `n` rounds of a pick and a `.die`. The pick keeps the selection when it is already
    a unit `live` (a Lua condition on 'target') accepts, else tries the `names` by name, then the nearest enemy (a tab skips the dead and
    the friendly), at most three tabs a round (`tab_first`: the three tabs before the names); when nothing is live it sets trtKD and the
    later rounds pass at once. The `.die` is said by the `until` only while the selected unit is live, so no friendly or quest NPC is ever
    hit, and a round that finds nothing says nothing. A name picks the nearest unit of that name dead or alive (a corpse included)."""
    pk = ("if trtKD then return true end if %s then trtKC = nil return true end trtKC = (trtKC or 0) + 1 "
          "if trtKC > %d then trtKC = nil trtKD = true return true end " % (live, len(names) + 3))
    if tab_first:
        pk += "if trtKC <= 3 then TargetNearestEnemy() return false end "
        pk += "".join("if trtKC == %d then TargetByName(%s, true) return false end " % (i + 4, q(nm)) for i, nm in enumerate(names))
        pk += "return false"
    else:
        pk += "".join("if trtKC == %d then TargetByName(%s, true) return false end " % (i + 1, q(nm)) for i, nm in enumerate(names))
        pk += "TargetNearestEnemy() return false"
    a = [lua("trtKC = nil trtKD = nil return 'we kill loop armed'")]
    for _ in range(n):
        a += [until(pk, every=0.5, mx=12),
              until("return not (%s)" % live, every=1, mx=3, sayc=".die",
                    c="FALLBACK: the kill is a GM `.die`, said only while the selected unit is %s" % what),
              w(0.5)]
    return a


def crystal():
    park = FLOOR.go(1, -7180.8, 544.7, 5.308, "150 yd from the Resonating Crystal 112008 (outside its 55 yd), where the bot waits")
    stand = FLOOR.go(1, -7324.39, 657.31, 1.266, "40 yd from the Resonating Crystal 112008, inside its 55 yd")
    a = setup_core(park)
    a += [say(".god on", "FALLBACK, setup: god mode for the lead (the charm and the camp's Qiraji do him no harm)"), w(1)]
    a += [say(park, "FALLBACK, setup: the hop to the park spot, 150 yd from the crystal"), w(6),
          say(".bot summon Two", "FALLBACK, setup: Two is brought to the lead at the park spot"), w(5), TWO_PICK, w(1),
          say(".god on", "FALLBACK, setup: god mode for the bot (the charm's victim may be the bot)"), w(1),
          say(".bot strategy +stay Two", "FALLBACK, setup: Two stays where it stands (the Restore takes it off)"), w(2), SELF, w(0.5)]
    a += [mark("e65a"), say(".wareffort setstage 9", "FALLBACK, a GM act: G1, the stage BATTLE (event 65 starts: the crystals and their Qiraji)"), w(5)]
    a += ev_read("e65", 65)
    # The camp Qiraji wander 20-50 yd from the crystal, so the stand spot 40 yd from it is inside their pull (the lab run had one pull the lead
    # 10 s after GM off). The lead kills them one by one while still a GM (a hostile, living, non-player unit that is not the crystal; the crystal is
    # NOT_SELECTABLE and is never picked, and no friendly unit is hostile to the lead). The crystal itself is seen only by a GM (the client drops it at `.gm off`), so its
    # sight is read from the stage set on, and it has no `.npc aiinfo` read: the client's TargetByName refuses a NOT_SELECTABLE unit, so the
    # world proof of this card is the crystal's own pull and Whisperings (a rows world without its AI never casts); the `.npc aiinfo` after the
    # mark `ai` reads a camp unit, recorded only, for the `lab` precondition.
    a += [mark("arr"), say(stand, "FALLBACK, setup: the hop to the stand spot, 40 yd from the crystal (the bot stays 150 yd away)"), w(8),
          lua("TargetNearestEnemy() return 'we camp pick=' .. tostring(UnitName('target'))", "a camp unit is selected (the nearest enemy; the crystal is not selectable)"), w(0.5)]
    a += aiinfo_read("a camp unit of the crystal (recorded only: the `lab` precondition's read, the crystal itself has none)")
    camp_live = ("UnitExists('target') and not UnitIsDead('target') and not UnitIsPlayer('target') and UnitCanAttack('player', 'target') "
                 "and UnitName('target') ~= %s" % q(CRYSTAL))
    # The tab reaches 41 yd by default and the camp wanders 20-50 yd from the crystal, so a sweep from the stand spot left two Flayers alive
    # (i1-20261122-013826: 13 of 15 killed, the last two pulled the lead in the Pair step and held his combat through the Leave). The sweep
    # widens the tab to the client's 50 yd cap and tries the camp's names before the tab. A sweep from the stand spot, 40 yd off the crystal,
    # still left two 15759 that had wandered 44-46 yd out on the far side, 76-83 yd from the stand (i2-20261122-034423: 13 of 15 killed,
    # the last two pulled the lead from the Alone step on). A sweep from the crystal's own spot, twice and once more from the stand spot,
    # still left one 15759 (guid 112922) alive (i3-20261122-072141: 14 of 15 killed; it had wandered 43-46 yd out, walked back at the Pair
    # and hit the lead 1 s after the bot left). No sweep by name or tab can name every unit: TargetByName picks the nearest unit of the
    # name dead or alive, so after the first kill it returns that corpse; and the tab ranks on-screen units first, so the crystal at
    # the GM's feet (a valid tab target) and the corpses kept it from a living unit behind the camera. So the Setup kills the camp by its
    # spawn rows: `.go creature <guid>` puts the GM on the live unit (a dead or unspawned one: its spot, with nothing to kill), and two
    # rounds with the tab narrowed to 15 yd kill it and a neighbour (the tab first: the camera follows the unit of the latest `.go creature`,
    # so it is on-screen and nearest; then its name). A last sweep from the stand spot, the tab at 50 yd, takes a native hostile there.
    camp_what = "a living hostile unit of the camp (not a player, not the crystal)"
    a += [lua("SetCVar('targetNearestDistance', '15') return 'we tab ' .. tostring(GetCVar('targetNearestDistance'))",
              "the tab's reach narrowed to 15 yd for the kills by spawn row: the unit the GM stands on, not one across the camp"), w(0.5)]
    a += [mark("ck")]
    for guid, entry in CAMP_ROWS:
        a += [say(".go creature %d" % guid, "FALLBACK, setup: the hop onto the camp unit %d (%d, %s; a GM: it leaves him alone)" % (guid, entry, CAMP_NAME[entry])),
              w(2.5)] + kill_each(camp_live, 2, names=(CAMP_NAME[entry],), what=camp_what, tab_first=True)
    a += [lua("SetCVar('targetNearestDistance', '50') return 'we tab ' .. tostring(GetCVar('targetNearestDistance'))",
              "the tab's reach widened to the client's cap, 50 yd, for the last sweep"), w(0.5)]
    a += [say(stand, "FALLBACK, setup: back at the stand spot, 40 yd from the crystal"), w(6)] + kill_each(camp_live, 6, names=CAMP_NAMES, what=camp_what)
    a += [lua("SetCVar('targetNearestDistance', '41') return 'we tab ' .. tostring(GetCVar('targetNearestDistance'))", "the tab's reach back to its default"), w(0.5)]
    a += [w(3)] + GM_OFF + [
          until("return not UnitAffectingCombat('player')", every=0.5, mx=40, c="the lead's combat flag from the kills ends, up to 20 s"), w(2), mark("arre")]
    chk = setup_checks()
    chk += [ev_check("e65", 65, True, "G2: the game event 65 is active at stage 9 (the crystals exist)"),
            E("seen %d " % CR_E, "wire", after="e65a", before="arre", mn=1, premise=True,
              quote="K9: the crystal 15769 is on the wire once the stage is 9 (it is seen by a GM only: the client drops it at `.gm off`)"),
            F("attack start by 157", "wire", after="ck", before="arre", without=["attack start by 15769"], premise=True,
              quote="the premise: no camp Qiraji of the crystal pulled the lead after the camp was cleared (the camp wanders 20-50 yd; otherwise the run cannot be judged)"),
            F("attack start by 158", "wire", after="ck", before="arre", premise=True, quote="the premise: no camp unit of 158xx pulled the lead after the camp was cleared")]
    setup = Step("Setup", "Setup: god mode for the lead and the bot, the bot parked 150 yd away, the stage 9 (event 65), the hop to the stand spot 40 yd from the crystal, its camp killed one unit at a time by its spawn rows (`.go creature`, `.die`), GM off",
                 a, chk, control=True, timeout=420)

    # Alone
    a = [lua("trtT0 = GetTime() trtBad = nil return 'we alone armed'"), mark("al"), poll_until("if trtCmb then trtBad = 1 end", 6.5)]
    a += lread("alr", "return 'we al cmb=' .. (trtBad and 'yes' or 'no') .. ' end'", "K5: whether the lead was in combat at any 0.25 s poll in the 6.5 s", wait=0.5)
    chk = [F("attack start by %d" % CR_E, "wire", after="al", before="alre", quote="K5: the crystal does not attack a lone player within 55 yd (it needs two, the bot is 150 yd away)"),
           E("we al cmb=no end", "lua", after="alr", before="alre", mn=1, quote="K5: and no combat flag on the lead for 6.5 s (the pull of a camp Qiraji would show here)"),
           F("attack start by 157", "wire", after="al", before="alre", without=["attack start by 15769"], premise=True,
             quote="the premise: no camp Qiraji pulled the lead in these 6.5 s (the camp wanders; otherwise a combat flag is not the crystal's)"),
           F("attack start by 158", "wire", after="al", before="alre", premise=True, quote="the premise: no camp unit of 158xx pulled the lead in these 6.5 s")]
    alone = Step("Alone", "Alone: the lead alone at 40 yd for 6.5 s: the crystal does not pull him (K5)", a, chk, timeout=120)

    # Pair
    a = [lua("trtClk['pair'] = nil trtArmN = 'pair' trtTwo = nil trtT0 = GetTime() return 'we pair armed'", "the combat clock is armed first, then the stamp"), mark("pr"),
         say(".bot summon Two", "FALLBACK: Two is brought to the lead (the arrival), the bot's second seat of the party"),
         until("if CheckInteractDistance('party1', 4) then trtT0 = GetTime() return true end return false", every=0.25, mx=40, mk="pa",
               c="the bot's arrival: it is within 30 yd of the lead (the summon lands it about 3 s after the command); the clock starts here"),
         # The bot's combat is read off its party token, never off the lead's selection: the crystal charms one of the two at random
         # (SelectAttackingTarget RANDOM, we:576-578), and a charmed lead's client refuses every selection change (SetSelection's
         # charmed return), so a TargetByName poll never selects the bot while the lead is the one charmed (i1-20261122-090639: the
         # lead charmed 09:11:53.94 and hitting the bot from 09:11:54.01, the by-name pick found the bot every 0.25 s and the
         # selection never moved, b=99; the same on i3-20261122-085924 and i2-20261122-034423; every run that charmed the bot read it).
         poll_until("if not trtTwo and UnitName('party1') == 'Two' and UnitAffectingCombat('party1') then trtTwo = GetTime() end", 7.0,
                    c="the bot's combat is read off its party token every 0.25 s (the lead's own is the event's clock; a charmed lead cannot select)")]
    a += lread("prr", "local a = trtClk['pair'] and (trtClk['pair'] - trtT0) or 99 local b = trtTwo and (trtTwo - trtT0) or 99 "
                      "return 'we pr one=' .. ((a <= 4.4) and 'yes' or 'no') .. ' two=' .. ((b <= 4.4) and 'yes' or 'no') .. ' a=' .. string.format('%.2f', a) .. ' b=' .. string.format('%.2f', b) .. ' end'",
               "K4: both in combat within 4.4 s of the bot's arrival (2 s check, one rows tick of 1.35 s, 0.5 s)", wait=0.5) + [SELF, w(0.5)]
    a += [poll_until("", 47.5, mk="wh"), mark("pz")]
    # The crystal is not on a player's wire (GM-only sight), so its cast lines are not either: a cast is read by its aura landing on the lead
    # or the bot (`aura+ <unit> 26198 x1`), the lab run's first one 3.8 s after the bot's arrival.
    # The repeat: the module's timer is 20 s after a cast that returns CAST_OK (we:576-578), and 26198 is a charm (aura 6) of 30 s
    # (spell_template durationIndex 9, no aura interrupt flag). At first + 20 s the crystal still holds the first charm: the AI's pre-check
    # (CreatureAI::CanCastSpell) passes, CastSpell fails on ALREADY_HAVE_CHARM (Spell.cpp:6680), but DoCastSpellIfCan returns CAST_OK whatever
    # CastSpell gives (CreatureAI.cpp:168-169), so the timer is set to 20 s again and the second cast lands at first + 40 s, not at the charm's
    # end (i1-20261122-030005: the bot charmed 03:05:07.2-03:05:37.2, no second cast by 03:05:42, 39 s after the arrival).
    chk = [E("we pr one=yes ", "lua", after="prr", before="prre", mn=1, quote="K4: the lead is in combat within 4.4 s of the bot's arrival (the 2 s check, one rows tick and 0.5 s)"),
           E(" two=yes ", "lua", after="prr", before="prre", mn=1, quote="K4: the bot is in combat within 4.4 s of its arrival"),
           E(" 26198 x1", "wire", after="pa", within=6.2, mn=1, quote="K1, K6: Whisperings (26198) lands on one of the two within 6.2 s of the bot's arrival (the pull's 1 s timer plus 2 s check, one rows tick and 0.5 s)"),
           E(" 26198 x1", "wire", after="pa", within=40.0, mn=1, mx=1, quote="K6: and only one cast lands in the first 40 s (the 20 s timer's first run ends while the crystal holds its 30 s charm: that try fails and still restarts the timer)"),
           E(" 26198 x1", "wire", after="pa", within=46.7, mn=2, quote="K6: the second cast lands by 46.7 s (40 s after the first: two runs of the 20 s timer; the first's 6.2 s and 0.5 s)"),
           F("attack start by 157", "wire", after="pr", before="pz", any_=["melee by 157"], without=["attack start by 15769", "melee by 15769"], premise=True,
             quote="the premise: no camp Qiraji pulled or hit the lead or the bot in the pair (otherwise a combat flag is not the crystal's)"),
           F("attack start by 158", "wire", after="pr", before="pz", any_=["melee by 158"], premise=True, quote="the premise: no camp unit of 158xx pulled the lead or the bot in the pair")]
    pair = Step("Pair", "Pair: the bot brought to the lead: both in combat within 4.4 s (K4), Whisperings 26198 at the pull and 40 s later (two runs of its 20 s timer, K1, K6)", a, chk, timeout=200)

    # Leave: the bot leaves the crystal's 55 yd and the lead stays at 40 yd. A `.go` of the lead would end his combat by itself
    # (Player::TeleportTo calls CombatStop without TELE_TO_NOT_LEAVE_COMBAT), so the bot goes: `.bot remove` logs it out of the map.
    # `playerDetected` stays true (the last live player seen moving was inside 55 yd), so the next 2 s check finds one player and evades.
    # The charm comes off both first: a bot logged out while charmed leaves the crystal's charm pointing at a gone player (the lab run's
    # console error "Unit::GetCharm: Charmed Player ... not exist").
    a = [TWO_PICK, w(0.5), say(".unaura 26198", "FALLBACK, a GM act: Whisperings off the bot before it logs out"), w(1),
         SELF, w(0.5), say(".unaura 26198", "FALLBACK, a GM act: Whisperings off the lead"), w(1)]
    a += lread("lp", "return 'we lp cmb=' .. (trtCmb and 'yes' or 'no') .. ' end'", "K5: whether the lead is in combat right before the bot leaves", wait=0.5)
    a += [lua("trtOutT = nil trtT0 = GetTime() return 'we leave armed'"), mark("lv"),
          say(".bot remove Two", "FALLBACK: the second player leaves the crystal's 55 yd (the bot logs out; the lead stays where he stands, 40 yd from the crystal)"), poll_until("", 9.0)]
    a += lread("lvr", "local d = trtOutT and (trtOutT - trtT0) or 99 return 'we lv ok=' .. ((d <= 4.4) and 'yes' or 'no') .. ' dt=' .. string.format('%.2f', d) .. ' end'",
               "K5: the lead's combat ends within 4.4 s of the bot's leaving (the 2 s check, one rows tick of 1.35 s, 0.5 s and the logout)", wait=0.5) + [mark("lz")]
    chk = [E("we lp cmb=yes ", "lua", after="lp", before="lpe", mn=1, premise=True, quote="K5: the premise: the lead is in combat right before the bot leaves; otherwise the leave cannot be judged"),
           E("we lv ok=yes ", "lua", after="lvr", before="lvre", mn=1, quote="K5: with one player left within 55 yd the crystal evades: the lead is out of combat within 4.4 s of the bot's leaving"),
           F("attack start by 157", "wire", after="lv", before="lz", any_=["melee by 157"], without=["attack start by 15769", "melee by 15769"], premise=True,
             quote="the premise: no camp Qiraji attacks or hits the lead after the bot leaves (a camp fight holds his combat flag, which is then not the crystal's)"),
           F("attack start by 158", "wire", after="lv", before="lz", any_=["melee by 158"], premise=True, quote="the premise: no camp unit of 158xx attacks the lead after the bot leaves")]
    leave = Step("Leave", "Leave: the bot leaves (logs out), the lead stays at 40 yd: the crystal evades and his combat ends within 4.4 s (K5)", a, chk, timeout=120)

    # Restore
    # `.bot remove` logs the bot out and leaves its seat in the group (an offline member), so the bot logs in again as a member and
    # the invite is refused ("already in a group"). The invite goes only when the lead's party is empty: an invite to a bot whose seat
    # still stands adds the same character a second time when the world logs it in without its group (Group::_addMember checks no
    # membership; i1-20261122-090639: the invite "joined", GetNumPartyMembers 2, the end kicked Twok twice).
    a = [SELF, w(0.5)] + restore_stage()
    a += [say(".bot add Two", "FALLBACK, restore: the bot logs in again (it left in the Leave step; a bot added again has no god mode)"), w(6),
          lua("if GetNumPartyMembers() > 0 then return 'we two seat kept n=' .. GetNumPartyMembers() .. ' end' end "
              "SendChatMessage('.bot invite Two', 'SAY') return 'we two invited end'",
              "FALLBACK, restore: the group again, only when the bot's seat is gone (it is the lead's only party member)"), w(3),
          say(".bot strategy -stay Two", "FALLBACK, restore: Two follows again (`+stay` is saved with the bot)"), w(1),
          say(".bot summon Two", "FALLBACK, restore: Two stands beside the lead"), w(3), SELF, w(0.5)]
    a += [lua("trtWeS = nil return 'we back armed'"), mark("rb"), say(".wareffort info", "FALLBACK, a GM read: the stage after the Restore"), w(2)]
    a += [lua("return 'we rb back=' .. ((trtWeS == trtS0) and 'yes' or 'no') .. ' end'", "the stage against the one the Setup read"), w(1), mark("rbe")] + ev_read("e65b", 65)
    a += [lua("return 'we two party=' .. GetNumPartyMembers() .. ' end'", "the bot is in the lead's group again"), w(0.5), mark("tp"), w(0.5), mark("tpe")]
    chk = [E("we rb back=yes end", "lua", after="rb", before="rbe", mn=1, quote="G1: the stage is what the Setup read"),
           ev_check("e65b", 65, False, "G2: the game event 65 is not active after the Restore (the crystals and their camp leave)"),
           E("we two party=1 end", "lua", after="e65be", before="tpe", mn=1, quote="the bot is back in the lead's group (logged in, invited, following)")]
    restore = Step("Restore", "Restore: the stage back (event 65 stops), the bot back in the group with its stay taken off", a, chk, timeout=200)
    return [setup, alone, pair, leave, restore]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# we-ch-attack

SAUR = "High Overlord Saurfang"
IFN, ORN, RFN, PRN = "Ironforge Infantryman", "Orgrimmar Elite Infantryman", "Tauren Rifleman", "Priestess of the Moon"
SAUR_AT = (-6985.67, 956.06)
SAUR_E = 987000
CAW, IQD = "Colossal Anubisath Warbringer", "Imperial Qiraji Destroyer"  # the wave summons 15743, 15744

SPAWN_IF = [(-6946.48, 943.92), (-6949.25, 946.26), (-6951.97, 948.66), (-6954.7, 950.83), (-6957.73, 953.36), (-6960.45, 955.75), (-6963.51, 958.07), (-6966.2, 960.15), (-6969.21, 962.33),
            (-6945.29, 945.66), (-6947.92, 947.97), (-6950.39, 950.14), (-6953.43, 952.81), (-6956.43, 955.29), (-6959.03, 957.48), (-6962.12, 959.73), (-6964.81, 961.99), (-6968.07, 964.19)]
SPAWN_ORG = [(-6955.91, 929.12), (-6980.5, 945.67), (-6959.0, 931.25), (-6961.88, 933.41), (-6964.77, 935.57), (-6968.18, 937.38), (-6971.12, 939.48), (-6974.39, 941.5), (-6977.41, 943.47),
             (-6957.98, 926.25), (-6960.95, 928.51), (-6963.79, 930.59), (-6966.7, 932.53), (-6969.66, 934.4), (-6972.99, 936.51), (-6976.07, 938.79), (-6979.3, 940.84), (-6982.15, 942.87)]
SPAWN_RF = [(-6984.12, 939.39), (-6972.23, 931.34), (-6961.79, 924.11), (-6964.15, 926.26), (-6966.73, 927.94), (-6969.47, 929.56), (-6981.16, 937.34), (-6978.38, 935.58), (-6974.95, 933.25)]


def slots(spawns, origin, cw):
    """The home each spawn gets when event 59 starts: rotated 90 degrees about the origin (clockwise or counter-clockwise)."""
    ox, oy = origin
    out = []
    for (x, y) in spawns:
        rx, ry = x - ox, y - oy
        out.append((round(ox + (ry if cw else -ry), 2), round(oy + (-rx if cw else rx), 2)))
    return out


def lua_pts(pts):
    return "{ " + ", ".join("%g, %g" % p for p in pts) + " }"


SLOT_IF = slots(SPAWN_IF, (-6969.21, 962.33), True)
SLOT_ORG = slots(SPAWN_ORG, (-6975.30, 940.14), False)
SLOT_RF = slots(SPAWN_RF, (-6975.30, 940.14), False)

# The repeats counted stop at the casts due by 27 s of the fight: the timers run only while Saurfang has a victim (`we:1197`), and in the lab
# run his first fight broke off 31.6 s in (`target 987000 -> none`), the next one starting 12 s later with the timers reset.
SPELLS = [(26339, "Saurfang's Rage", 7.5, 9.85, 9.85, 2, "S14"), (15284, "Cleave", 8.5, 10.85, 8.85, 2, "S11"), (23931, "Thunderclap", 8.5, 10.85, 10.85, 2, "S13"),
          (12294, "Mortal Strike", 12.5, 14.85, 14.85, 1, "S10"), (26043, "Battle Shout", 29.5, 31.85, 31.85, 0, "S15")]
REC_SPELLS = [(22886, "Berserker Charge", 8.0, 8.0, 9.0, 0, "S12"), (7160, "Execute", 2.0, 2.0, 2.0, 0, "S9")]


def fight_checks(pm, rec_only=False):
    out = []
    anc = "attack start by %d" % SAUR_E
    for sp in SPELLS:
        out += spell_checks(sp[:6], anc, pm, SAUR_E, sp[6], record=rec_only)
    for sp in REC_SPELLS:
        out += spell_checks(sp[:6], anc, pm, SAUR_E, sp[6], record=True)
    if not rec_only:
        # the two the card cannot provoke still have a window where they must not come: Charge's timer is 8 s whatever the distance (the
        # fixed behaviour of module defect 1 and the C++ agree there), and Execute's 2 s check runs only while the victim is at 20 % or less
        out.append(F("spell 22886 by %d" % SAUR_E, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=7.4,
                     quote="S12: no Berserker Charge (22886) before 7.4 s from the first attack line (its timer is 8 s; module defect 1, the underflow, comes only after it)"))
        out.append(F("spell 7160 by %d" % SAUR_E, "wire", anchor=anc, anchor_log="wire", after=pm, plus=0, within=1.4,
                     quote="S9: no Execute (7160) before 1.4 s from the first attack line (the 2 s check counts only while the victim is at 20 % or less)"))
    return out


def ch_attack():
    spot = FLOOR.go(1, -6992.0, 950.0, 12.312, "12 yd from Saurfang's wave position and in sight of the troops' slots, Cenarion Hold")
    a = setup_core(spot)
    a += [say(".god on", "FALLBACK, setup: god mode for the lead (the wave and the troops' fight do him no harm)"), w(1),
          say(spot, "FALLBACK, setup: the hop to the spot, 12 yd from Saurfang's wave position"), w(8)] + GM_OFF
    setup = Step("Setup", "Setup: god mode, the stage read, the hop to the spot at Saurfang's wave position, GM off", a, setup_checks(), control=True, timeout=200)

    # Warn
    a = [lua("trtSay = {} trtT0 = GetTime() return 'we warn armed'", "the says of the run so far are cleared; the clock is stamped just before the stage change"), mark("st"),
         say(".wareffort setstage 10", "FALLBACK, a GM act: G1, the stage CH_ATTACK (event 59 starts, the warning, the line, the waves)"), w(5)]
    a += lread("wr", "return trtsaid('w300', 'INCOMING QIRAJI ARMY', 0, 3.5)", "S1: Saurfang's warning (the zone yell 300) by the client clock from the stage command", wait=0.5)
    a += ev_read("e59", 59)
    chk = [E("we w300 ok=yes ", "lua", after="wr", before="wre", mn=1, quote="S1: the warning -1780300 within 3 s of the stage mark (the stamp precedes the command by a frame: 3.5 s)"),
           ev_check("e59", 59, True, "G2: the game event 59 is active at stage 10")]
    warn = Step("Warn", "Warn: the stage to 10: Saurfang's warning within 3 s, event 59 active", a, chk, timeout=120)

    # Line
    a = [hold_since("trtT0", 45, mk="ln")]
    a += gps_pick(SAUR, "sf", "Saurfang") + lread("sfr", "return trtat('sf', %g, %g, 3)" % SAUR_AT, "S1: Saurfang within 3 yd of his wave position 45 s after the stage mark", wait=0.5)
    a += aiinfo_read("High Overlord Saurfang (987000)") + [SELF, w(0.3)]
    chk = [E("we sf ok=yes ", "lua", after="sfr", before="sfre", mn=1, quote="S1: Saurfang stands within 3 yd of -6985.67 956.06 45 s after the stage mark (the event's spawn of Saurfang stands about 245 yd from it and he reaches it in about 36 s (the lab runs: 38 yd short at 30 s))")]
    chk += aiinfo_checks("npc_aqwar_saurfangAI", "High Overlord Saurfang (987000)")
    for (nm, tg, sl, n) in [(IFN, "if", SLOT_IF, "Ironforge"), (ORN, "or", SLOT_ORG, "Orgrimmar"), (RFN, "rf", SLOT_RF, "rifleman")]:
        a += gps_pick(nm, tg, "an %s infantryman" % n) + lread(tg + "r", "return trtatany('%s', 2, %s)" % (tg, lua_pts(sl)),
                                                             "N2: the %s infantryman within 2 yd of one of the %d slots computed from the spawns (the rotation of we:704-773)" % (n, len(sl)), wait=0.5)
        chk.append(E("we %s ok=yes " % tg, "lua", after=tg + "r", before=tg + "re", mn=1,
                     quote="N2: the %s unit stands within 2 yd of a slot of its kind (rotated 90 degrees about %s)" % (n, "-6969.21 962.33 clockwise" if tg == "if" else "-6975.30 940.14 counter-clockwise")))
    a += [SELF, w(0.3)]
    line = Step("Line", "Line: Saurfang at his wave position, the troops at their rotated slots (one of each kind)", a, chk, timeout=240)

    # Wave: the wave and Saurfang's fight in one step. He attacks the first hostile he sees move in line of sight with no distance limit
    # (`we:1105-1115`), so his first attack line can come in the second the wave is made; the fight's anchor must lie inside the step its
    # windows start in.
    a = [lua("return 'we wave armed'"), mark("w0"), hold_since("trtT0", 57.5, mk="wv"), hold_since("trtT0", 62.5, mk="wve"), hold_since("trtT0", 150, mk="fe")]
    t3 = ["move %d %s to %s 940.4" % (e, m, x) for e in (15743, 15744) for m in ("run", "walk", "?run", "?walk") for x in ("-6959.4", "-6959.3")]
    chk = [F("seen 15743 ", "wire", after="w0", before="wv", any_=["seen 15744 "], quote="T1: no wave summon in sight from the start of this step (about 55 s) to 57.5 s after the stage mark (the first wave comes at 60 s)"),
           F("attack start by %d" % SAUR_E, "wire", after="w0", before="wv", premise=True,
             quote="the premise: Saurfang attacks nothing before the wave (his first attack line is the clock of the fight windows); otherwise the fight cannot be judged"),
           E("seen 15743 ", "wire", any_=["seen 15744 "], after="wv", before="wve", mn=8, per_unit=True,
             quote="T1: eight summons (15743 or 15744) are seen in the 5 s window of 57.5-62.5 s after the stage mark (the 60 s timer; the window holds the rows tick)"),
           E(" at -705", "wire", any_=[" at -706", " at -707", " at -708"], after="wv", before="wve", mn=8, per_unit=True,
             quote="T2: the eight are seen where they are made, x -7050 to -7089.9 (the trigger stands at x -7067.77, the summons at +-15 yd: the `seen` line holds the create block's place; no other unit stands there)"),
           E(t3[0], "wire", any_=t3[1:], after="wv", before="fe", mn=0, mx=99,
             quote="T3: a summon's move to its home -6959.35 940.41 (recorded: the first move rides in the create block, not in a move line, and the fight on arrival breaks the run)"),
           E("attack start by %d" % SAUR_E, "wire", after="wv", before="fe", mn=1, quote="S8: Saurfang attacks a hostile in sight (a wave summon): the clock of the fight windows"),
           E("attack start by 15861", "wire", after="wv", before="fe", any_=["attack start by 15853"], mn=1, quote="N1: an infantryman attacks a wave summon in sight")]
    chk += fight_checks("w0")
    wave = Step("Wave", "Wave: eight summons seen 58-62 s after the stage mark at the trigger (T1, T2), Saurfang's fight and his spells from his first attack line (S8-S15)", a, chk, timeout=400)

    # Priestess
    a = gps_pick(PRN, "pr1", "a Priestess of the Moon") + lread("prr", "return 'we pr1 recorded end'", "P1: the priestess's place is the `.gps` line before this mark (recorded: the slot index depends on the world's history)", wait=0.5) + [SELF, w(0.3)]
    chk = [E("Z: ", "chat", after="pr1", before="prre", mn=0, mx=99, quote="P1: the priestess's place is read by `.gps` (recorded: the slot she took depends on how many priestess AIs the world made)")]
    priest = Step("Priestess", "Priestess: the place of a Priestess of the Moon recorded (P1)", a, chk, timeout=100)

    # Kills: the stage back first (the trigger, Saurfang and the troops leave), then the summons that outlive them are killed and counted (T6).
    # Nothing here can stop the run; on a rows world without the rows the trigger makes no wave, so the count is the step's own (expect_fail).
    home = FLOOR.go(1, -6966.0, 944.0, 14.5, "7 yd from the summons' home -6959.35 940.41, Cenarion Hold")
    a = [SELF, w(0.5)] + restore_stage()
    a += [say(home, "FALLBACK, restore: the hop beside the summons' home, where the live ones stand once their foes are gone (within a tab's reach)"), w(4), mark("ks"),
          lua("return 'we kill armed'")]
    summon_live = "(UnitName('target') == %s or UnitName('target') == %s) and not UnitIsDead('target')" % (q(CAW), q(IQD))
    a += kill_each(summon_live, 14, names=(CAW, IQD), what="a living wave summon (Colossal Anubisath Warbringer or Imperial Qiraji Destroyer)")
    a += [SELF, w(1), mark("ke")]
    a += lread("kd", "local n = (trtDie[%s] or 0) + (trtDie[%s] or 0) return 'we kd ok=' .. ((n >= 8) and 'yes' or 'no') .. ' n=' .. n .. ' end'" % (q(CAW), q(IQD)),
               "T6: the dies-lines of the summons in the whole run (by the troops, Saurfang or the `.die` here): at least eight", wait=0.5)
    chk = [E("we kd ok=yes ", "lua", after="kd", before="kde", mn=1,
             quote="T6: at least eight dies-lines of wave summons (the summons outlive the trigger, which leaves with the stage; the live ones are killed one by one here)")]
    kills = Step("Kills", "Kills: the stage back (events 54-59 stop), the wave summons that outlive the trigger killed one by one and counted (T6)", a, chk, timeout=200)

    # Restore: the stage was put back by the Kills step; it is read here
    a = [SELF, w(0.5)] + restore_stage()
    a += [lua("trtWeS = nil return 'we back armed'"), mark("rb"), say(".wareffort info", "FALLBACK, a GM read: the stage after the Restore"), w(2)]
    a += [lua("return 'we rb back=' .. ((trtWeS == trtS0) and 'yes' or 'no') .. ' end'", "the stage against the one the Setup read"), w(1), mark("rbe")]
    a += ev_read("e59b", 59)
    chk = [E("we rb back=yes end", "lua", after="rb", before="rbe", mn=1, quote="G1: the stage is what the Setup read"),
           ev_check("e59b", 59, False, "G2: the game event 59 is not active after the Restore")]
    restore = Step("Restore", "Restore: the stage back (events 54-59 stop), read", a, chk, timeout=200)
    return [setup, warn, line, wave, priest, kills, restore]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# we-final-battle

END_PT = (-8079.99, 1523.19)
SPEECH = [(301, "Supreme Commander of the Might of Kalimdor"), (302, "To die in the glory of battle"), (303, "Some of you have not fought in battles"),
          (304, "these insects dwelled beneath us"), (305, "Waiting to crush the life from our little ones"), (306, "And for our gods?"),
          (307, "Their god will fall"), (308, "is to die an orcish death"), (309, "Would any of you deny yourselves such a death"), (310, "ONWARD! TO AHN")]


def final_battle():
    spot = FLOOR.go(1, -6996.0, 956.0, 14.5, "10 yd from Saurfang's wave position (the says reach 25 yd), Cenarion Hold")
    gate = FLOOR.go(1, -8062.0, 1518.0, 2.608, "17 yd from the end of the march, near the gate Qiraji")
    a = setup_core(spot)
    a += [say(".god on", "FALLBACK, setup: god mode for the lead"), w(1),
          lua("trtNow = time() SendChatMessage('.wareffort setgongtime ' .. trtNow, 'SAY') return 'we gong set'",
              "FALLBACK, a GM act: G8, the gong time is now (with an old one stage 11 turns COMPLETE on its first update)"), w(2)]
    a += stage_read("v1") + [lua("return 'we gt ok=' .. ((trtWeG and trtNow and math.abs(trtWeG - trtNow) <= 5) and 'yes' or 'no') .. ' end'", "the gong time read back against the one set"), w(1), mark("v1x")]
    a += [say(spot, "FALLBACK, setup: the hop to the spot, 10 yd from Saurfang's wave position"), w(8)] + GM_OFF
    chk = setup_checks() + [E("we gt ok=yes end", "lua", after="v1", before="v1x", mn=1, premise=True,
                              quote="G8: the gong time reads as set; otherwise stage 11 completes at once and the card cannot be judged")]
    setup = Step("Setup", "Setup: god mode, the stage and gong time read, the gong time set to now, the hop to the spot", a, chk, control=True, timeout=200)

    # Mount
    a = [lua("trtSay = {} trtT0 = GetTime() return 'we mount armed'"), mark("st"), say(".wareffort setstage 11", "FALLBACK, a GM act: G1, the stage FINALBATTLE (event 61 starts instead of 59)"), w(5)]
    a += ev_read("e61", 61) + ev_read("e59", 59) + [hold_since("trtT0", 45, mk="m30")]
    a += lread("m3", "return trtnsay('w300', 'INCOMING QIRAJI ARMY')", "S18: the warning lines heard since the stage mark", wait=0.5)
    a += gps_pick(SAUR, "sf", "Saurfang") + lread("sfr", "return trtat('sf', %g, %g, 3)" % SAUR_AT, "S2: Saurfang within 3 yd of his wave position 45 s after the stage mark", wait=0.5)
    a += aiinfo_read("High Overlord Saurfang (987000)") + [mark("ni"), say(".npc info", "FALLBACK, a GM read: Saurfang's flags and mount as the server holds them (recorded)"), w(2), mark("nie"), SELF, w(0.3)]
    chk = [ev_check("e61", 61, True, "G2: the game event 61 is active at stage 11"), ev_check("e59", 59, False, "G2: and the game event 59 is not"),
           E("we w300 n=0 end", "lua", after="m3", before="m3e", mn=1, quote="S18: straight into stage 11 Saurfang does not give the warning -1780300"),
           E("we sf ok=yes ", "lua", after="sfr", before="sfre", mn=1, quote="S2: Saurfang stands within 3 yd of his wave position at 45 s (the event's spawn stands about 245 yd from it; mounted he reaches it in about 37 s, the lab runs: 31 yd short at 30 s)"),
           E("Entry: ", "chat", after="ni", before="nie", mn=0, mx=99, quote="S2: Saurfang's `.npc info` (flags, mount) is read (recorded: the text is not verified)")]
    chk += aiinfo_checks("npc_aqwar_saurfangAI", "High Overlord Saurfang (987000)")
    mount = Step("Mount", "Mount: the stage to 11: event 61 active, 59 not, no warning, Saurfang at his wave position", a, chk, timeout=240)

    # Speech
    a = [hold_since("trtT0", 216, mk="sp")]
    chk = []
    for k, (tid, sub) in enumerate(SPEECH):
        lo, hi = 119.5 + 10 * k, 121.85 + 10 * k
        tag = "sp%d" % tid
        a += lread(tag, "return trtsaid('%s', %s, %g, %g)" % (tag, q(sub), lo, hi), "S2: line %d by the client clock from the stage mark" % tid, wait=0.4)
        chk.append(E("we %s ok=yes " % tag, "lua", after=tag, before=tag + "e", mn=1,
                     quote="S2: the line -17803%02d \"%s\" is said %g-%g s after the stage mark (the 120 s timer then every 10 s, one rows tick and 0.5 s)" % (tid - 300, sub, lo, hi)))
    a += lread("wt", "return trtsaid('wt', 'The final battle for Kalimdor is upon us', 209.5, 213.35)", "S3: the world text -1780311 by the client clock", wait=0.4)
    chk.append(E("we wt ok=yes ", "lua", after="wt", before="wte", mn=1, quote="S3: the world text -1780311 comes 209.5-213.35 s after the stage mark (rows 213.4 s)"))
    speech = Step("Speech", "Speech: the ten lines from 120 s every 10 s, the world text at 210 s (S2, S3)", a, chk, timeout=420)

    # March
    # The hops come every 20 s: mounted, Saurfang runs about 8 yd/s, and a hop every 45 s let him get 350 yd ahead; the client dropped him
    # at about 240 yd (i2-20261122-041411: `gone 987000` 32 s after hop 1, hops 2-4 found no Saurfang). At 20 s he is at most 160 yd ahead.
    # The premise of a landed hop guards only the hops an infantryman read follows (the read measures from the hop's place).
    # The follow reads are hops 1, 3 and 5 (st + 235, 275, 315 s): all before the end of his first fight on the march (by point 6, from
    # about 65 s to 135 s after hop 1). When that fight ends he marches on alone: the troops stay in their own fight with a third road
    # Anubisath of about 350000 hp, on both worlds (C++ i1-20261122-033015 03:38:37, rows i3-20261122-055128 05:59:51), so a read at
    # hop 9 (160 s) found the nearest infantryman 146 yd behind him.
    a = []
    chk = []
    n_read = 0
    for k in range(13):
        tg = "mh%d" % (k + 1)
        follow = k in (0, 2, 4)
        # `hop_to` reads the selection's place: Saurfang is picked first (the selection before is the lead or the last infantryman read)
        a += [hold_since("trtT0", 235 + 20 * k, mk=tg + "t")] + pickl(SAUR, every=0.5, mx=16) + [w(0.5)] + hop_to(SAUR, tg, "Saurfang on his march")
        a += [lua("trtSx = trtGX trtSy = trtGY return 'we sx ' .. tostring(trtSx)")]
        if follow:
            chk.append(E("we %s hop=sent" % tg, "lua", after=tg, before=tg + "e", mn=1, premise=True,
                         quote="the premise: the hop %d of the march landed on Saurfang (his place was read with him the selection); otherwise the follow read after it cannot be judged" % (k + 1)))
            a += gps_pick(IFN, "n%d" % n_read, "an Ironforge infantryman") + lread("n%dr" % n_read, "return trtat('n%d', trtSx or 0, trtSy or 0, 15)" % n_read, "N3: the infantryman within 15 yd of Saurfang", wait=0.5)
            chk.append(E("we n%d ok=yes " % n_read, "lua", after="n%dr" % n_read, before="n%dre" % n_read, mn=1,
                         quote="N3: an infantryman follows Saurfang: within 15 yd of him at read %d of the march" % (n_read + 1)))
            n_read += 1
        else:
            chk.append(E("we %s hop=" % tg, "lua", after=tg, before=tg + "e", mn=0, mx=99,
                         quote="the hop %d of the march (recorded: it keeps Saurfang in the client's sight)" % (k + 1)))
    a += gps_pick(PRN, "pm", "a Priestess of the Moon") + [mark("pmn"), say(".npc info", "FALLBACK, a GM read: the priestess's flags (recorded; `.npc info` prints no mount display)"), w(2), mark("pmne"), SELF, w(0.3)]
    chk.append(E("Z: ", "chat", after="pm", before="pmne", mn=0, mx=99, quote="P4: a priestess is read during the march (recorded: `.npc info` has no mount line, LANG_NPCINFO_CHAR prints the native display only)"))
    # the gate, in the same step: Saurfang may meet the gate Qiraji while the lead still follows him, so the fight's first attack line and
    # its recorded windows stay in the step the march started in. The end read waits for him there (a `.gps` every 3 s) until st + 640 s.
    a += [say(gate, "FALLBACK: the hop to the end of the march, 17 yd from it"), w(6), mark("gt")] + pickl(SAUR, every=0.5, mx=16) + [w(0.5),
          lua("trtGX = nil return 'we end armed'"),
          until("if UnitName('target') ~= %s then TargetByName(%s, true) return false end if trtGX and math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) <= 5 then return true end "
                "if GetTime() - trtT0 >= 640 then return true end trtGX = nil SendChatMessage('.gps', 'SAY') return false" % (q(SAUR), q(SAUR), END_PT[0], END_PT[1]),
                every=3, mx=150, mk="gt1", c="FALLBACK, a GM read: Saurfang's place every 3 s (the selection) until he is within 5 yd of the end of the march, at most st + 640 s"), mark("gte")]
    a += gps_pick(SAUR, "e1", "Saurfang at the end of the march") + lread("e1r", "return trtat('e1', %g, %g, 5)" % END_PT, "S5: Saurfang within 5 yd of the end of the march", wait=0.5)
    a += [lua("trtT1 = GetTime() return 'we e2 armed'"), until("return GetTime() - trtT1 >= 30", every=1, mx=60)]
    a += gps_pick(SAUR, "e2", "Saurfang 30 s later") + lread("e2r", "return trtat('e2', %g, %g, 5)" % END_PT, "S5: and still within 5 yd 30 s later", wait=0.5) + [SELF, w(0.3)]
    # S6 is judged on the march's own points: after his first fight (the road Qiraji by point 6, i1-20261122-033015 03:37:26-03:38:37) he goes
    # home to the point he was running to and, with module defect 7 fixed (JustReachedHome sets m_movePointReached, we:1293-1307), runs on:
    # his MovePoint to point 7 (-7810.24, 1275.49, we:1041) is on the wire. Before the fix he stood on that home for good. Point 10 is only
    # recorded: the fights on the road by points 6 and 7 last 1-6 min on both worlds, and the end read stops at st + 640 s (rows
    # i3-20261122-105735: the move to point 10 came 348 s after the first attack, 5 s after the end read; C++ i1-20261122-083801: 206 s).
    # S6h judges the walk home itself: the fight broke the leg to point 6 (-7759.05, 1164.64, we:1040), so after it his first leg is
    # to point 6 (the home the leg set, we:1193) and only from there the leg to point 7 (-7810.24, 1275.49). Rows without that home
    # skipped the point: C++ i1-20261122-033015 03:38:37.196 `move 987000 run to -7759.1 1164.6 0.9 6 pts`, then gone at 03:38:41;
    # old rows i3-20261122-055128 05:59:51.468 the fight's end goes straight to point 7 and never to point 6 again. The leg to point 6
    # itself started before the fight (03:37:18, 05:58:34), so a point-6 move after the first attack start is the walk home.
    # S5 is recorded: the event-61 army stands around points 11-12 (sixteen 15743 of 345840-356070 hp and nine 15744 of 194250-199875 hp
    # seen from the gate, i1-20261122-033015 03:38:39), and the first of them, by point 10, held him 165 yd short of the end from st + 507 s
    # to the stage's end (both runs: about 157000 damage in 165 s), so he does not reach the end within a run.
    chk += [E("attack start by %d" % SAUR_E, "wire", after="mh1t", before="gte", mn=1, quote="S8, S6: Saurfang attacks a hostile on the march or the Qiraji at the gate (the clock of the recorded windows)"),
            E("move %d run to -7810.2 1275.5 " % SAUR_E, "wire", anchor="attack start by %d" % SAUR_E, anchor_log="wire", after="mh1t", plus=0, within=400, before="gte", mn=1,
              quote="S6 (the FIXED behaviour of module defect 7: the march resumes after a fight): after his first fight on the march, home on point 6, Saurfang runs on to point 7 (-7810.24, 1275.49, we:1192); red on a world without the fix, where he stands on point 6"),
            E("move %d run to -7933.1 1490.7 " % SAUR_E, "wire", anchor="attack start by %d" % SAUR_E, anchor_log="wire", after="mh1t", plus=0, within=400, before="gte", mn=0, mx=99,
              quote="S6 (recorded): whether Saurfang runs on to point 10 (-7933.09, 1490.65) before the end read; the road fights by points 6 and 7 hold him 1-6 min, so he may not reach point 9 by st + 640 s"),
            E("move %d run to -7759.1 1164.6 " % SAUR_E, "wire", anchor="attack start by %d" % SAUR_E, anchor_log="wire", after="mh1t", plus=0, within=400, before="gte", mn=1,
              quote="S6h (the walk home of a broken leg, we:1190-1193, we:1293-1307): his first fight on the march breaks the leg to point 6; when it ends he first runs home to point 6 (-7759.05, 1164.64), the point that leg was going to, and only then takes the leg to point 7 (-7810.24, 1275.49); red on rows without the update 20261119030000, which run on to point 7 at once"),
            E("we e1 ok=", "lua", after="e1r", before="e1re", mn=0, mx=99,
              quote="S5 (recorded): whether Saurfang is within 5 yd of the end of the march by st + 640 s (the event-61 army around the last two points holds him in a fight)"),
            E("we e2 ok=", "lua", after="e2r", before="e2re", mn=0, mx=99, quote="S5 (recorded): and whether he is still there 30 s later")]
    chk += fight_checks("mh1t", rec_only=True)
    march = Step("March", "March and gate: the lead follows Saurfang by hops every 20 s (N3, P4), then waits at the end of the march: the gate fight recorded, the end reached and held 30 s (S5, S6, S8)",
                 a, chk, timeout=1000)

    # Restore
    a = [SELF, w(0.5)] + restore_stage()
    a += [lua("if trtG0 then SendChatMessage('.wareffort setgongtime ' .. trtG0, 'SAY') return 'we r gong=' .. trtG0 end return 'we r gong=none'",
              "FALLBACK, restore: the gong time back to the one the Setup read"), w(2)]
    a += [lua("trtWeS = nil trtWeG = nil return 'we back armed'"), mark("rb"), say(".wareffort info", "FALLBACK, a GM read: the stage and the gong time after the Restore"), w(3)]
    a += [lua("return 'we rb back=' .. ((trtWeS == trtS0 and trtWeG == trtG0) and 'yes' or 'no') .. ' end'", "the stage and the gong time against the values the Setup read"), w(1), mark("rbe")]
    a += ev_read("e61b", 61)
    chk = [E("we rb back=yes end", "lua", after="rb", before="rbe", mn=1, quote="G1: the stage and the gong time are what the Setup read"),
           ev_check("e61b", 61, False, "G2: the game event 61 is not active after the Restore (Saurfang and the gate Qiraji leave)")]
    restore = Step("Restore", "Restore: the stage and the gong time back (event 61 stops)", a, chk, timeout=200)
    return [setup, mount, speech, march, restore]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# the cards

HEADER_WORLD = ("WORLD AND STATE: the C++ run is i1 (mod-event-war-effort loaded), the rows run is i3 (the module not loaded; the rows are the package we-rows, a dated update of "
                "sql/d6/war_effort_as_rows.sql with the ids 5503101-5503199, update 20261118910000). i1 and i3 are defaults: any C++ / rows lab world, Linux or Windows (w2 / w1 included), each run alone on its world (--trt-owns-world): the cards write state "
                "that every player shares. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors that redden the console clauses. "
                "NOT WITH: every other we- card, si-colossus, si-gong, si-tear and b298w (they all move the War Effort stage 30050). "
                "Every Setup says `.gm visible on` once.")

NOT_WITH = "NOT WITH: every other we- card, si-colossus, si-gong, si-tear and b298w."

COMMON_KNOWN = ("KNOWN FAILS: none: the rows package we-rows (update 20261118910000) is applied on i3, so every clause is judged on both worlds and no card carries an `expect_fail`. "
                "On i1 a clause that judges a fixed defect (module defects 1, 2, 3, 7, 8, 13, SHEET 8.2) is red until the fix is built; it carries no expect_fail.")

CARDS = []

NOTFOLLOWED_IF = ("SHEET POINTS NOT FOLLOWED: `.gobject near` lists unspawned database spawns, so the piles are read by the wire's `go+` lines (a pile spawned in sight) and, for the day-5 read, "
                  "by a hop out of sight and back (a pile that is out of tier is not sent again); the herald quest is turned in by a click on the herald, the lead hopping beside him when he stands at a waypoint (a player's FollowUnit is refused on a creature and the click never walks), the quest "
                  "added and completed by GM lines; the texts 7824 and 7823 are the verified texts of b298w; a Day 5 step is added to the SHEET's Day step (the stage 6 read is its own window).")
NOTFOLLOWED_ORG = ("SHEET POINTS NOT FOLLOWED: the rewards of the Horde quests follow the world rows (8542 gives 10 x 21438 and 1 x 21510, 8543 gives 3 x 21438 and 1 x 21510), not the SHEET's "
                   "21509 and 1 + 1; the team of `.wareffortget` / `.wareffortset` is the number 1 (a word reads as 0, the Alliance counter); the texts 7870, 7846 and 7912 are recorded in the page's line, not judged (they are unverified; C11 is a module defect read as the C++ shows it).")


def make_all():
    CARDS.append(Card("we-collector-if", "Ironforge", "War Effort: the Ironforge collector Sergeant Stonebrow: herald, quests 8492 and 8493, the counter, the goal, the piles by tier and by day",
                      collector_if(), 540,
                      "the fixed cost of the run: a GM for the hop and the setting of the stock counters (2840 set to 100, the quests removed, sixty bars added), the stage read, the hop to Sergeant Stonebrow and a 65 s hold so the piles of the start are down",
                      ["Lead faction: One (Alliance content: Ironforge's collector Sergeant Stonebrow 15383, the herald Field Marshal Snowfall 15701, quests 8795 / 8492 / 8493).",
                       "ALONE ON ITS WORLD (--trt-owns-world, i1 and i3): the War Effort stage 30050, the stock counters 2840 / 3575 / 12359 and the gong time are world-wide; the Setup reads them and the Restore puts them back to the read values. " + NOT_WITH,
                       "WHAT THE CARD LEAVES: the lead at Stonebrow with GM off; the stage, the counters and the quests back as read, the bags without the bars and rewards, Stonebrow killed and respawned (his quest-giver flag back); the piles follow the stock after one 60 s tick (the Restore reads them).",
                       COMMON_KNOWN, NOTFOLLOWED_IF],
                      {},
                      ("n/a", "the collectors stand in a city with no hostile spawn; no fight happens and nothing is cleared"),
                      "One",
                      ["modules/mod-event-war-effort/", "sql:world.game_event:22,52-65,83-86", "sql:world.creature_template:15383,15701", "sql:world.quest_template:8795,8492,8493"],
                      absent=[8795, 8492, 8493]))
    CARDS.append(Card("we-collector-org", "Orgrimmar", "War Effort: the Orgrimmar collectors Grunt Maug and Sergeant Umala: herald, quests 8542 and 8543, the Horde counter, the thick-leather goal",
                      collector_org(), 400,
                      "the fixed cost of the run: a GM for the hop and the setting of the Horde stock counter (3576 set to 100, the quests removed, forty bars added), the stage read, the hop to Grunt Maug",
                      ["Lead faction: Orko (Horde content: Orgrimmar's collectors Grunt Maug 15460 and Sergeant Umala 15522, the herald Warlord Gorchuk 15700, quests 8792 / 8542 / 8543).",
                       "ALONE ON ITS WORLD (--trt-owns-world, i1 and i3): the War Effort stage 30050 and the Horde stock counters 3576 and 4304 are world-wide; the Setup reads them and the Restore puts them back. " + NOT_WITH,
                       "WHAT THE CARD LEAVES: the lead at Sergeant Umala with GM off; the stage, the counters and the quests back as read, the bags without the bars and rewards, Sergeant Umala killed and respawned (her quest-giver flag back); the After step, past the Restore, clicks Grunt Maug once more and records his page (a click that stops the run there skips nothing).",
                       COMMON_KNOWN, NOTFOLLOWED_ORG],
                      {},
                      ("n/a", "the collectors stand in a city with no hostile spawn; no fight happens and nothing is cleared"),
                      "Orko",
                      ["modules/mod-event-war-effort/", "sql:world.game_event:22,52-65,83-86", "sql:world.creature_template:15460,15522,15700", "sql:world.quest_template:8792,8542,8543"],
                      absent=[8792, 8542, 8543]))
    CARDS.append(Card("we-crystal", "Crystals", "War Effort: the Resonating Crystal in Silithus: nothing for a lone player, combat for two, Whisperings 20 s apart, evade after leaving",
                      crystal(), 470,
                      "the fixed cost of the run: god mode for the lead and the bot, the bot parked 150 yd from the crystal, the stage 9 (event 65), the hop to the stand spot 40 yd from the crystal, its camp killed one unit at a time by `.die`",
                      ["Lead faction: One (neutral content: the Resonating Crystal 15769 attacks any player); the second seat is the bot Two (the SHEET names Pali; trt has one human client, so the seat is a bot grouped with One).",
                       "ALONE ON ITS WORLD (--trt-owns-world, i1 and i3): the War Effort stage 30050 (set to 9: event 65, the crystals and their Qiraji camps on the whole map). " + NOT_WITH,
                       "THE SECOND SEAT: `.bot summon Two` brings the bot to the lead; `+stay` keeps it where it stands. In the Leave step `.bot remove Two` logs the bot out (a `.go` of the lead would end his combat by itself); the Restore adds it again, invites it and takes the stay off.",
                       "WHAT THE CARD LEAVES: the lead at the park spot, 150 yd from the crystal, with GM off (god mode stays on, as on every card); the stage back as read; the bot logged in again, in the group, beside him and following, without god mode (a bot added again has none; the next Setup gives it again).",
                       COMMON_KNOWN,
                       "SHEET POINTS NOT FOLLOWED: the camp Qiraji of the crystal wander 20-50 yd, so no spot is pull-free: the Setup kills the camp one unit at a time by `.die` while the lead is a GM, one spawn row at a time (`.go creature <guid>` onto the live unit, guids 112920-112935, then a pick within 15 yd) and again from the stand spot (only a living hostile non-player unit that is not the crystal is picked), and a premise-forbid on the camp's `attack start` lines marks a run where a camp unit still pulled the lead as not judged; no W2 `.npc aiinfo` on the crystal (TargetByName refuses a NOT_SELECTABLE unit): its pull and Whisperings are the world proof; the bot is Two (the SHEET's Pali); the window is 4.4 s (2 s check, one rows tick and 0.5 s), not 2.5 s; the second Whisperings is judged 40 s after the first, not 20 s (the timer's first run ends inside the first 30 s charm, and that failed try restarts it); the bot's combat is a poll of its selection, not `.pinfo`; the Leave is the bot's logout, not a walk 80 yd away (a walk-out never evades: K3, module defect 11; the lead's own `.go` ends his combat by itself)."],
                      {},
                      ("clear", "the crystal's own camp wanders around the stand spot (20-50 yd): single-target `.die` kills clear it while the lead is a GM, one spawn row at a time (`.go creature` onto each of the camp's 16 guids; a sweep by name or tab missed a unit that wandered off); the premise-forbids make a camp unit that still pulls not judged"),
                      "One",
                      ["modules/mod-event-war-effort/", "sql:world.game_event:65", "sql:world.creature_template:15769"],
                      companion=True))
    CARDS.append(Card("we-ch-attack", "Cenarion-Hold", "War Effort: Cenarion Hold at stage 10: the warning, the troops' rotated slots, the first wave of eight, Saurfang's fight",
                      ch_attack(), 450,
                      "the fixed cost of the run: god mode for the lead and the hop to the spot 12 yd from Saurfang's wave position",
                      ["Lead faction: One (Alliance lead at an event both factions share: Saurfang's faction 777 and the Horde and Alliance troops of Cenarion Hold; the card is a watch, the lead takes no side).",
                       "ALONE ON ITS WORLD (--trt-owns-world, i1 and i3): the War Effort stage 30050 (set to 10: events 54-59). The first wave of the trigger comes 60 s after the stage change and every 15 min after; the card ends before the second. " + NOT_WITH,
                       "WHAT THE CARD LEAVES: the lead at the spot with GM off (god mode stays on, as on every card); the stage back as read (events 54-59 stop: the trigger, Saurfang and the troops leave); every wave summon killed by `.die` and counted by `dies` lines; corpses leave in 4 min.",
                       COMMON_KNOWN,
                       "SHEET POINTS NOT FOLLOWED: the spot is the home end (12 yd from Saurfang's position), not 25 yd east of the wave point, so the lead sees the troops' slots, Saurfang and the wave's creation at once; one troop of each kind is read (not two); Saurfang is read at 30 s (S1) as in the SHEET; the summons' creation places (T2) are judged by the x band of their `seen` lines (the trigger at -7067.8, irand 15); the walk home (T3) is recorded only (the first move rides in the create block, not a `move` line); the Warn, Line, Wave and the fight share one step, so Saurfang's first attack (as early as 60 s) is never lost at a step end; the priestess's slot is read in a step of its own after the fight (she walks 150 yd); Charge (the FIXED behaviour of module defect 1: none under 8 yd, red on i1 until the fix is built) and Execute (only under 20 %) are judged as forbids from the fight's first attack; the wave summons are killed in a Kills step of their own (T6), not in the Restore."],
                      {},
                      ("n/a", "Cenarion Hold stands with no hostile spawn; the wave summons are the card's own and counted"),
                      "One",
                      ["modules/mod-event-war-effort/", "sql:world.game_event:22,52-65,83-86", "sql:world.creature_template:987000,15861,15853,15855,15634,21010,15743,15744"]))
    CARDS.append(Card("we-final-battle", "Cenarion-Hold", "War Effort: Cenarion Hold at stage 11: Saurfang's speech, the march to the gate, the gate fight",
                      final_battle(), 900,
                      "the fixed cost of the run: god mode for the lead, the gong time set to now, the hop to the spot 10 yd from Saurfang's wave position",
                      ["Lead faction: One (Alliance lead at an event both factions share; the card is a watch, the lead takes no side).",
                       "ALONE ON ITS WORLD (--trt-owns-world, i1 and i3): the War Effort stage 30050 (set to 11: events 54-58 and 61) and the gong time (set to now, so the stage does not complete at once). " + NOT_WITH,
                       "WHAT THE CARD LEAVES: the lead at the end of the march with GM off (god mode stays on, as on every card); the stage and the gong time back as read (event 61 stops: Saurfang and the gate Qiraji leave).",
                       COMMON_KNOWN + " On a rows world without the update 20261119030000 (the walk home of a broken march leg) the clause S6h is red: those rows run on to point 7 after his first fight and never back to point 6; that red is correct, no expect_fail.",
                       "SHEET POINTS NOT FOLLOWED: the spot is 10 yd from Saurfang (the says reach 25 yd; at 30 yd the lead would not hear them); the speech lines are read by the client clock from the stage command (the chat log may not hold monster says); the world text is judged by its verified time only (its wording is not); the march and the gate are one step (the gate fight may start while the lead still follows him), whose end read judges the FIXED behaviour of module defect 7 (Saurfang reaches the last point within 5 yd by st + 640 s and stays 30 s after the gate fight), red on i1 until the fix is built; Charge (defect 1) is recorded, not judged; the spell windows of the gate fight are recorded, not judged; the march is read every 45 s by hops (four), the infantryman within 15 yd at three of them."],
                      {},
                      ("n/a", "Cenarion Hold stands with no hostile spawn; the eight gate Qiraji of event 61 are the card's own and left by the Restore"),
                      "One",
                      ["modules/mod-event-war-effort/", "sql:world.game_event:22,52-65,83-86", "sql:world.creature_template:987000,15861,15853,15855,15634,15743,15744"]))


def render(c):
    text = render_one(c)
    if c.party != "One":
        text = re.sub(r"\bOne\b", c.party, text)
    return text


def render_one(c):
    two = bool(c.companion)
    L = []
    L.append("# GENERATED by test-cases/War-Effort/we_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/War-Effort/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# Plays like a player: the walk, the follow, the clicks, the accepts and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the spot, the stage, the stock counters), the kills and the Restore, and the reads")
    L.append("# (`.npc aiinfo`, `.npc info`, `.gps`, `.event <id>`, `.quest status`, `.wareffort info`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if two:
        L.append('companion = [{ name = "Two", role = "dps" }]   # the bot of the party')
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-event-war-effort"')
    L.append("exclusive_world = true")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "we-crystal" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "we"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["War-Effort"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "War-Effort"')
    L.append("# `depends` holds the module, the rows update of the package we-rows (20261118910000) and the harness crate")
    L.append("depends = [")
    for d in ["core:modules/mod-event-war-effort/", "core:sql/database_updates/world/20261118910000_world.sql", "trt:crates/trt/"]:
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
