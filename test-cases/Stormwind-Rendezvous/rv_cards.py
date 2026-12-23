import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Stormwind-Rendezvous/rv_cards.py"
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
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "max_per_unit", "when", "when_log", "latest", "quote"]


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


def until(code, every=1, mx=10, mk=None, c=None):
    d = {"until": code, "every": every, "max": mx}
    if mk:
        d["mark"] = mk
    return A(d, c)


def esc(name):
    """A unit name inside a Lua '...' literal (the slot renamer turns whole-word One / Two / Three into the slot's name)."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False, max_per_unit=None, latest=None):
    d = {"expect": text}
    if any_:
        d["any"] = any_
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
    if per_unit:
        d["per_unit"] = True
    if max_per_unit is not None:
        d["max_per_unit"] = max_per_unit
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    if latest:
        d["latest"] = latest
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", before=None, any_=None, latest=None):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
    d["log"] = log
    if after:
        d["after"] = after
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if latest:
        d["latest"] = latest
    d["quote"] = qt("F", quote)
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
        st.checks = list(st.checks) + ([FERR(mk)] if st.ferr else [])
        out.append(st)
    return out


def put(path, text):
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control, self.timeout, self.ferr = control, timeout, ferr


# ==== the floor under the literal teleport points
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402


FLOOR = FL.Floors(os.path.join(HERE, "rv_floor.tsv"), "test-cases/Stormwind-Rendezvous/rv_cards.py", check=CHECK_ONLY)

# ==== Stormwind Rendezvous: places, names, quests (SHEET sections 1 and 5)
ROWE, ROWE_GUID = "Squire Rowe", 1184053
WIND, MARCUS, BOLVAR = "Reginald Windsor", "General Marcus Jonathan", "Highlord Bolvar Fordragon"
Q_RV, Q_MASK, Q_NEXT = 6402, 6403, 6501
T_RV, T_MASK = "Stormwind Rendezvous", "The Great Masquerade"
OPT_SIGNAL = "Let Marshal Windsor know that I am ready."
OPT_WORD = "I am ready, as are my forces"

GATE = FLOOR.go(0, -9046.0, 436.0, 93.1, "about 6 yd from Squire Rowe's spawn, at the city gate")
WP0_SIDE = FLOOR.go(0, -9046.0, 448.0, 93.1, "6 yd from Windsor's arrival point wp0")
THRONE = FLOOR.go(0, -8446.4, 339.6, 121.4, "the throne room, beside Bolvar and Katrana")
KEEP = FLOOR.go(0, -8450.0, 345.0, 121.4, "the keep, beside Windsor's last waypoint wp23")
MARCUS_HOP = FLOOR.go(0, -8953.9, 524.0, 96.4, "3 yd from General Marcus Jonathan's spawn, 16 yd from EM0 and 20 yd from wp1")
MID = FLOOR.go(0, -9120.0, 392.0, 91.0, "between the flare and Windsor's summon point (about 30 yd from each; the gate is about 121 yd from the summon point)")

RSPAWN = (-9041.34, 432.94)
ROWE_P1 = (-9084.88, 419.23)
FLARE = (-9095.84, 411.18)
SUMMON = (-9148.40, 371.32)
WP = [(-9050.406250, 443.974792), (-8968.008789, 509.771759), (-8954.638672, 519.920410), (-8933.738281, 500.683533),
      (-8923.248047, 496.464294), (-8907.830078, 509.035645), (-8927.302734, 542.173523), (-8825.773438, 623.565918),
      (-8795.209961, 590.400269), (-8769.717773, 608.193298), (-8736.326172, 574.955811), (-8749.043945, 560.525330),
      (-8730.701172, 540.466370), (-8713.182617, 519.765442), (-8673.321289, 554.135986), (-8651.262695, 551.696045),
      (-8618.138672, 518.573425), (-8566.013672, 465.536804), (-8548.403320, 466.680695), (-8529.294922, 443.376495),
      (-8507.087891, 415.847321), (-8486.496094, 389.750427), (-8455.687500, 351.054321), (-8446.392578, 339.602783)]
EM0 = (-8964.973633, 512.194519)
EM15 = (-8449.006836, 337.693451)
MARCUS_SPAWN = (-8953.95, 521.02)
KATRANA_SPAWN = (-8437.96, 331.03)
BOLVAR_SPAWN = (-8439.98, 329.39)
BOLVAR_END = (-8447.39, 335.35)
ANDUIN, KATRANA = "Anduin Wrynn", "Lady Katrana Prestor"
ANDUIN_SPAWN = (-8439.71, 331.02)
EM14 = (-8506.34, 338.36)


def dist2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def march_ticks():
    """The march's tick times from the accept: each state a timer, the legs 1 s + distance / 2.5 yd/s, 0.1 s per tick without a timer."""
    leg = lambda a, b: 1 + dist2(a, b) / 2.5
    tm = {0: 5, 1: 5, 2: leg(WP[0], WP[1])}
    tm.update({3: 5, 4: 5, 5: 5, 6: 5, 7: 5, 8: 10, 9: 5, 10: 5, 11: 0, 12: 1, 13: 1, 14: 1, 15: 0, 16: 1, 17: 1, 18: 1, 19: 5, 20: 5, 21: 5})
    tm[22] = leg(EM0, (-8976.549805, 514.405701))
    tm.update({23: 10, 24: 5, 25: 0, 26: 0})
    for k in range(27, 44):
        tm[k] = leg(WP[k - 26], WP[k - 25])
    now, out = 0.0, {}
    for k in range(0, 44):
        out[k] = now
        now += tm[k] + 0.1
    return out


TICKS = march_ticks()


def leg_at(t):
    """The leg Windsor walks t s after the accept (ticks 27-43 start the legs wp1 -> wp2 ... wp17 -> wp18)."""
    for k in range(43, 26, -1):
        if TICKS[k] <= t:
            return WP[k - 26], WP[k - 25]
    return WP[0], WP[1]


# ==== the card's Lua: the heard monster lines, the death record, gossip and quest dialogs
LUA_RV = (
    "trtL = {} trtDie = {} trtDieT = {} trtGX = nil trtGY = nil trtGZ = nil trtAi = nil "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(tostring(arg1), 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif string.find(event, 'MONSTER', 1, true) then table.insert(trtL, { GetTime(), tostring(arg1) }) "
    "else local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieT[nm] = GetTime() end end "
    "end) end return 'rv watch' end "
    # the heard monster lines: the time of the first line holding `s`, nil when none
    "function trtclr() trtL = {} return 'rv cleared' end "
    "function trtheard(s) for i = 1, table.getn(trtL) do if string.find(trtL[i][2], s, 1, true) then return trtL[i][1] end end return nil end "
    "function trtsal() local n = 0 for i = 1, table.getn(trtL) do local m = trtL[i][2] "
    "if string.find(m, 'Light be with you, sir', 1, true) or string.find(m, 'You are an inspiration to us all', 1, true) or string.find(m, 'There walks a hero', 1, true) "
    "or string.find(m, 'We are but dirt beneath your feet', 1, true) or string.find(m, 'A moment I shall remember for always', 1, true) "
    "or string.find(m, 'Make way!', 1, true) or string.find(m, 'nerves of thorium', 1, true) or string.find(m, 'A living legend', 1, true) then n = n + 1 end end return 'rv salutes=' .. n .. ' end' end "
    "function trtdies(n) return 'rv dies ' .. n .. '=' .. (trtDie[n] or 0) .. ' end' end "
    # a unit as One sees it: selected by name, alive, within 11 yd
    "function trtunit(n) if UnitName('target') ~= n then return 'rv unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'rv unit=dead' end return 'rv unit=ok ' .. (CheckInteractDistance('target', 2) and 'near' or 'far') end "
    "function trthp(n) if UnitName('target') ~= n then return 'rv hp wrong ' .. tostring(UnitName('target')) .. ' end' end "
    "return 'rv hp ' .. n .. ' ' .. UnitHealth('target') .. '/' .. UnitHealthMax('target') .. ' end' end "
    # an open gossip frame: the options and the page text
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'rv ' .. tag .. ' closed end' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'rv ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' end' end "
    "function trtframes(tag) local g = (GossipFrame and GossipFrame:IsVisible()) and 'gossip' or 'nogossip' "
    "local q = ((QuestFrame and QuestFrame:IsVisible()) or (QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible()) or (QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible())) and 'quest' or 'noquest' "
    "return 'rv ' .. tag .. ' frames=' .. g .. '/' .. q .. ' end' end "
    "function trtchoose(s) if not (GossipFrame and GossipFrame:IsVisible()) then return 'rv choose=closed' end local o = { GetGossipOptions() } "
    "local i, k = 1, 1 while i <= table.getn(o) do if string.find(tostring(o[i]), s, 1, true) then SelectGossipOption(k) return 'rv choose=sent' end "
    "i = i + 2 k = k + 1 end return 'rv choose=none' end "
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then "
    "if string.find(tostring(GetTitleText()), t, 1, true) then AcceptQuest() return 'accepted' end return 'other' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    # two phases, one per poll: a living Onyxia's Elite Guard picked on an earlier poll gets the `.die` (the server has the selection
    # by then); else the cycle over the hostile units near picks the next living one and sends nothing
    "function trtkill() local n = \"Onyxia's Elite Guard\" "
    "if UnitName('target') == n and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'rv kill sent' end "
    "for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == n and UnitHealth('target') > 0 then return 'rv kill picked' end end return 'rv kill none' end "
    "function trtelite() local n = 0 for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == \"Onyxia's Elite Guard\" then n = n + 1 end end return 'rv elite visits=' .. n .. ' end' end "
    "return 'rv helpers'")

SELF = lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.quest status`, `.list auras` and `.gps` read the selection)")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def q(s):
    return "'%s'" % s.replace("'", "\\'")


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end puts one there (a plain wait, not a wait_for)."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself"), say(".gps", GPS), w(2), mark(mk + "e")]


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def hold_until(var, secs, every=0.25, mx_extra=60, mk=None, c=None):
    """Hold until `secs` seconds after the clock stamp `var`; a clock never stamped (its event never came, as on a rows world) holds nothing."""
    return until("return %s == nil or GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def heard(snip, mk, mx=120, c=None):
    """Hold until the client heard a monster line holding `snip`: the mark is set only when it came (an unheard line leaves its windows unjudged)."""
    return until("return trtheard(%s) ~= nil" % q(snip), every=0.25, mx=mx * 4, mk=mk, c=c or "the mark is the heard line \"%s\"" % snip)


def clock(var, snip, tag):
    """The Lua clock of a heard line: the client's own time of the event (the record's stamp), never a GetTime() after the poll."""
    return lua("%s = trtheard(%s) return 'rv clock %s ' .. tostring(%s)" % (var, q(snip), tag, var), "the clock %s: the time the client heard \"%s\"" % (tag, snip))


def AN(snip, anchor, lo, hi, quote, after, log="chat", mn=1, any_=None):
    """A window counted from the log's own line `anchor` (its first one after the mark `after`): anchor+lo .. anchor+hi."""
    return E(snip, log, anchor=anchor, anchor_log="chat", after=after, plus=lo, within=hi - lo, mn=mn, quote=quote, any_=any_)


def status_read(tag, qid, what, who=""):
    if who:
        return [mark(tag), say(".quest status %d %s" % (qid, who), "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_check(tag, qid, state, quote, premise=False, rewarded=None, when=None):
    """The core's `.quest status` line: "Quest ID: %u - [%s] - Rewarded: %s (...)", the state one of NONE / COMPLETE / UNAVAILABLE /
    INCOMPLETE / AVAILABLE / FAILED (QuestStatusToString); a rewarded quest reads [COMPLETE] with "Rewarded: Yes"."""
    text = "Quest ID: %d - [%s]" % (qid, state) + ((" - Rewarded: %s" % rewarded) if rewarded else "")
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=quote, when=when)


def npc_info(tag, what):
    """`.npc info` on the selection: the core's "Player selected: ...", then "npcFlags: %u." on its own line."""
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def flags_check(tag, flags, quote, premise=False):
    return E("npcFlags: %d." % flags, "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=quote)


def click(guid, c=None):
    return A({"click": guid}, c)


def gpsd(tag, at, near, why, line=None):
    """The selected unit's place by `.gps`, judged as `rv <tag> ok d=` within `near` yd of the point `at` (or of the leg `line` = (A, B))."""
    if line:
        (ax, ay), (bx, by) = line
        calc = ("local dx, dy = %.3f, %.3f local l2 = dx * dx + dy * dy local u = ((trtGX - (%.3f)) * dx + (trtGY - (%.3f)) * dy) / l2 "
                "if u < 0 then u = 0 end if u > 1 then u = 1 end local d = math.sqrt((trtGX - (%.3f + u * dx)) ^ 2 + (trtGY - (%.3f + u * dy)) ^ 2) "
                % (bx - ax, by - ay, ax, ay, ax, ay))
    else:
        calc = "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) " % at
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'rv %s armed'" % tag), w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the selected unit's place (%s)" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not trtGX then return 'rv %s noread' end %s if d <= %g then return 'rv %s ok d=' .. string.format('%%.1f', d) end return 'rv %s off d=' .. string.format('%%.1f', d)"
                % (tag, calc, near, tag, tag), why), w(1), mark(tag + "e")]


def gpsd_check(tag, text, premise=False):
    return E("rv %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)


def hop_to(name, tag, what, at=None, near=None, line=None):
    """One hops onto the live spot of the selected unit (`.gps` reads the selection, `.go xyz` lands there); a walker is 30-100 yd from any fixed stand.
    With `at` (a point) or `line` (a leg) the same read is judged first: the unit stood within `near` yd of it."""
    a = pick_unit(name)
    if at or line:
        a += gpsd(tag + "p", at, near, "the place of %s" % what, line=line)
    a += [lua("trtGX = nil trtGY = nil trtGZ = nil return 'rv %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, setup: the place of %s (`.gps` reads the selection)" % what),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
          lua("if UnitName('target') == %s and UnitHealth('target') > 0 and trtGX then SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGZ), 'SAY') return 'rv %s hop=sent' end return 'rv %s hop=none'"
              % (q(name), tag, tag), "FALLBACK, setup: One hops onto the live spot of %s (the shortest legal way to the subject)" % what), w(2), mark(tag + "e")]
    return a


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'rv ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(who, tag="ai"):
    return [E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply of %s came (its class is the mode read, recorded in the chat log: npc_squire_rowe on a C++ world, the core's default on a rows world)" % who)]


def CH(snip, base, lo, hi, quote, log="chat", premise=False, mn=1):
    return E(snip, log, after=("%s+%g" % (base, lo)) if lo else base, before="%s+%g" % (base, hi), mn=mn, premise=premise, quote=quote)


def FCH(snip, base, lo, hi, quote, log="chat"):
    return F(snip, log, after=("%s+%g" % (base, lo)) if lo else base, before="%s+%g" % (base, hi), quote=quote)


def at_texts(x, y):
    """The wire's ` at X Y` of a create at (x, y): one decimal from float32, so both neighbours of each coordinate."""
    def c(v):
        return sorted({"%.1f" % (math.floor(v * 10) / 10), "%.1f" % (math.ceil(v * 10) / 10)})
    return [" at %s %s" % (a, b) for a in c(x) for b in c(y)]


def at_check(base, lo, hi, pt, quote):
    t = at_texts(*pt)
    return E(t[0], "wire", any_=t[1:], after="%s+%g" % (base, lo), before="%s+%g" % (base, hi), mn=1, quote=quote)


def start_acts():
    return [mark("s0"), say(".gm on", "FALLBACK, setup: GM for the hop"), w(1),
            say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5),
            lua(LUA_RV, "the card's Lua helpers"), lua("return trtwatch()", "the heard-line record, the death record and the `.gps` parse are armed"), w(0.5)]


GM_OFF = [say(".gm off", "One is a player again: the clicks, the accepts and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first"), w(1)]


def dialog(tag, name, guid):
    """The hop onto the giver, the click and its page recorded under `g_<tag>` (options and the text's start)."""
    return hop_to(name, "hp_" + tag, name) + [click(guid, "the click on %s opens its page" % name), w(1)] + \
        lread("g_" + tag, "return trtgossip('%s')" % tag, "a record: the page's options and text start (benilla's, unverified)", wait=0.5)


def choose(sub, mk, what):
    """The gossip option by its text: the mark is the click."""
    return [mark(mk), lua("return trtchoose(%s)" % q(sub), "the lead chooses the option \"%s\" (%s)" % (sub, what)), w(0.5)]


def accept_act(title, mk, what):
    return until("local r = trtaccept(%s) return r == 'accepted'" % q(title), every=1, mx=10, mk=mk, c="the lead presses Accept on %s" % what)


def turnin_acts(title, what, mk="tin"):
    return [until("local r = trtturnin(%s) return r == 'reward'" % q(title), every=1, mx=15, mk=mk, c="the lead completes and takes the reward of %s" % what), w(2)]


def option_clauses(tag, quote):
    return [E("rv %s options=1 " % tag, "lua", after="g_" + tag, before="g_" + tag + "e", mn=1, quote=quote + ": one option on the page"),
            E(OPT_SIGNAL, "lua", after="g_" + tag, before="g_" + tag + "e", mn=1, quote=quote + ": the option \"%s\"" % OPT_SIGNAL)]


# ==== the cards
CARDS = []

SETUP_WHY = "the fixed cost of the run: the hop to the gate and the throne room (no game_tele names the place), the quest premises and the world proof"
ALL5 = ["i1", "i2", "w2", "i3", "w1"]


def die_if(name, mk, what):
    """`.die` on the selection only when it is `name` (a stray `.die` must never reach another unit): the mark is the act."""
    return [mark(mk), lua("if UnitName('target') == %s then SendChatMessage('.die', 'SAY') return 'rv %s die=sent' end return 'rv %s die=none'" % (q(name), mk, mk),
                          "FALLBACK, %s (the `.die` goes out only when %s is the selection)" % (what, name)), w(1)]


class Card:
    def __init__(self, cid, title, steps, est, setup_why, expect_fail, header, rewarded, absent, party="One"):
        self.cid, self.title, self.steps, self.est = cid, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent, self.party = rewarded, absent, party
        self.timeout = timeout_of(est)


def add(*a, **k):
    CARDS.append(Card(*a, **k))


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-event-stormwind-rendezvous loaded: Squire Rowe's gossip and the signal, Windsor's march, the keep) and on a rows world "
    "(rows run: i3 / w1, the module not loaded: the rows package rv-rows, ids 5503001-5503099, is not written yet, so a rows world has no option on Rowe and no Windsor at all). "
    "The world picks the mode; the card neither cleans nor switches it. `depends` holds the module, the rows update of the rows package (20261118970000) and the harness crate. "
    "NO WORLD-WIDE COMMAND: the event is a quest chain with no clock, so the cards run on all five worlds. Squire Rowe and Windsor are unique, so each card is NOT WITH the other; "
    "rv-masquerade also turns Bolvar's and Katrana's flags off for minutes, so it is not with sc-katrana. Neither is alone on its world (no event clock, no shared boss, no restart). "
    "Quote keys: P / F / A / Q / J / L / K / B / Z / T / X = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; D1-D7 = SHEET 1.13. "
    "THE FIXED MODULE IS JUDGED (DECISIONS 3): items 1, 2, 3, 5, 6, 7, 9, 10 and 11 of SHEET 8.2 are judged as FIXED. A clause that meets one (here items 1, 7, 9 and 11) says FIXED in its quote "
    "and is red on a C++ world until the fix is built, with no `expect_fail` on a C++ world for it. The other defects are notes, judged as the C++ is. "
    "ROWE'S PAGES (DECISIONS 2) are judged on the texts of npc_text 9063 / 9065 / 9066 (broadcast 14385 / 14387 / 14390): those clauses are red on every world until the rows package ships the texts. "
    "On a C++ world they are plain reds, as a fixed defect's clause is, never an `expect_fail` (one would hide the option clauses of the same step). "
    "THE ROWS BRIDGES: the rows package rv-rows (update 20261118970000) is applied on i3 / w1, so only rv-masquerade's Keep step carries an i3 / w1 `expect_fail`, naming the core request RV-C1 (the elite guards' AI); every other step is judged on both modes. "
    "THE RIDE'S END: each card's Ride step reads where Windsor's ride to wp0 ended; it is an `expect_fail` on every world until the straight ride lands (its quote names the navmesh cause). "
    "A ROWS RUN STOPS at the first click on Windsor (rv-signal Escort, rv-masquerade March): before R1 no Windsor exists on a rows world and the runner has no conditional click, so the click is "
    "`not found` and the run aborts there with its Restore unplayed. Nothing the card made before that click outlives it but the quest states, which the harness's [setup] takes back at the next run "
    "(the bot's strategies are set only after that click). "
    "Setup and Restore carry no `expect_fail`: they read only what both modes give (the AI read, the hops, the quests, the flags). "
    "Every window is read on the wire or in the chat. A window hangs on a mark set inside its own step (a click, the accept) or on the log's own line (`anchor_on`: the yawn 8091, 8210, 8246, 8249); "
    "the Lua clock of a heard line is the client's own time of that line. An anchor a world never sends leaves its windows unjudged. "
    "The client's sight is about 90 yd and a say or an emote carries 25 yd: every read of a unit and every heard say is made from a stand within those, named where it stands. "
    "Count deaths by \"X dies.\" lines only. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

SPEC_NOTES = (
    "SHEET points the card does not follow, and why: F1's `.gps` of Rowe is read at about g+11, not g+7 (his run at rate 1.1 brings him to his second point at about g+8.9, "
    "where he kneels 5 s; at g+7 he is still running). "
    "The keep's windows count from the logged 8210, not from the word: tick 43 says 8207 at the start of the last leg and leaves the module's timer at that leg's 8 s, "
    "so tick 44 comes 8 s after the word and 8210 at about w+78, not w+70. "
    "A1's read follows the yawn 8091 (Windsor rides at 1.0 x the run speed, so the SHEET's g+35..g+40 is only about right). "
    "F2's and A4's kneel and salute and J8's kneeling guards are animations: they print no chat line and no core read prints a stand state. The six summoned guards share entry 68 "
    "with the gate's own City Guards, so no read picks a summoned one for sure, and J8's `.gps` of one is not made. "
    "Anduin's place at the safe hall (K4) is recorded and his walk home is judged at z+30, not z+20 (67 yd at the walk's 2.5 yd/s). "
    "'Pali', the grouped second seat, is the bot Two (the harness has one human client). Two takes 6403 through the lead's accept: QuestHandler sends the party-accept confirmation to every member "
    "that passes CanTakeQuest, and the bot's ConfirmQuestAction accepts it; CanTakeQuest needs 6402 rewarded, so the Setup gives Two 6402 complete and Two turns it in at Windsor "
    "by its talk before the lead's turn-in. Two stays at wp0 and is judged far at the credit (Z2, item 9 FIXED). "
    "K3's click on Bolvar is a `.npc info` read (`npcFlags: 0.`): a click on a unit with no service stops the run. ")


def arrival_watch(gvar, rowe_tag=None):
    """From the signal's click: a stand between the flare and the summon point for Rowe's run, the flare and the summon, then back at the gate at g+17 for 14389 and the arrival."""
    a = [say(MID, "FALLBACK: the stand between the flare and Windsor's summon point (from the gate the summon point is about 121 yd away, past the client's sight)"), w(2)]
    if rowe_tag:
        a += [hold_until(gvar, 10.5, c="g+10.5: Rowe kneels at his second point from about g+8.9 for 5 s (run rate 1.1)")] + pick_unit(ROWE)
        a += gpsd(rowe_tag, ROWE_P1, 4, "Squire Rowe at his second point")
    a += [hold_until(gvar, 17, c="g+17: the flare (about g+13.9) and the summon (about g+15.4) were in sight of the stand"),
          say(GATE, "FALLBACK: back at the gate, 6 yd from Rowe's home and 9 yd from wp0 (14389, the yawn and the greeting are says, heard within 25 yd)"), w(2)]
    return a


def greeting(after, quote):
    """A5: 8090 naming One (`$n`: the lead's own name, written One and renamed with the slot), anchored on the yawn 8091."""
    return AN("I knew you would come, One. It is good to see you again, friend.", "Yawww!", 5.5, 9.5, quote, after)


A5_Q = ("A5 (item 7, FIXED: one timer per branch, so the salute comes 5 s and the greeting 2 s after it, 7 s after the yawn): Windsor says 8090 naming One in yawn+5.5..+9.5; "
        "today the shared timer brings it about 4.5 s after the yawn (red on a C++ world until the fix)")


RIDE_END = "move 12580 run to "
RIDE_WHY = ("today the path ends under the pavement: mmaps tile 0004831 has no Stormwind.wmo floor at the gate, so Detour snaps the ride's end to the ground "
            "under the bridge, `move 12580 run to -9052.3 440.6 89.5` (3.9 yd off wp0, 3.6 yd below the pavement's 93.06; w1-20261122-002111, w2-20261122-002114); "
            "the straight ride (rows update 20261118980000: the ride's datalong3 0; module fix 4f2f9cec9: MOVE_NONE) ends it on wp0, so the step is an `expect_fail` "
            "on every world until both land")


def tenths(lo, hi):
    return ["%.1f" % (k / 10.0) for k in range(int(round(lo * 10)), int(round(hi * 10)) + 1)]


def ride_step():
    """A1's ride end, a state read: the latest `move 12580 run to` line (the ride's start and its arrival both carry its end point) at the Signal's end."""
    x0, y0, z0 = WP[0][0], WP[0][1], 93.06
    fx, fy, fz = "%.1f" % x0, "%.1f" % y0, "%.1f" % z0
    xs, ys, zs = tenths(x0 - 0.5, x0 + 0.5), tenths(y0 - 0.5, y0 + 0.5), tenths(z0 - 0.5, z0 + 0.5)
    c = [E(RIDE_END + fx + " ", latest=RIDE_END, any_=[RIDE_END + v + " " for v in xs if v != fx],
           quote="A1 (the ride's end): Windsor's ride ends on the pavement at wp0, x %s within 0.5 yd; %s" % (fx, RIDE_WHY)),
         E(" %s " % fy, latest=RIDE_END, any_=[" %s " % v for v in ys if v != fy], quote="A1 (the ride's end): y %s within 0.5 yd" % fy),
         E(" %s " % fz, latest=RIDE_END, any_=[" %s " % v for v in zs if v != fz], quote="A1 (the ride's end): z %s within 0.5 yd, on the pavement" % fz),
         F(" 0.", latest=RIDE_END, any_=[" %d." % k for k in range(1, 92)],
           quote="A1 (the ride's end): an end below z 92, under the pavement (z is the line's only field of the form ` <0-91>.`: x is negative, y about 444, the counts whole)")]
    return Step("Ride", "Ride: where Windsor's ride to wp0 ended, read on his last run line (A1)", [w(0.5)], c, timeout=60, ferr=False)


# ------------------------------------------------------------------------------------------------------------ rv-signal
def card_signal():
    # ---- Setup
    acts = start_acts() + [say(GATE, "FALLBACK, setup: the hop to Squire Rowe's gate (no game_tele names the place)"), w(8)]
    acts += [SELF, w(0.5)]
    for qid in (Q_MASK, Q_RV, Q_NEXT):
        acts += [say(".quest remove %d" % qid, "FALLBACK, setup: %d out of the log" % qid), w(1)]
    acts += status_read("q0", Q_RV, "6402 before the card") + pick_unit(ROWE)
    acts += [mark("v0"), lua("return trtunit(%s)" % q(ROWE), "Squire Rowe: alive, within 11 yd"), w(1), mark("v0e")]
    acts += aiinfo_read("the selected Squire Rowe") + [NO_TARGET] + list(GM_OFF) + [w(2), mark("su")]
    chk = [status_check("q0", Q_RV, "NONE", "6402 is not in the log", premise=True),
           E("rv unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Squire Rowe is alive and selected after the hop; otherwise cannot judge")]
    chk += aiinfo_checks("Squire Rowe") + [FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the gate, the quests out, the AI read on Squire Rowe (W2), GM off", acts, chk, control=True, timeout=120)

    # ---- Pages: P1 and P2 on the texts of npc_text 9063 / 9065 (broadcast 14385 / 14387)
    a = dialog("p1", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1), SELF, w(0.5),
                                          say(".quest add %d" % Q_RV, "FALLBACK: 6402 into the log"), w(1), say(".quest complete %d" % Q_RV, "FALLBACK: 6402 complete (an objective of the chain)"), w(1), NO_TARGET, w(0.5)]
    a += status_read("q1", Q_RV, "6402 after the add") + dialog("p2", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    c = [E("rv p1 options=0 ", "lua", after="g_p1", before="g_p1e", mn=1, quote="P1: Rowe offers no option to a lead without the quest"),
         E("move along if you have nothing to ask of me", "lua", after="g_p1", before="g_p1e", mn=1,
           quote="P1 (DECISIONS 2): the page is text 9063, broadcast 14385 \"Greetings, citizen. I ask that you move along if you have nothing to ask of me.\" (red on every world until the rows ship it)"),
         status_check("q1", Q_RV, "COMPLETE", "6402 is complete after the GM lines (the premise of the option)", premise=True)]
    c += option_clauses("p2", "P2")
    c.append(E("Would you like me to signal him now", "lua", after="g_p2", before="g_p2e", mn=1,
               quote="P2 (DECISIONS 2): the page is text 9065, broadcast 14387 \"You made it! Outstanding! Marshal Windsor has been expecting you. Would you like me to signal him now?\" (red on every world until the rows ship it)"))
    pages = Step("Pages", "Pages: Rowe's page without the quest (P1) and with 6402 complete (P2), on the texts the module's gossip reads", a, c, timeout=200)

    # ---- Signal: the signal, the flare, the summon, the arrival (F1, F3-F5, P3, A1-A3, A5)
    a = [lua("return trtclr()", "the heard-line record is cleared")] + dialog("p3", ROWE, ROWE_GUID)
    a += choose(OPT_SIGNAL, "g", "the signal: the mark is the click") + [lua("trtG = GetTime() return 'rv clock g'"), lua("CloseGossip() return 'closed'")]
    a += arrival_watch("trtG", "f1")
    a += [hold_until("trtG", 30.5, c="g+30.5: Rowe is home (about g+20) with his gossip flag")] + dialog("p4", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    a += [heard("Yawww", "y", mx=90, c="the mark is Windsor's 8091 yawn at his arrival, heard by the client; unset when it never came"), clock("trtY", "Yawww", "y")]
    a += pick_unit(WIND) + gpsd("a1", WP[0], 5, "Reginald Windsor at his arrival point wp0 (the C++ walks him there by the path finder, whose end lay 3.9 yd from wp0 on w2-20261121-184153)")
    a += [hold_until("trtY", 12, c="y+12: past the greeting (y+7 fixed, about y+4.5 today)"),
          say(MID, "FALLBACK: the stand on Mercutio's way back to the summon point (his despawn there is past the gate's sight)"), w(2)]
    c = [CH("seen 12580 ", "g", 10, 19, "F4: Windsor is created (the wire `seen 12580`) in g+11..g+18 (the SHEET window, widened 1 s), seen from the stand", log="wire"),
         at_check("g", 10, 19, SUMMON, "F4: and at the summon point (-9148.40, 371.32)"),
         CH("go+ 181987 ", "g", 9, 17, "F3: the Flare of Justice 181987 is created in g+10..g+16", log="wire"),
         at_check("g", 9, 17, FLARE, "F3: and at (-9095.84, 411.18)"),
         CH("go- 181987 ", "g", 19, 31, "F3: and it is gone about 10 s later (in sight of the gate, 55 yd)", log="wire"),
         gpsd_check("f1", "F1: Rowe stands within 4 yd of (-9084.88, 419.23) at about g+11 (his second point, 5 s kneel from about g+8.9)"),
         CH("The signal has been sent", "g", 14, 31, "F5 (broadcast 14389): Rowe says the signal has been sent in g+15..g+30"),
         E("rv p4 options=0 ", "lua", after="g_p4", before="g_p4e", mn=1, quote="P3: after the signal Rowe offers no option"),
         E("currently indisposed", "lua", after="g_p4", before="g_p4e", mn=1, quote="P3: the page is text 9064 (broadcast 14386, \"... he is currently indisposed ...\")"),
         gpsd_check("a1", "A1: Windsor stands within 5 yd of wp0 (-9050.41, 443.97) at his arrival"),
         CH("seen 12581 ", "g", 10, 60, "A2: Mercutio (12581) is created at the arrival (read from the first create to past the yawn)", log="wire"),
         greeting("g", A5_Q),
         AN("gone 12581 ", "Yawww!", 11, 20, "A3: Mercutio runs back (unwalked at the dismount, a 12.4 s run on the wire) and despawns on reaching the summon point: gone in yawn+11..+20, "
            "not the SHEET's walk of about 49 s (seen from the stand by the summon point)", "g", log="wire")]
    sig = Step("Signal", "Signal: the option, Rowe's run, the flare and the summon, Windsor's arrival and greeting, Mercutio's way back (F1, F3-F5, P3, A1-A3, A5)", a, c, timeout=300)

    # ---- Escort: the hand (Q1, Q2), the march's start (J1-J6), the abort (T3), again (F4, A5), the idle despawn (T1, J3, P2)
    a = [say(WP0_SIDE, "FALLBACK: back beside wp0, where Windsor waits"), w(3),
         heard("It is good to see you again", "gr", mx=30, c="the mark is the greeting 8090: Windsor is a quest giver from it on (a click before it finds no service)")]
    a += hop_to(WIND, "hw", "Reginald Windsor") + [click(WIND, "the click on Windsor opens the quest frame (a rows world has no Windsor: the run stops here, see the header)"), w(1.5)]
    a += turnin_acts(T_RV, "6402 (Windsor takes it)", mk="tin") + [w(1), click(WIND, "the reward closes the quest frame and the server offers nothing next (w2-20261121-184153, w2-20261121-185313: 6402 rewarded, 6403 never offered): the lead clicks Windsor again, whose gossip now lists 6403"), w(1.5), accept_act(T_MASK, "a", "6403 \"The Great Masquerade\""), lua("trtA = GetTime() return 'rv clock a'"), heard("On guard, friend", "j1h", mx=6, c="One stays at wp0 until Windsor's 8107 (a say, heard within 25 yd); the yells 8109 and 8119 carry to the stand")]
    a += [say(MARCUS_HOP, "FALLBACK: the stand by Marcus's spawn, 16 yd from EM0 and 20 yd from wp1 (from wp0 the guards, EM0 and Marcus are about 110 yd away, past the client's sight)"), w(2)]
    a += status_read("q2", Q_MASK, "6403 after the accept")
    a += [hold_until("trtA", 15, c="a+15: Marcus walks to EM0 from a+10")] + pick_unit(MARCUS) + gpsd("j5", EM0, 3, "General Marcus Jonathan at EM0")
    a += [hold_until("trtA", 38, c="a+38: Windsor is about 70 yd along the leg wp0 -> wp1, inside the stand's sight")] + pick_unit(WIND)
    a += gpsd("j6", None, 5, "Reginald Windsor on the leg wp0 -> wp1", line=(WP[0], WP[1]))
    a += [lua("TargetByName(%s, true) return 'rv picked'" % q(WIND)), w(0.5)]
    a += [hold_until("trtA", 42, c="a+42: the abort, before tick 3 (about a+53, Windsor at wp1, Marcus's 8121)")] + die_if(WIND, "x", "the abort: Windsor is killed mid-march (T3)")
    a += [lua("trtX = GetTime() return 'rv clock x'")]
    a += [hold_until("trtX", 5, c="x+5")] + pick_unit(MARCUS) + gpsd("m1", MARCUS_SPAWN, 4, "General Marcus Jonathan after the abort")
    a += [hold_until("trtX", 30, c="x+30: Marcus's 8121 was due at about x+11")] + gps_probe("pr")
    a += [say(GATE, "FALLBACK: back at Squire Rowe"), w(3)] + dialog("p5", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    a += [lua("return trtclr()", "the heard-line record is cleared for the second summon")] + dialog("p6", ROWE, ROWE_GUID)
    a += choose(OPT_SIGNAL, "g2", "the signal again") + [lua("trtG2 = GetTime() return 'rv clock g2'"), lua("CloseGossip() return 'closed'")]
    a += arrival_watch("trtG2")
    a += [heard("Yawww", "y2", mx=60, c="the mark is the second Windsor's yawn")]
    a += [hold_until("trtA", 238, c="a+238: the six guards' 240 s end at about a+250"),
          say(MARCUS_HOP, "FALLBACK: the stand by the six guards for their despawn (past the gate's sight)"), w(2),
          hold_until("trtA", 260, c="a+260"), say(WP0_SIDE, "FALLBACK: back beside wp0, where the second Windsor idles"), w(2)]
    a += [hold_until("trtG2", 322, mx_extra=60, c="g2+322: the second Windsor's idle despawn is due at about g2+315.4 (300 s from his summon at g2+15.4)")]
    a += dialog("p7", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    c = [status_check("q2", Q_MASK, "INCOMPLETE", "Q1: 6403 is in the log after the accept (6402 was taken from the lead at Windsor)"),
         CH("On guard, friend", "a", 0, 4, "Q2 / J1: Windsor says 8107 in a+0..a+3"),
         CH("lifetime ago in Karazhan", "a", 3, 9, "J2: Windsor yells 8109 in a+4..a+8"),
         CH("Seize him! Seize the worthless criminal", "a", 8, 16, "J4: the zone yell 8119 in a+9..a+14 (SHEET window, widened 1 s)"),
         E("seen 68 ", "wire", after="a+8", before="a+16", mn=6, per_unit=True, quote="J3: six City Guards (68) are created in a+9..a+14, seen from the stand by EM0 (recorded with their guids)"),
         gpsd_check("j5", "J5: Marcus stands within 3 yd of EM0 (-8964.97, 512.19) at about a+16"),
         gpsd_check("j6", "J6: Windsor is within 5 yd of the leg wp0 -> wp1 at about a+39"),
         gpsd_check("m1", "T3 (item 11, FIXED: the abort respawns Marcus as tick 29 does): Marcus stands within 4 yd of his spawn (-8953.95, 521.02) at x+5; "
                    "today he stays at EM0 (red on a C++ world until the fix)"),
         FCH("Reginald, you know that I cannot let you pass", "x", 0, 34, "T3: Marcus's 8121 (due at about x+11) does not come after Windsor's death (the window holds the `.gps` reply of the probe pr)"),
         E("rv p5 options=1 ", "lua", after="g_p5", before="g_p5e", mn=1, quote="T3 / P2: after the abort Rowe offers the option again (PokeRowe reset him)"),
         CH("seen 12580 ", "g2", 10, 19, "F4: the second Windsor is created in g2+11..g2+18, seen from the stand", log="wire"),
         at_check("g2", 10, 19, SUMMON, "F4: at the summon point"),
         greeting("g2", "A5 (item 7, FIXED): the second arrival's greeting 8090 naming One in yawn+5.5..+9.5 (red on a C++ world until the fix)"),
         E("gone 68 ", "wire", after="a+246", before="a+258", mn=6, per_unit=True, quote="J3 (T1): the six guards are gone at 240 s (a+248..a+256), seen from the stand by EM0"),
         E("gone 12580 ", "wire", after="g2+312", before="g2+326", mn=1, quote="T1: the second Windsor is gone 300 s after his summon (about g2+315.4)"),
         E("rv p7 options=1 ", "lua", after="g_p7", before="g_p7e", mn=1, quote="P2 (T1): after the idle despawn Rowe offers the option again (`PokeRowe` reset him)")]
    esc_ = Step("Escort", "Escort: the hand-over and the accept (Q1, Q2), the march's first minute (J1-J6), the abort by Windsor's death (T3), the second signal (F4, A5) and the idle despawn (T1, J3, P2)",
                a, c, timeout=700)

    # ---- Restore
    a = [lua("CloseGossip() CloseQuest() return 'closed'", "Restore: the dialogs are closed"), w(1), SELF, w(0.5)]
    for qid in (Q_MASK, Q_RV, Q_NEXT):
        a += [say(".quest remove %d" % qid, "FALLBACK, Restore: %d out of the log" % qid), w(1)]
    a += [NO_TARGET, w(0.5), say(MARCUS_HOP, "FALLBACK, Restore: the hop to General Marcus Jonathan's spawn"), w(8)] + pick_unit(MARCUS)
    a += die_if(MARCUS, "mk", "Restore: Marcus (left at EM0 by today's abort, item 11) is killed so the respawn puts him at his spawn") + [w(2)]
    a += [say(".respawn", "FALLBACK, Restore: the dead near One come back at their spawns (Marcus, mounted)"), w(4)]
    a += pick_unit(MARCUS) + gpsd("rm", MARCUS_SPAWN, 4, "General Marcus Jonathan after the respawn")
    a += [say(GATE, "FALLBACK, Restore: back at Squire Rowe"), w(8)] + dialog("pz", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    a += status_read("rq", Q_MASK, "6403 removed") + status_read("rr", Q_RV, "6402 removed")
    c = [gpsd_check("rm", "Restore: Marcus stands within 4 yd of his spawn (-8953.95, 521.02) after the respawn"),
         E("rv pz options=0 ", "lua", after="g_pz", before="g_pze", mn=1, quote="Restore: with 6402 removed Rowe offers no option"),
         status_check("rq", Q_MASK, "NONE", "Restore: 6403 is out of the log"), status_check("rr", Q_RV, "NONE", "Restore: 6402 is out of the log")]
    rest = Step("Restore", "Restore: the quests out, Marcus back at his spawn, Rowe's page read back; the first Windsor's corpse unsummons itself 7 min after his death", a, c, timeout=240)

    steps = finish(setup, [pages, sig, ride_step(), esc_, rest])
    add("rv-signal", "Stormwind Rendezvous: Rowe's signal, the flare and Windsor's arrival, the hand-over, the abort, the second signal and the idle despawn (W2, P1-P3, F1, F3-F5, A1-A3, A5, Q1, Q2, J1-J6, T1, T3)",
        steps, 760, SETUP_WHY, {k: ["Ride"] for k in ALL5},
        ["Lead faction: One (Alliance content). Not with rv-masquerade (Rowe and Windsor are unique). "
         "KNOWN FAILS: on every world the P1 / P2 page texts (npc_text 9063 / 9065 are not in the world until the rows package ships them: DECISIONS 2); on a C++ world A5 (item 7) and "
         "T3's Marcus (item 11) are judged as fixed by the module fix; the rows update 20261118970000 gives Rowe's option and Windsor on i3 / w1; only Ride is an `expect_fail`, on every world (the ride's end under the pavement, see its quote). "
         "Measures W2, P1-P3, F1, F3-F5, A1-A3, A5, Q1, Q2, J1-J6, T1, T3 (SHEET 5.1: Setup; Pages; Signal = Signal + Arrival; Escort = Hand + March + Abort + Again + Idle, a window cannot cross a step end; Restore). "
         "WHAT THE CARD LEAVES: One at Squire Rowe with GM off, 6402 / 6403 / 6501 out of the log, Marcus respawned at his spawn; the first Windsor's corpse unsummons itself 7 min after the abort "
         "(PokeRowe freed Rowe at the death, so a rerun is not blocked by it); the second Windsor and the six guards despawned by their own timers (T1, J3); nothing else runs. About 13 min.",
         SPEC_NOTES], [4322], [Q_RV, Q_MASK, Q_NEXT])


# ------------------------------------------------------------------------------------------------------------ rv-masquerade
J7 = [(53, "Reginald, you know that I cannot let you pass", "J7 8121"), (58, "You must do what you think is right, Marcus", "J7 8123"),
      (63, "Holding me here is not the right decision, Marcus", "J7 8133"), (68, "appears lost in contemplation", "J7 8124 (emote)"),
      (73, "I am ashamed, old friend", "J7 8125"), (78, "We shame our ancestors", "J7 8132"), (88, "Dear friend, you honor them", "J7 8126"),
      (93, "Now, it is time to bring her reign to an end, Marcus", "J7 8134"),
      (98, "Stand down! Can you not see that heroes walk among us?", "J8 8127"), (101, "Move aside! Let them pass!", "J8 8128"),
      (104, "Reginald Windsor is not to be harmed", "J9 8129"), (114, "Go, Reginald. May the light guide your hand.", "J9 8130"),
      (125, "Thank you, old friend. You have done the right thing.", "J10 8205"), (135, "Follow me, friends. To Stormwind Keep!", "J10 8206")]

# the keep's lines from the logged 8210 (tick 50; the module's timers 4, 5.1, 5, 4, 10, 5, 5, 5, 4, 5, 2, 10, 1, 2, ... s, 0.1 s per tick):
# (offset from it, text, row, log); each window is offset-1.5 .. offset+2.5
KEEP_LINES = [(4.0, "To the safe hall, your majesty.", "K4 8212", "chat"), (9.1, "The masquerade is over, Lady Prestor", "K5 8211", "chat"),
              (14.1, "Katrana Prestor laughs", "K5 8214 (emote)", "chat"), (18.1, "You will be incarcerated and tried for treason", "K5 8215", "chat"),
              (28.1, "And as your limp body dangles from the rafters", "K5 8216", "chat"), (33.1, "You will not escape your fate, Onyxia", "K5 8218", "chat"),
              (38.1, "reaches into his pack and pulls out the encoded tablets", "K5 8226 (emote)", "chat"),
              (43.1, "The Dark Irons thought these tablets to be encoded", "K5 8227", "chat"),
              (47.1, "Let the truth resonate throughout these halls", "K5 8219", "chat"),
              (52.1, "reads from the tablets", "K5 8228 (emote)", "chat"),
              (54.1, "spell 20358 by 12580", "K6 (Reading Tablets, the cast start on the wire)", "wire"),
              (65.1, "Bolvar Fordragon gasps", "K8 8236 (emote)", "chat"), (67.1, "Curious... Windsor, in this vision, did you survive", "K8 8235", "chat"),
              (73.0, "Dragon filth! Guards! Guards! Seize this monster!", "K8 8237", "chat"), (73.1, "Onyxia laughs", "K8 8238 (emote)", "chat"),
              (75.1, "Guards, come to your lord's aid!", "K9 8239", "chat"), (80.6, "DO NOT LET HER ESCAPE!", "K10 8247", "chat")]
T_ANCHOR = "Majesty, run while you still can"
K_ANCHOR = "Was this fated, Windsor"
Z_ANCHOR = "Reginald... I... I am sorry"
SALUTES = ["Light be with you, sir", "You are an inspiration to us all", "There walks a hero", "Make way!", "We are but dirt beneath your feet",
           "A moment I shall remember for always", "nerves of thorium", "A living legend"]
ELITE = "Onyxia's Elite Guard"


def card_masquerade():
    # ---- Setup
    acts = start_acts() + [say(GATE, "FALLBACK, setup: the hop to Squire Rowe's gate (no game_tele names the place)"), w(8)]
    for qid in (Q_RV, Q_MASK, Q_NEXT):
        acts += [say(".quest remove %d Two" % qid, "FALLBACK, setup: Two's %d out of its log (the harness's quest setup serves the lead only)" % qid), w(1)]
    acts += [say(".quest add %d Two" % Q_RV, "FALLBACK, setup: 6402 on Two (6403's previous quest: without it rewarded CanTakeQuest refuses Two the party accept, "
                                         "w2-20261122-012605 `[Prevent] Quest ID: 6402`); it has no objective, so the add completes it"), w(1),
             say(".quest complete %d Two" % Q_RV, "FALLBACK, setup: 6402 complete on Two"), w(1)]
    acts += [say(".bot strategy -stay Two", "FALLBACK, setup: Two follows (a run stopped before its Restore leaves the strategy saved with the bot)"), w(1),
             say(".bot strategy -passive Two", "FALLBACK, setup: Two acts again"), w(1)]
    acts += status_read("t0", Q_MASK, "Two's 6403 before the card", who="Two")
    acts += [SELF, w(0.5)]
    for qid in (Q_MASK, Q_RV, Q_NEXT):
        acts += [say(".quest remove %d" % qid, "FALLBACK, setup: %d out of the lead's log" % qid), w(1)]
    acts += [say(".quest add %d" % Q_RV, "FALLBACK, setup: 6402 into the log"), w(1), say(".quest complete %d" % Q_RV, "FALLBACK, setup: 6402 complete"), w(1), NO_TARGET, w(0.5)]
    acts += status_read("q0", Q_RV, "6402 after the add")
    acts += [say(THRONE, "FALLBACK, setup: the hop to the throne room (Bolvar's and Katrana's flags)"), w(8)] + pick_unit(BOLVAR)
    acts += npc_info("bf", "Bolvar's flags before the card") + pick_unit(KATRANA) + npc_info("kf", "Katrana's flags before the card")
    acts += [say(GATE, "FALLBACK, setup: back to the gate"), w(8)] + pick_unit(ROWE)
    acts += [mark("v0"), lua("return trtunit(%s)" % q(ROWE), "Squire Rowe: alive, within 11 yd"), w(1), mark("v0e")]
    acts += aiinfo_read("the selected Squire Rowe") + [NO_TARGET] + list(GM_OFF) + [w(2), mark("su")]
    chk = [status_check("t0", Q_MASK, "NONE", "Two's 6403 is out of its log (it takes it by the party accept)", premise=True),
           status_check("q0", Q_RV, "COMPLETE", "6402 is complete in the lead's log", premise=True),
           flags_check("bf", 3, "Bolvar has his quest-giver and gossip flags (a rerun finds the world as the card needs it)", premise=True),
           flags_check("kf", 3, "Katrana has her quest-giver and gossip flags", premise=True),
           E("rv unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Squire Rowe is alive and selected after the hop; otherwise cannot judge")]
    chk += aiinfo_checks("Squire Rowe") + [FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: Two's 6403 out, the lead's 6402 complete, Bolvar's and Katrana's flags read, the AI read on Squire Rowe (W2), GM off", acts, chk, control=True, timeout=200)

    # ---- Signal: P2, F1, F4, A1, A5
    a = [lua("return trtclr()", "the heard-line record is cleared")] + dialog("p1", ROWE, ROWE_GUID)
    a += choose(OPT_SIGNAL, "g", "the signal: the mark is the click") + [lua("trtG = GetTime() return 'rv clock g'"), lua("CloseGossip() return 'closed'")]
    a += arrival_watch("trtG", "f1")
    a += [heard("Yawww", "y", mx=90, c="the mark is Windsor's 8091 yawn at his arrival; unset when it never came")]
    a += pick_unit(WIND) + gpsd("a1", WP[0], 5, "Reginald Windsor at his arrival point wp0 (the C++ walks him there by the path finder, whose end lay 3.9 yd from wp0 on w2-20261121-184153)")
    c = option_clauses("p1", "P2") + [
        gpsd_check("f1", "F1: Rowe stands within 4 yd of (-9084.88, 419.23) at about g+11"),
        CH("seen 12580 ", "g", 10, 19, "F4: Windsor is created in g+11..g+18, seen from the stand", log="wire"), at_check("g", 10, 19, SUMMON, "F4: at the summon point (-9148.40, 371.32)"),
        gpsd_check("a1", "A1: Windsor stands within 5 yd of wp0 at his arrival"),
        greeting("g", A5_Q)]
    sig = Step("Signal", "Signal: the option, Rowe's run, the summon, Windsor's arrival and greeting (P2, F1, F4, A1, A5)", a, c, timeout=240)

    # ---- March: the hand-over (Q1, Q2), the gate scene (J1-J10), the walk (J11-J13, L1), up to Windsor waiting at wp18
    a = [heard("It is good to see you again", "gr", mx=30, c="the mark is the greeting 8090: Windsor is a quest giver from it on (a click before it finds no service)")]
    a += hop_to(WIND, "hw", "Reginald Windsor") + [click(WIND, "the first click on Windsor (a rows world has no Windsor: the run stops here, before the bot is touched; see the header)"), w(1.5),
                                                  lua("CloseQuest() CloseGossip() return 'closed'"), w(1)]
    a += [say(".gm on", "FALLBACK: GM for the bot's lines"), w(1),
          say(".bot summon Two", "FALLBACK: Two is brought to One beside Windsor at wp0"), w(5)] + pick_unit(WIND) + [
          say(".bot command Two talk", "FALLBACK: Two turns its complete 6402 in at One's selection, Windsor (its talk turns in a complete quest and accepts none), "
                                       "so 6403's previous quest is rewarded and the lead's party accept reaches Two"), w(4),
          say(".bot stay Two", "FALLBACK: Two holds at wp0 (a summon gives the bot its follow back when it lands; `.bot strategy +stay` alone does not hold it)"), w(2)]
    a += status_read("t1", Q_RV, "Two's 6402 after its turn-in at Windsor (recorded: the premise of the party accept)", who="Two")
    # No `+passive` on Two: the bots' PassiveMultiplier zeroes every action outside its short list, the party accept's "confirm quest" among them,
    # so a passive Two never answers the lead's accept of 6403 (w1/w2-20261122-031038: Two's 6403 NONE at the accept and at the credit)
    a += [say(".bot strategy +stay Two", "FALLBACK: Two stays at wp0, far from the keep at the credit (saved with the bot: the Restore takes it off)"), w(2)] + list(GM_OFF)
    a += [click(WIND, "the click on Windsor opens the quest frame again"), w(1.5)]
    a += turnin_acts(T_RV, "6402 (Windsor takes it)", mk="tin") + [w(1), click(WIND, "the reward closes the quest frame and the server offers nothing next (w2-20261121-184153, w2-20261121-185313: 6402 rewarded, 6403 never offered): the lead clicks Windsor again, whose gossip now lists 6403"), w(1.5), accept_act(T_MASK, "a", "6403 \"The Great Masquerade\""), lua("trtA = GetTime() return 'rv clock a'"), heard("On guard, friend", "j1h", mx=6, c="One stays at wp0 until Windsor's 8107 (a say, heard within 25 yd); the yells 8109 and 8119 carry to the stand")]
    a += [w(1.5)] + status_read("t2", Q_MASK, "Two's 6403 after the lead's accept (the party accept: the bot answers the confirmation on its next update; recorded)", who="Two")
    a += [say(MARCUS_HOP, "FALLBACK: the stand by Marcus's spawn, 16 yd from EM0 and 20 yd from wp1 (from wp0 the guards and the gate scene are about 110 yd away)"), w(2)]
    a += [hold_until("trtA", 55, c="a+55: Windsor has reached wp1 (tick 3 at about a+53.4)")]
    a += hop_to(WIND, "j6", "Reginald Windsor at wp1", at=WP[1], near=3)
    a += [hold_until("trtA", 175, c="a+175: Marcus is back at his spawn (J12, tick 29 at about a+160)")] + [say(MARCUS_HOP, "FALLBACK: the stand by Marcus's spawn"), w(4)]
    a += pick_unit(MARCUS) + gpsd("j12", MARCUS_SPAWN, 4, "General Marcus Jonathan at his spawn")
    leg = leg_at(250)
    a += [hold_until("trtA", 250, c="a+250: Windsor on the long road")] + hop_to(WIND, "j11", "Reginald Windsor on the road", line=leg, near=6)
    a += [lua("if UnitName('target') == %s then FollowUnit('target') return 'rv follow' end return 'rv follow none'" % q(WIND),
              "the lead walks with Windsor (a player's escort): the guards' salutes are says, heard within 25 yd")]
    a += [heard("Be brave, friends", "b", mx=200, c="the mark is 8207, tick 43: Windsor reaches wp18 about 8 s later"), clock("trtB", "Be brave, friends", "b")]
    a += lread("sal", "return trtsal()", "L1: the salutes heard (recorded count)")
    a += [hold_until("trtB", 12, c="8207+12: Windsor waits at wp18")] + hop_to(WIND, "j13", "Reginald Windsor at wp18", at=WP[18], near=4)
    c = [CH("On guard, friend", "a", 0, 4, "Q2 / J1: Windsor says 8107 in a+0..a+3"),
         CH("lifetime ago in Karazhan", "a", 3, 9, "J2: Windsor yells 8109 in a+4..a+8"),
         CH("Seize him! Seize the worthless criminal", "a", 8, 16, "J4: the zone yell 8119 in a+9..a+14"),
         E("seen 68 ", "wire", after="a+8", before="a+16", mn=6, per_unit=True, quote="J3: six City Guards (68) are created in a+9..a+14, seen from the stand by EM0"),
         gpsd_check("j6p", "J6: Windsor stands within 3 yd of wp1 at a+56"),
         gpsd_check("j12", "J12: Marcus is back within 4 yd of his spawn (-8953.95, 521.02) at a+175"),
         gpsd_check("j11p", "J11: Windsor is within 6 yd of his leg at a+250"),
         E("emote 66 by 68 ", "wire", any_=["emote 66 by 1756 ", "emote 66 by 1976 "], after="a+148", before="b", mn=1,
           quote="L1: at least one guard (68, 1756, 1976) salutes Windsor on the march, up to 8207: the emote, seen within the client's sight (the says carry 25 yd and "
                 "One stands by Marcus's spawn up to a+250, so the heard count under sal is only recorded)"),
         E("emote 66 by 68 ", "wire", any_=["emote 66 by 1756 ", "emote 66 by 1976 "], after="a+148", before="b", mn=0, max_per_unit=1,
           quote="L1: once per guard (the C++'s guid list): no guard salutes twice on the march"),
         CH("Be brave, friends", "a", 395, 435, "J13: Windsor says 8207 in a+395..a+430"),
         gpsd_check("j13p", "J13: Windsor stands within 4 yd of wp18 12 s after 8207")]
    for (t, snip, row) in J7:
        c.append(CH(snip, "a", t - 3, t + 5, "%s: in a+%d (window -3..+5 s; the march's ticks are timers of 5-10 s), heard from the stand or wp1" % (row, t)))
    march = Step("March", "March: the hand-over, the gate scene with Marcus's speeches, the guards' and Marcus's places, the walk with Windsor to wp18 (Q1, Q2, J1-J13, L1)", a, c, timeout=900)

    # ---- Keep: the word, the walk, the dialogue, the reveal, the fight, the end (Q5, K1-K13, B1, B3, B4, Z1-Z3)
    a = [click(WIND, "the click on Windsor opens his page"), w(1)] + lread("g_wd", "return trtgossip('wd')", "a record: Windsor's page", wait=0.5)
    a += choose(OPT_WORD, "w", "the word: the mark is the click") + [lua("trtW0 = GetTime() return 'rv clock w'"), lua("CloseGossip() return 'closed'")]
    a += [hold_until("trtW0", 60, c="w+60: the walk to the keep ends at about w+78")] + [say(KEEP, "FALLBACK: the hop to the keep, beside wp23 (Bolvar, Katrana and EM15 within 20 yd)"), w(3)]
    a += [heard(T_ANCHOR, "t", mx=70, c="the mark is 8210 (tick 50): Windsor reached the keep"), clock("trtT", T_ANCHOR, "t")]
    a += pick_unit(WIND) + gpsd("k2", WP[23], 3, "Reginald Windsor at wp23")
    a += pick_unit(BOLVAR) + npc_info("bg", "Bolvar's npc flags after 8210 (K3)") + pick_unit(KATRANA) + npc_info("kg", "Katrana's npc flags after 8210 (K3)")
    a += [hold_until("trtT", 16, c="t+16: Anduin ran to the safe hall from t+4.1")] + pick_unit(ANDUIN) + gpsd("k4", EM14, 4, "Anduin Wrynn at the safe hall EM14 (recorded)")
    a += [hold_until("trtT", 73.4, c="t+73.4: after 8238 (t+73.1), before the guards turn (8239, t+75.1)"),
          say(".gm on", "FALLBACK: One is unattackable before the guards turn (the fight is Bolvar's)"), w(1)]
    a += pick_unit(BOLVAR) + gpsd("k8", EM15, 3, "Highlord Bolvar Fordragon at EM15 (his run from t+67.1 ends at about t+73)")
    a += lread("el", "return trtelite()", "K9: the Onyxia's Elite Guard visits of the cycle (recorded)", wait=1.0)
    a += [heard(K_ANCHOR, "k", mx=40, c="the mark is 8246, the fight's start (K11)"), clock("trtK", K_ANCHOR, "k")]
    a += [hold_until("trtK", 7.5, c="k+7.5: tick 73's ForcedDespawn came at about k+6")]
    a += [until("local n = UnitName('target') if n == 'Lady Onyxia' or n == '%s' then return true end TargetByName('Lady Onyxia', true) "
                "if UnitName('target') ~= 'Lady Onyxia' then TargetByName('%s', true) end return false" % (esc(KATRANA), esc(KATRANA)), every=0.5, mx=6,
                c="FALLBACK: her unit selected under either name (a client that missed the entry's name keeps the old one)"), w(0.5)]
    a += npc_info("kd", "Onyxia's health on the server after the despawn (K12)")
    a += [hold_until("trtK", 10, c="k+10")] + pick_unit(BOLVAR) + lread("hp1", "return trthp(%s)" % q(BOLVAR), "B1: Bolvar's health at k+10 (recorded)")
    a += [hold_until("trtK", 20, c="k+20")] + pick_unit(BOLVAR) + lread("hp2", "return trthp(%s)" % q(BOLVAR), "B1: Bolvar's health at k+20 (recorded)")
    a += [hold_until("trtK", 22, c="k+22: the guards' death by `.die` (DECISIONS 1, B1 recorded)"), mark("kl")]
    a += [until("if (trtDie[%s] or 0) >= 9 then return true end trtkill() return false" % q(ELITE), every=1, mx=90, mk="d",
                c="FALLBACK: one poll picks a living Onyxia's Elite Guard, the next sends `.die` to it; the mark is the poll that counts the ninth death line")]
    a += [lua("trtD = trtDieT[%s] return 'rv clock d ' .. tostring(trtD)" % q(ELITE), "the clock d: the client's time of the ninth death line")]
    a += lread("dc", "return trtdies(%s)" % q(ELITE), "the dies-lines of the guards (the FALLBACK's recorded count)") + list(GM_OFF)
    a += [hold_until("trtD", 5.5, c="d+5.5")] + pick_unit(BOLVAR) + gpsd("b3", BOLVAR_END, 3, "Highlord Bolvar Fordragon at his end point")
    a += npc_info("z1", "Bolvar's npc flags after tick 76 (Z1)")
    a += [hold_until("trtD", 10, c="d+10: the credit came at about d+6")] + status_read("q3", Q_MASK, "6403 after the credit")
    a += status_read("t3", Q_MASK, "Two's 6403 after the credit (Two far at wp0)", who="Two")
    a += [heard("Reginald Windsor dies", "z", mx=30, c="the mark is Windsor's 8251 death emote"), clock("trtZ", "Reginald Windsor dies", "z")]
    a += pick_unit(WIND) + lread("wh", "return trthp(%s)" % q(WIND), "Z3: Windsor's health after the death emote")
    a += [hold_until("trtZ", 30, c="z+30: Bolvar (9.5 yd) and Anduin (67 yd) walked home from z")] + pick_unit(BOLVAR) + gpsd("z3", BOLVAR_SPAWN, 3, "Highlord Bolvar Fordragon back at his spawn")
    a += pick_unit(ANDUIN) + gpsd("z3a", ANDUIN_SPAWN, 3, "Anduin Wrynn back at his spawn")
    c = [E("rv wd options=1 ", "lua", after="g_wd", before="g_wde", mn=1, quote="Q5: Windsor's page has one option"),
         E(OPT_WORD, "lua", after="g_wd", before="g_wde", mn=1, quote="Q5: the option \"I am ready, as are my forces. Let us end this masquerade!\""),
         CH("Onward!", "w", 0, 3, "K1: Windsor says 8208 in w..w+2"),
         gpsd_check("k2", "K2: Windsor stands within 3 yd of wp23 (-8446.39, 339.60) when 8210 is said"),
         CH(T_ANCHOR, "w", 70, 140, "K3: Windsor says 8210 (the keep's first line; tick 50, about 78 s after the word)"),
         flags_check("bg", 0, "K3: Bolvar's quest-giver and gossip flags are removed (`.npc info`: npcFlags 0) after 8210"),
         flags_check("kg", 0, "K3: and Katrana's (`.npc info`: npcFlags 0)")]
    for (off, snip, row, lg) in KEEP_LINES:
        alt = [snip.replace("spell ", "start ", 1)] if snip.startswith("spell ") else None
        c.append(AN(snip, T_ANCHOR, off - 1.5, off + 2.5, "%s: at 8210+%g (window -1.5..+2.5 s)" % (row, off), "w", log=lg, any_=alt))
    c.append(AN("spell 20465 by 12756", "Guards, come to your lord's aid!", 0, 6, "K10: Onyxia casts 20465 (the feign death) on Windsor between 8239 and 8247 (ticks 69-70; the cast start or its go on the wire)",
                "w", log="wire", any_=["start 20465 by 12756"]))
    c += [AN("hp+ 12756 ", T_ANCHOR, 62, 68, "K7: Katrana becomes 12756 at tick 63, about 8210+64: the wire's health and scale lines of the new entry on her guid "
             "(read on the wire, not by name: the client keeps the name it cached, so `TargetByName(\"Lady Onyxia\")` never matches; w2-20261122-002114 00:34:01.395)",
             "w", log="wire", any_=["scale 12756 "]),
          gpsd_check("k8", "K8: Bolvar stands within 3 yd of EM15 (-8449.01, 337.69) after his run"),
          AN("You have failed him, mortalsss", K_ANCHOR, 3.5, 8, "K12: Onyxia yells 8248 at 8246+5", "w"),
          E("Entry: 12756.", "chat", after="kd", before="kde", mn=1, premise=True, quote="K12: the `.npc info` at k+7.5 read Onyxia's unit (its first line names the entry it was created with, 1749; its `Entry:` line the current one, w2-20261121-202532)"),
          E("(max): 954990. (current): 0.", "chat", after="kd", before="kde", mn=1,
            quote="K12: and Onyxia is despawned (ForcedDespawn, health 0 on the server) by 8246+7.5; read on the server because One is a GM here and a GM keeps a despawned unit in sight (no `gone`)"),
          AN("medallion shatters", K_ANCHOR, 19, 25, "K13: Bolvar's medallion shatters (8266) at 8246+21", "w"),
          E("rv elite visits=", "lua", after="el", before="ele", mn=1, premise=True, quote="K9 (recorded, RV-C1 on a rows world): the cycle's visits of Onyxia's Elite Guards came"),
          E("rv hp ", "lua", after="hp1", before="hp1e", mn=1, premise=True, quote="B1 (recorded): Bolvar's health at k+10 came"),
          E("rv dies %s=9 end" % ELITE, "lua", after="dc", before="dce", mn=1, quote="B1 / K11: nine \"Onyxia's Elite Guard dies.\" lines (the guards fought and were killed by `.die`)"),
          E("hp+ 1749 ", "wire", any_=["seen 1749 "], after="kl", before="d+9", mn=1,
            quote="B4: Katrana (1749) is back from the kills to d+8 (Bolvar's evade row 174803); the GM client still holds the despawned unit, so the respawn comes on the same guid as her health back under 1749 (a create where she had left sight)"),
          gpsd_check("b3", "B3: Bolvar stands within 3 yd of his end point (-8447.39, 335.35) at about d+6"),
          CH(Z_ANCHOR, "d", 3, 9, "Z1 8249: Bolvar speaks at about d+5 (tick 76)"),
          flags_check("z1", 3, "Z1 (item 1, FIXED: tick 76 gives Bolvar both flags back from the template): npcFlags 3 after 8249; today the quest-giver flag only, npcFlags 2 (red on a C++ world until the fix)"),
          AN("the medallion... use", Z_ANCHOR, 0.5, 2.5, "Z1 / Z2 8250: Windsor's last words 1 s after 8249 (tick 77, with the credit)", "w"),
          status_check("q3", Q_MASK, "COMPLETE", "Z2: the lead's 6403 is complete after the credit"),
          status_check("t3", Q_MASK, "INCOMPLETE", "Z2 (item 9, FIXED: the credit only within the group reward distance): Two, far at wp0, keeps 6403 incomplete; today it is credited "
                       "(red on a C++ world until the fix); not applicable when Two never held 6403", when=["Quest ID: %d - [INCOMPLETE]" % Q_MASK, "Quest ID: %d - [COMPLETE]" % Q_MASK]),
          AN("Reginald Windsor dies.", Z_ANCHOR, 8, 11, "Z3 8251: Windsor dies (the emote and spell 5) 9 s after 8249 (tick 78)", "w"),
          E("rv hp Reginald Windsor 0/", "lua", after="wh", before="whe", mn=1, quote="Z3: Windsor's health is 0 after the emote"),
          gpsd_check("z3", "Z3: Bolvar stands within 3 yd of his spawn (-8439.98, 329.39) at z+30"),
          gpsd_check("z3a", "Z3: Anduin stands within 3 yd of his spawn (-8439.71, 331.02) at z+30")]
    keep = Step("Keep", "Keep: the word, the walk, 8210, Bolvar's flags, the dialogue, Onyxia's form, the guards' fight, the death and the credit (Q5, K1-K13, B1, B3, B4, Z1-Z3)", a, c, timeout=1000)

    # ---- Turn-in: Q4, Z1
    a = [lua("CloseGossip() return 'closed'"), w(1)] + hop_to(BOLVAR, "hb", "Highlord Bolvar Fordragon") + [click(BOLVAR, "the click on Bolvar opens his page or the quest frame (6403)"), w(1.5)]
    a += lread("bf2", "return trtframes('bf2')", "Z1: the frames the click opened (recorded)")
    a += turnin_acts(T_MASK, "6403 (Bolvar)", mk="tin2") + status_read("q4", Q_MASK, "6403 after the turn-in") + status_read("q5", Q_NEXT, "6501 after the turn-in")
    c = [E("frames=", "lua", after="bf2", before="bf2e", mn=1, premise=True, quote="Z1: the click opened a frame (recorded)"),
         status_check("q4", Q_MASK, "COMPLETE", "Q4: 6403 is rewarded after the turn-in at Bolvar (`[COMPLETE] - Rewarded: Yes`)", rewarded="Yes"),
         status_check("q5", Q_NEXT, "NONE", "Q4: 6501 is offered, not taken")]
    turn = Step("Turn-in", "Turn-in: the quest frame at Bolvar, 6403 handed in, 6501 left untaken (Q4, Z1)", a, c, timeout=200)

    # ---- Rowe: P4 on the text of npc_text 9066 (broadcast 14390)
    a = [say(GATE, "FALLBACK: the hop to the gate"), w(8)] + dialog("p9", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    c = [E("rv p9 options=0 ", "lua", after="g_p9", before="g_p9e", mn=1, quote="P4: after the quest Rowe offers no option (6403 complete)"),
         E("The tale of your deeds will be told throughout the ages", "lua", after="g_p9", before="g_p9e", mn=1,
           quote="P4 (DECISIONS 2): the page is text 9066, broadcast 14390 \"Hail, champion. The tale of your deeds will be told throughout the ages. ...\" (red on every world until the rows ship it)")]
    rowe = Step("Rowe", "Rowe: his page after the quest, on the text of npc_text 9066 (P4)", a, c, timeout=120)

    # ---- Reset: Z4, the guards' respawn, Bolvar's gossip back
    a = [SELF, w(0.5), say(".quest remove %d" % Q_MASK, "FALLBACK: 6403 out of the log"), w(1), NO_TARGET, w(0.5)]
    a += dialog("z4", ROWE, ROWE_GUID) + [lua("CloseGossip() return 'closed'"), w(1)]
    a += [say(THRONE, "FALLBACK: the hop to the throne room"), w(8), mark("rsp"), say(".respawn", "FALLBACK: the dead guards come back as Royal Guards at their spawns"), w(5), mark("rspe")]
    a += pick_unit(BOLVAR) + die_if(BOLVAR, "bd", "Bolvar is killed so his respawn gives back his flags (today's tick 76 leaves him without gossip, item 1)") + [w(2), say(".respawn", "FALLBACK: Bolvar comes back at his spawn"), w(4), mark("rsb")]
    a += hop_to(BOLVAR, "hb2", "Highlord Bolvar Fordragon") + [click(BOLVAR, "the click on Bolvar opens his gossip again"), w(1)] + lread("g_bz", "return trtgossip('bz')", "Z4: Bolvar's page after the respawn", wait=0.5)
    c = option_clauses("z4", "Z4 (PokeRowe at the death; the corpse does not hold Rowe)") + [
        E(at_texts(*KATRANA_SPAWN)[0], "wire", any_=at_texts(*KATRANA_SPAWN)[1:], after="g_z4e", before="rsp", mn=1,
          quote="B4: Katrana stands at her spawn (-8437.96, 331.03): her create when One comes back to the throne room from the gate"),
        E("hp+ 1756 ", "wire", any_=["seen 1756 "], after="rsp", before="rsb", mn=9, per_unit=True,
          quote="Z4: the nine guards come back as Royal Guards (1756): One saw their corpses on the hop back, so each respawn comes on its guid as health back under 1756 (a create where one had left sight); "
                "the area `.respawn` brought seven on w2, the last two came with Bolvar's respawn"),
        E("rv bz options=", "lua", after="g_bz", before="g_bze", mn=1, quote="Z4: Bolvar's gossip opens again (his flags whole)")]
    reset = Step("Reset", "Reset: Rowe's option back, the nine guards respawned, Bolvar's gossip back (Z4)", a, c, timeout=240)

    # ---- Restore
    a = [lua("CloseGossip() CloseQuest() return 'closed'", "Restore: the dialogs are closed"), w(1), SELF, w(0.5)]
    for qid in (Q_MASK, Q_RV, Q_NEXT):
        a += [say(".quest remove %d" % qid, "FALLBACK, Restore: %d out of the lead's log" % qid), w(1)]
    a += [NO_TARGET, w(0.5), say(".gm on", "FALLBACK, Restore: GM for the bot's cleanup"), w(1), say(GATE, "FALLBACK, Restore: back at the gate"), w(8),
          say(".bot summon Two", "FALLBACK, Restore: Two beside One"), w(4)]
    for qid in (Q_RV, Q_MASK, Q_NEXT):
        a += [say(".quest remove %d Two" % qid, "FALLBACK, Restore: Two's %d out of its log" % qid), w(1)]
    a += status_read("rt", Q_MASK, "Two's 6403 removed", who="Two")
    a += [say(".bot strategy -passive Two", "FALLBACK, Restore: Two acts again"), w(1), say(".bot strategy -stay Two", "FALLBACK, Restore: Two follows again"), w(1),
          lua("UninviteByName('Two') return 'two kicked'", "FALLBACK, Restore: Two leaves the group"), w(2), say(".bot remove Two", "FALLBACK, Restore: the bot logs out"), w(2)]
    a += list(GM_OFF) + [w(2)] + status_read("rq", Q_MASK, "6403 removed") + status_read("rr", Q_RV, "6402 removed") + status_read("rs", Q_NEXT, "6501 removed")
    c = [status_check("rt", Q_MASK, "NONE", "Restore: Two's 6403 is out of its log"), status_check("rq", Q_MASK, "NONE", "Restore: 6403 is out of the lead's log"),
         status_check("rr", Q_RV, "NONE", "Restore: 6402 is out of the lead's log"), status_check("rs", Q_NEXT, "NONE", "Restore: 6501 is out of the lead's log")]
    rest = Step("Restore", "Restore: the quests out of both logs, Two out of the group and the bot gone; Windsor's corpse unsummons itself 7 min after his death", a, c, timeout=240)

    steps = finish(setup, [sig, ride_step(), march, keep, turn, rowe, reset, rest])
    rows = ["Ride", "Keep"]
    add("rv-masquerade", "Stormwind Rendezvous: the full escort, the march through Stormwind, the keep scene, the fight, Windsor's death and the credit (W2, P2, P4, F1, F4, A1, A5, Q1, Q2, Q4, Q5, J1-J13, L1, K1-K13, B1, B3, B4, Z1-Z4)",
        steps, 1250, SETUP_WHY, {k: (rows if k in ("i3", "w1") else ["Ride"]) for k in ALL5},
        ["Lead faction: One (Alliance content); the second seat is the bot Two (the group credit). Not with rv-signal (Rowe and Windsor are unique), sc-katrana (Bolvar's and Katrana's flags). "
         "KNOWN FAILS: on every world the P4 page text (npc_text 9066 is not in the world until the rows package ships it: DECISIONS 2); on a C++ world A5 (item 7), Z1's flags (item 1) and "
         "Z2's far seat (item 9) are judged as fixed by the module fix; Ride is an `expect_fail` on every world (the ride's end under the pavement, see its quote) and Keep on i3 / w1 (the elite guards' AI: RV-C1), "
         "the rows update 20261118970000 gives the rest (Signal, March, Turn-in, Rowe, Reset). "
         "Measures W2, P2, P4, F1, F4, A1, A5, Q1, Q2, Q4, Q5, J1-J13, L1, K1-K13, B1, B3, B4, Z1-Z4 (SHEET 5.1: Setup; Signal; March = Accept + Gate + Walk; Keep = Word + Keep + Reveal + Fight + End, "
         "a window cannot cross a step end; Turn-in; Rowe; Reset = the Z4 reads and the respawns; Restore). The enrage (K9's AI) is never read. "
         "WHAT THE CARD LEAVES: Windsor's corpse (it unsummons itself 7 min after his death; PokeRowe freed Rowe at the death, so a rerun is not blocked by it), "
         "Onyxia's guards killed by `.die` and respawned by the Reset as Royal Guards, Bolvar killed and respawned by the Reset, the lead's Stormwind reputation from 6402 and 6403 "
         "(a reward, not taken back: a rerun needs none); the lead's quests, Two's quest, Two's strategies and its group seat are taken back by the Restore. About 21 min.",
         SPEC_NOTES], [4322], [Q_RV, Q_MASK, Q_NEXT], party="Two")


def render(c):
    two = c.party == "Two"
    L = []
    L.append("# GENERATED by test-cases/Stormwind-Rendezvous/rv_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Stormwind-Rendezvous/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-event-stormwind-rendezvous loaded. Rows run: i3 / w1, the world with the module not loaded (the rows package rv-rows is not written yet).")
    L.append("# Plays like a player: the clicks, the option, the accept and the turn-ins; GM only for the setup (`.gm`, `.go` to the place, the quest lines, the guards' `.die`) and the reads")
    L.append("# (`.npc aiinfo`, `.npc info`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if two:
        L.append('companion = [{ name = "Two", role = "dps" }]   # the bot of the party, the second seat of the group credit')
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = "the city is friendly ground; the only fight is the elite guards the module makes in the keep, killed by `.die`; nothing is cleared"')
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-event-stormwind-rendezvous"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "rv-masquerade" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "rv"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stormwind-Rendezvous"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in ["modules/mod-event-stormwind-rendezvous/", "sql:world.creature_template:17804,12580,12581,1748,1749,12756,12739",
               "sql:world.quest_template:6402,6403", "sql:world.npc_text:9063,9064,9065,9066", "sql:world.creature_ai_events:174803"]:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Stormwind-Rendezvous"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-stormwind-rendezvous/", "core:sql/database_updates/world/20261118970000_world.sql", "trt:crates/trt/"]:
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
    if c.rewarded or c.absent:
        L.append("[setup]")
        L.append("quests_rewarded = %s" % tv(c.rewarded))
        L.append("quests_absent = %s" % tv(c.absent))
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
    card_signal()
    card_masquerade()
    for c in CARDS:
        put(os.path.join(HERE, c.cid, "card.toml"), render(c))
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
