import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Arathi-Highlands/ah_cards.py"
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


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "new_only", "log", "anchor_on", "anchor_log", "after",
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


def FERR(after, quote="a console error while the card plays", new_only=False):
    d = {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}
    if new_only:
        d["new_only"] = True
    return ordered(d)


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


# ==== Arathi Highlands pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "ah_floor.tsv"), "test-cases/Arathi-Highlands/ah_cards.py", check=CHECK_ONLY)

# the subjects: name, entry, spawn guid, spawn (`cre`), quest, quest title
PHIZ, PHIZ_E, PHIZ_G, PHIZ_AT = "Professor Phizzlethorpe", 2768, 11348, (-2066.46, -2085.97, 9.08)
DRAX, DRAX_G = "Doctor Draxlegauge", 11221
SHAKES, SHAKES_E, SHAKES_G, SHAKES_AT = "Shakes O'Breen", 2610, 11311, (-2086.35, -2028.79, 3.19)
KIN, KIN_E, KIN_G, KIN_AT = "Kinelory", 2713, 14653, (-1427.4, -3035.18, 32.27)
QUAE, QUAE_G = "Quae", 14650
JORELL, JORELL_E = "Apothecary Jorell", 2733
SURGE, SURGE_E, RAIDER, RAIDER_E, SORC, SORC_E = "Vengeful Surge", 2776, "Daggerspine Raider", 2595, "Daggerspine Sorceress", 2596
Q_ST, QT_ST = 665, "Sunken Treasure"
Q_DB, QT_DB = 667, "Death From Below"
Q_NP, QT_NP = 660, "Hints of a New Plague?"

# the run-away legs, found on the extracted maps (vmapfloor, a 3 yd flood over the walkable ground, then simplified to straight legs that pass a 1.5 yd
# floor check along the whole line): the SHEET's candidates are seabed or mountain
PHIZ_AWAY = [(-2138.5, -1984.0)]  # one straight leg from his spawn, 125 yd: the walk's own point, z 9.7
# his dock, then south along the track the lead walked north in w1-20261114-180425 (the straight leg south off the dock stalled at (-2085.5, -2049.6) in
# both round-1 runs, the same line north was walked), to the spot he stood on there for 7 s (z 22.0); (-2071.3, -2142.8, 25.6) was a steep rock he slid off
SHAKES_AWAY = [(-2086.3, -2031.8), (-2086.1, -2048.9), (-2085.5, -2056.0), (-2079.6, -2121.0), (-2077.3, -2136.8), (-2071.0, -2141.4)]
KIN_AWAY = [(-1398.0, -3022.0), (-1383.4, -2923.2)]  # 32 yd east of her camp, then 100 yd north over open ground, 40 yd and more from the grunt at (-1433, -2976)
FB_PHIZ_AWAY = FLOOR.go(0, PHIZ_AWAY[-1][0], PHIZ_AWAY[-1][1], 9.7, "away: 125 yd north-west of Phizzlethorpe's spawn on the beach")
FB_SHAKES_AWAY = FLOOR.go(0, SHAKES_AWAY[-1][0], SHAKES_AWAY[-1][1], 22.0, "away: 114 yd south of Shakes on the ground behind the beach")
FB_KIN_AWAY = FLOOR.go(0, KIN_AWAY[-1][0], KIN_AWAY[-1][1], 38.6, "away: 121 yd north-east of Kinelory's camp on open ground")
FB_PHIZ_HOME = FLOOR.go(0, PHIZ_AT[0], PHIZ_AT[1], 9.1, "home: Phizzlethorpe's spawn")
FB_SHAKES_HOME = FLOOR.go(0, SHAKES_AWAY[0][0], SHAKES_AWAY[0][1], 3.3, "home: the dock by Shakes")
FB_KIN_HOME = FLOOR.go(0, KIN_AT[0], KIN_AT[1], 32.3, "home: Quae's and Kinelory's camp")
for (a, b, lo, hi) in [(PHIZ_AWAY[-1], PHIZ_AT, 110, 140), (SHAKES_AWAY[-1], SHAKES_AT, 105, 145), (KIN_AWAY[-1], KIN_AT, 110, 140)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)
AWAY_MIN = 105  # yd: a walk that left the lead nearer than this to the subject's spawn is finished by the fallback
LOST_MAX = 145  # yd: Shakes's own check is at 150, so the away spot stays inside it

CLS_PHIZ = ("npc_professor_phizzlethorpeAI", ["AggressorAI", "CreatureEventAI"])
CLS_SHAKES = ("npc_shakes_o_breenAI", ["AggressorAI", "CreatureEventAI"])
CLS_KIN = ("npc_kineloryAI", ["CreatureEventAI", "AggressorAI"])

TXT = {  # the monster-say / emote / yell record: pattern (plain find) per broadcast text, keyed by the text id (-10002xx / -10009xx) or a name
    "264": "Follow me to the cave", "265": "discovered this cave", "266": "drawing energy", "267": "tinkering with the goggles",
    "268": "Get these things off me", "269": "Almost done", "270": "I have harnessed", "271": "Glad to be back", "272": "glowing goggles",
    "273": "further instructions", "battle": "All hands to battle stations", "naga": "plundered our treasures", "hold": "just hold them now",
    "948": "get this started", "949": "on our paws", "950": "stop me from getting back to Quae", "951": "find a use for your body",
    "952": "Watch my rear", "953": "rummaging", "954": "think", "955": "quick quick", "956": "We made it", "957": "hands her pack",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_AH = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtTyp = {} trtDc = {} trtDT = 0 trtTW = {} trtQT = nil trtEN = nil "
    # the record: monster says (the time of the first hearing, the count, the speaker, the event: say / emote / yell), the `.gps` parse, the quest log's
    # events (the times 'our' quest read failed and complete), the hostile deaths by name
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if trtQT then local d = trtqx(trtQT) "
    "if d == -1 and not trtQF then trtQF = GetTime() end if d == 1 and not trtQC then trtQC = GetTime() end end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.-) dies') "
    "if nm then trtDc[nm] = (trtDc[nm] or 0) + 1 trtDT = trtDT + 1 trtDL = GetTime() end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) trtTyp[k] = event end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtTyp = {} trtDc = {} trtDT = 0 trtTW = {} trtQF = nil trtQC = nil return 'watch' end "
    # (a death is the combat log's "X dies." only: a kill of the lead's also prints "You have slain X!", and in w1-20261114-175717 and i2-20261114-181135 the two
    # lines of each kill counted twice, so the surge fight ended after one surge and the naga count reached 8 before wave 2)
    # a time against a base: 'ah <g>=ok dt=..' when t - b lies in lo..hi, 'off' when not, 'none' when the event never came
    "function trtat(g, t, b, lo, hi) if not t then return 'ah ' .. g .. '=none' end if not b then return 'ah ' .. g .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'ah ' .. g .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'ah ' .. g .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtsayat(k, b, lo, hi) return trtat('say' .. k, trtSay[k], b, lo, hi) end "
    "function trtha(k) return 'ah has' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    "function trttyp(k) return 'ah typ' .. k .. '=' .. tostring(trtTyp[k]) .. ' spk=' .. tostring(trtSpk[k]) end "
    "function trtel(b) if b then return GetTime() - b end return 0 end "
    "function trtn(k) return 'ah n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    "function trtdead(n) return 'ah dead ' .. n .. '=' .. tostring(trtDc[n] or 0) end "
    # the naga dead so far (the death events by name)
    "function trtng() return (trtDc['Daggerspine Raider'] or 0) + (trtDc['Daggerspine Sorceress'] or 0) end "
    # the click's reach: the client's quest-giver cursor needs 5.56 yd, closer than any CheckInteractDistance range, so the lead follows the unit `n` on
    # for `k` ticks inside 9.9 yd (follow arrives at 3 yd), then he is in reach
    "function trtfdn(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    "function trtnear(n, k) if trtfdn(n, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= k end "
    # a quest by its title: isComplete (nil open, 1 complete, -1 failed)
    "function trtqx(t) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) if ti == t then return d end end return nil end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'ah q=complete' elseif d == -1 then return 'ah q=failed' end return 'ah q=open' end end return 'ah q=absent' end "
    # a unit as the lead sees it: the selected unit is the name, alive, (near: within 11 yd), in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'ah unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'ah unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'ah unit=far' end "
    "return 'ah unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'ah dlg=' .. tostring(t) end "
    # the accept / turn-in / abandon by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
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
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'ah abandon=yes' end end return 'ah abandon=none' end "
    # the player's auto-attack state: AttackTarget() toggles the swing, so trtswing() starts it only when it is off; trtreach() starts it only once the target
    # has stood within 9.9 yd (CheckInteractDistance 3) for a second, the follow or the melee hold walking the lead the last yards in
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtreach() if CheckInteractDistance('target', 3) then trtIR = trtIR or GetTime() if GetTime() - trtIR >= 1 then trtswing() end else trtIR = nil end end "
    # the escort (trtEN) as his player follows him: selected, alive, followed (a tick; false = go on). With df the tick also defends him as the escort's
    # player does: when the escort fights, the lead takes the escort's target (its name is recorded in trtTW), follows it and swings once in reach, until it
    # is dead (UnitHealth <= 0), then follows the escort again
    # ns: the defence selects, follows and faces but starts no swing (an escort that runs drags its attacker round the lead, and a swing started between
    # two turns was refused "facing": ah-new-plague w2-20261116-153512 15:39:41, i3-20261116-153648 15:40:36); fb: after fb s of one defence a named
    # FALLBACK `.damage 5000` on that foe alone ends it once (the lab character's damage is about 45 a second, a Hammerfall Grunt has 1476); a single-target
    # blow and never an AoE, so no unit the card observes is hit by a blow meant for another (an AoE killed Jorell beside his house on rows, w1 2026-11-16);
    # the names in trtSpare (a set, nil = none) never take it: the card fights them as steps of their own
    "function trtkm(df, ns, fb) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "if fb and not trtKA and GetTime() - trtDS > fb and not (trtSpare and trtSpare[UnitName('target')]) then trtKA = true SendChatMessage('.damage 5000', 'SAY') end "
    "if not ns then trtreach() end FollowUnit('target') return false end trtDf = nil end "
    "if UnitName('target') ~= trtEN then TargetByName(trtEN, true) return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 then "
    "local n = UnitName('target') trtTW[n] = trtTW[n] or GetTime() trtDf = true trtIR = nil trtDS = GetTime() trtKA = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end "
    "TargetByName(trtEN, true) end FollowUnit('target') return false end "
    # one tick of a fight: a hostile of the names as the target (picked by name, else the nearest enemy; no names = any hostile), the swing started once in
    # reach (trtreach); a pick that is none of them is let go; true when none has been left for trtNeed ticks (default 4). With trtFR set, a pick counts
    # only within that CheckInteractDistance range (4: 30 yd), so the lead waits where he stands for foes that come to him
    "function trtft(names) local function ok() local n = UnitName('target') if not (UnitExists('target') and n and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0) then return false end if trtFR and not CheckInteractDistance('target', trtFR) then return false end "
    "if table.getn(names) == 0 then return true end "
    "for _, m in ipairs(names) do if n == m then return true end end return false end "
    "if not ok() then trtIR = nil for _, n in ipairs(names) do TargetByName(n, true) if ok() then break end end end if not ok() then TargetNearestEnemy() end "
    "if ok() then trtNone = 0 trtNone1 = nil trtreach() return false end "
    "ClearTarget() trtNone = (trtNone or 0) + 1 if trtNone == 1 then trtNone1 = GetTime() end return trtNone >= (trtNeed or 4) end "
    # a scan for a unit by name without keeping the pick: the nearest enemy is the name, alive; else the escort is selected again (the follow goes on)
    "function trtscan(n) TargetNearestEnemy() local r = (UnitName('target') == n and UnitHealth('target') > 0) "
    "if not r and trtEN then TargetByName(trtEN, true) end return r end "
    # the guard of an escort the lead's fight cannot hold: the combat log's hits on the escort `en` (melee and spells, "... <en> for N") are summed, and at `lim`
    # (30 % of its health) a FALLBACK `.damage 8000` hits the selected foe `foe`, at most once in 3 s, and only when that foe has been the selection for two ticks
    # (the server's selection lags the client's by a tick). A `.damage` and not an `.aoedamage`: the escort's faction may make it a valid target of the AoE
    # (i2-20261114-180443: two surges killed Phizzlethorpe 40 s into the fight while the lead killed one). trtGK counts the blows (recorded)
    "function trtgd(en, lim, foe) if not trtGF then trtGF = CreateFrame('Frame') trtGF:RegisterEvent('CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS') "
    "trtGF:RegisterEvent('CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE') trtGF:SetScript('OnEvent', function() local m = tostring(arg1) "
    "if trtGN and string.find(m, trtGN .. ' for ', 1, true) then local _, _, d = string.find(m, ' for (%d+)') trtGH = (trtGH or 0) + (tonumber(d) or 0) end end) end "
    "trtGN = en if UnitExists('target') and UnitName('target') == foe and UnitHealth('target') > 0 then trtGS = (trtGS or 0) + 1 else trtGS = 0 end "
    "if (trtGH or 0) >= lim and trtGS >= 2 and GetTime() - (trtGT or 0) >= 3 then trtGH = 0 trtGT = GetTime() trtGK = (trtGK or 0) + 1 "
    "SendChatMessage('.damage 8000', 'SAY') end end "
    "trtNone = 0 trtNone1 = nil trtNeed = 4 trtFR = nil return 'ah helpers'")

GM_OFF = [say(".gm off", "the lead is a player again: the accept, the walks, the fights and the turn-ins are a player's"), w(1),
          say(".gm visible on", "the lead is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.quest status` / `.gps` take the server's selection, himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
MELEE_ON = A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach")
MELEE_OFF = A({"melee": False}, "the lead lets the melee go and stops swinging")


def hold_until(var, secs, every=0.5, mx_extra=12, mk=None):
    """Hold the step until `secs` seconds after the stamp `var` (a stamp that was never set holds the step for mx_extra only: the read is then `none`)."""
    return until("return trtel(%s) >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def walk(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def here(tag, x, y, z, near, why):
    """The lead's own place after a hop or a walk: the `.gps` reads the selection, so he selects himself first. 'ah <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'ah %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'ah %s ok ' .. t end return 'ah %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("ah %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def unit_at(tag, x, y, near, why):
    """The selected unit's own place by `.gps` (the unit is the selection): 'ah <tag> ok' when within `near` yd (2D) of the point."""
    return [lua("trtGX = nil trtGY = nil return 'gps read'", "the unit's own place: the `.gps` reads the selection, the unit"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the selected unit's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'ah %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %g then return 'ah %s ok d=' .. string.format('%%.1f', d) end return 'ah %s off d=' .. string.format('%%.1f', d)"
                % (tag, x, y, near, tag, tag), why), w(1), mark(tag + "e")]


def status_read(tag, qid, what):
    """The server's own quest state: the lead selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `ah:458-479`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def unit_premise(tag, name, why, near=False):
    return E("ah unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of the lead" if near else "", why))


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The lead selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the lead himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def from_point(tag, x, y, why):
    """The lead's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'ah %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'ah %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring the lead there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'ah %s=fallback' end return 'ah %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def blow_fallback(cond, name, tag, why, dmg=8000):
    """FALLBACK, recorded: a unit the card observes, left standing when cond holds, takes one single-target `.damage` as the player: picked by name first and
    struck a second later (the server's selection lags the client's by a tick), so no other unit near it is hit (no AoE beside a unit a step observes)"""
    return [lua("trtBF = nil if %s then TargetByName('%s', true) trtBF = true return 'ah %s=pick' end return 'ah %s=none'" % (cond, name, tag, tag),
                "FALLBACK, recorded: pick %s for one blow (%s)" % (name, why)), w(1),
            lua("if trtBF and UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.damage %d', 'SAY') return 'ah %s=fallback' end return 'ah %s=none'"
                % (name, dmg, tag, tag), "FALLBACK, recorded: %s" % why), w(3)]


def aoe_fallback(cond, radius, tag, why, gm=True):
    """FALLBACK after an ambush's windows: a defended escort's foes left standing (the lead's fight did not finish them) die to `.aoedamage`; recorded.
    With gm, under GM and then the player again (Shakes was no target of it: i2-20261114-181135, w1-20261114-180124). Without, the player's
    valid targets only: under GM the lead is neutral to every unit, so a friendly escort is a valid target too (i2-20261114-182700: `melee by player on 2713 8000`
    killed Kinelory)."""
    if not gm:
        return [lua("if %s then SendChatMessage('.aoedamage 8000 %d', 'SAY') return 'ah %s=fallback' end return 'ah %s=none'" % (cond, radius, tag, tag),
                    "FALLBACK, recorded: %s" % why), w(4)]
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('.aoedamage 8000 %d', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'ah %s=fallback' end return 'ah %s=none'" % (cond, radius, tag, tag), "FALLBACK, recorded: %s" % why),
            w(4)]


def damage_fallback(foe, need, tag, why):
    """FALLBACK after an ambush's windows when the escort is a valid AoE target: while fewer than `need` of `foe` have died, the nearest enemy is selected and,
    a living `foe` selected for two ticks, `.damage 8000` hits it (the server's selection lags a tick); at most 20 s; recorded by count."""
    return [lua("trtXN = 0 trtXS = 0 return 'ah %s armed'" % tag, "the fallback's count starts clean"),
            until("if (trtDc['%s'] or 0) >= %d then return true end if UnitExists('target') and UnitName('target') == '%s' and UnitHealth('target') > 0 then "
                  "trtXS = trtXS + 1 if trtXS >= 2 then SendChatMessage('.damage 8000', 'SAY') trtXN = trtXN + 1 trtXS = 0 end else trtXS = 0 TargetNearestEnemy() end "
                  "return false" % (esc(foe), need, esc(foe)), every=1, mx=20, c="FALLBACK: %s" % why),
            lua("return 'ah %s=' .. (trtXN > 0 and ('fallback n=' .. trtXN) or 'none')" % tag, "FALLBACK, recorded: the blows the fallback struck"), w(1)]


def respawn_fallback(name, why):
    """The subject is selected by name; one that is not there or dead (an earlier card's kill, or Shakes gone for 400 s) is brought back once by
    `.respawn` (recorded): it acts on the server's selection, and with none it respawns what the lead sees."""
    return [lua("TargetByName('%s', true) return 'ah pre'" % esc(name), "the subject by name (a frame late)"), w(0.5),
            lua("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then ClearTarget() SendChatMessage('.respawn', 'SAY') return 'ah respawn=fallback' end "
                "return 'ah respawn=none'" % esc(name), "FALLBACK, setup: %s; recorded" % why), w(3)]


def MOVE(entry):
    return "move %d " % entry


def ALIVE(entry, name, after, before, why):
    """The escort's premise: it did not die in the window (a dead escort fails the quest and ends the walk)."""
    return F("hp- %d 0/" % entry, "wire", after=after, before=before, premise=True,
             quote="%s is alive: no wire `hp- %d 0/` from the mark to the window's end (%s); otherwise the escort is over and the step cannot be judged" % (name, entry, why))


def PREM_SAY(tag, k, who, text):
    return E("ah has%s=yes" % k, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-arathi-highlands loaded: the escort AIs of Professor Phizzlethorpe, Shakes O'Breen and "
    "Kinelory and their quest-accept hooks, `ah:458-479`) and on a rows world (rows run: i3 / w1, the module not loaded: the rows update 20261114220000, SHEET 8.2 R1, and its delta 20261115050000, both in `depends` and applied on every lab world, "
    "give the three units their escorts by quest start scripts, EventAI and map events, so no step carries `expect_fail` and every judged step is expected "
    "green on both modes). The world picks the mode; the card neither cleans nor switches it, and the Setup records the unit's AI class as the world proof (W2). "
    "Quote keys: ah = modules/mod-zone-arathi-highlands/src/arathi_highlands.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, cre = sql/base/tw_world_creature.sql, swp = sql/base/tw_world_script_waypoint.sql; the rows of SHEET 1 "
    "(PH, SH, KI) and the D numbers are cited in the quotes. Setup is the shortest legal way to the subject: god mode, one hop to the subject (`.go creature`, no "
    "game_tele names the place), the premises (alive, near, out of combat, flags and faction by `.npc info`) and the AI read; the accepts, the follows, the fights, "
    "the run away and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise). The client's "
    "texts (the monster lines, their chat type, the quest titles) are unverified until a first run records them: every text is a tolerant word, and the chat type "
    "of a line is recorded and not judged. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not, and the client "
    "drops it at the next visibility pass); every wire window hangs on a mark set inside its own step; a chat forbid has a `.gps` reply inside its window. The "
    "escort does not walk while anything fights it, so the lead follows and kills what attacks (the follow tick's defence). A creature aggroes a level 60 from "
    "about 23 yd. A rows spell-list or event tick is 1.25-1.35 s, so a window that a rows world needs later is wider at its end. Do not run between 02:00 and 03:00: "
    "event 152 makes map-0 console errors.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"


def setup_step(text, hop_guid, name, entry_text, cls, row_note, flags, faction, pre_why, respawn_why, lead):
    """The Setup of every card: god mode, the hop to the subject, the premises, the W2 read, the player again."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_AH, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua("return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % hop_guid, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % name), w(8)]
    acts += respawn_fallback(name, respawn_why)
    acts += [pick(name, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(name), "%s: alive, within 11 yd of the lead, out of combat" % name)
    acts += npc_info("ni", "%s's flags and faction before the accept" % name)
    acts += aiinfo_read("ai", "the selected %s" % name)
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(1), mark("su")]
    chk = [unit_premise("v0", name, pre_why, near=True),
           E("npcFlags: %s." % flags, "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest %s has npc flags %s (%s); otherwise an earlier run's escort is not over and the card cannot be judged" % (name, flags, entry_text)),
           E("Faction: %s." % faction, "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest %s has faction %s (%s); otherwise cannot judge" % (name, faction, entry_text))]
    chk += aiinfo_checks("ai", cls, name, row_note)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True, timeout=120)


def accept_acts(guid, name, qt, why):
    """The accept by the giver's own dialog (`.quest add` passes no giver, so no hook): the click, the title read, the press, the clock trtAcc."""
    acts = [lua("trtAcc = nil trtQT = '%s' trtEN = '%s' return trtwatch()" % (esc(qt), esc(name)),
                "the record is armed afresh at the accept (no earlier run's clock is left); the quest log's event watches the quest, trtEN is the escort"),
            pick(name, every=0.5, mx=16), w(0.5), click(guid, "the player's click on %s opens his quest dialog" % name), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(qt), every=2, mx=10, mk="acc",
                   c=why), w(0.5), hold_until("trtAcc", 1)]
    return acts


def accept_checks(name, qid, qt, entry_e, ref, flags_q, say_k=None, say_q="", extra=None):
    chk = [E("ah accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="%s's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the "
                   "accept was not played and the step cannot be judged" % name),
           E("ah q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="%d is in the quest log and neither complete nor failed after the accept; otherwise the accept did not happen" % qid),
           E("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after="qs", before="qse", mn=1,
             quote="the server holds %d as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)" % qid),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1, quote=flags_q)]
    if say_k:
        chk.append(E("ah say%s=ok" % say_k, "lua", after="sa", before="sae", mn=1, quote=say_q))
    return chk + (extra or [])


def accept_tail(say_k=None):
    acts = []
    acts += npc_info("f1", "at the accept + 1 s: his npc flags (GM mode stays off: the command asks the account's level)")
    if say_k:
        acts += lread("sa", "return trtsayat('%s', trtAcc, -0.5, 2.5) .. ' ' .. trttyp('%s')" % (say_k, say_k), "the accept's line in the record (its chat type recorded, not judged)")
    acts += lread("ap", "return trtAcc and 'ah accept=pressed' or 'ah accept=none'", "the accept was pressed on the giver's dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq(trtQT)", "the quest log's quest after the accept")
    return acts


def abandon(qt, why):
    return [lua("return trtabandon('%s')" % esc(qt), "cleanup, not judged: %s" % why), w(2)]


def near_click(name, guid, what):
    """The player's way to a click on a quest giver: selected, followed into 9.9 yd and on for five ticks (follow arrives at 3 yd), so the unit is
    within the 5.56 yd the client's quest-giver cursor needs, then the click (a click out of reach stops the runner)."""
    return [clear_target(), w(0.5), pick(name, every=0.5, mx=16), w(0.5), lua("trtNc = 0 return 'ah near armed'", "the follow's tick count starts afresh"),
            until("return trtnear('%s', 5)" % esc(name), every=0.5, mx=80,
                  c="the lead walks to %s (FollowUnit, a player's) until the unit has stood within 9.9 yd for five ticks in a row (follow stops at 3 yd)" % name),
            w(0.5), lua("trtR = nil return 'ah turn-in'", "no earlier run's reward clock is left"), click(guid, "the player's click on %s opens the dialog (%s)" % (name, what)), w(1)]


def turnin_premise(qid, what):
    """The Turn-in's premise: the quest log reads the quest complete at the step's start (on a rows world it never completes: cannot judge, not red)."""
    acts = lread("tq", "return trtq(trtQT)", "the premise of the step: the quest log reads %d complete" % qid)
    chk = E("ah q=complete", "lua", after="tq", before="tqe", mn=1, premise=True,
            quote="%d is complete in the quest log before the turn-in (%s); otherwise there is nothing to turn in (a rows world: the event quest never completes) "
                  "and the step cannot be judged" % (qid, what))
    return acts, chk


# ---------------------------------------------------------------------------------------------------------------------------------------- ah-sunken-treasure
def phiz_accept(lead):
    S = "s2"
    acts = accept_acts(PHIZ_G, PHIZ, QT_ST, "the lead presses Accept on 665 \"Sunken Treasure\" (the clock trtAcc is the accept: the module's hook runs at it)")
    acts += accept_tail("264")
    acts += status_read("qs", Q_ST, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [mark("ae")]
    acts_info = []
    chk = accept_checks(PHIZ, Q_ST, QT_ST, PHIZ_E, "PH2",
                        "PH2: at the accept of 665 his npc flags go to 0 so no second accept comes while he walks (`ah:115-126`): `.npc info` at acc + 1 says \"npcFlags: 0.\"; D3: rows have no accept hook (R1)",
                        "264", "PH2: at the accept he says -1000264, \"Follow me to the cave ...\" (`ah:120`, `SAY_PROGRESS_1`; benilla's text unverified): the record holds it in acc..acc+2 "
                                "(a tolerance of half a second before the press: the press and the say come in one tick); D3: rows say nothing")
    chk.append(E("Faction: 113.", "chat", after="f1", before="f1e", mn=1,
                 quote="PH2: the accept gives him the escort faction 113 (`ah:119`, `SetFactionTemplateId`): `.npc info` at the accept + 1 s says \"Faction: 113.\"; D3: on rows 35 stays"))
    chk.append(E(MOVE(PHIZ_E), "wire", after="acc+1", within=5, mn=1,
                 quote="PH3: after the accept he walks the 21 points of `script_waypoint` 2768 (`ah:123`, `swp`): his first wire `%s` in acc+1..acc+6; this is the premise of every "
                       "later step; D4: rows have no path (R1)" % MOVE(PHIZ_E).strip()))
    return Step("Accept", "%s accepts 665 through Phizzlethorpe's dialog: faction 113, npc flags 0, his first line and his first move (PH2, PH3)" % lead, acts, chk, timeout=100)


def trash_why_cove():
    return ("nothing hostile stands within 30 yd of either subject or of Phizzlethorpe's path or the lost-card runs on the beach and behind it (the check on the extracted map "
            "found only water and open ground; a level 60 aggroes from about 23 yd); the foes are the event's own summons, and Orko kills those as the escort's player does")


def card_sunken(lead="Orko"):
    names = ["Accept", "Walk", "Cave", "Back", "End", "Turn-in"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Professor Phizzlethorpe, his flags, faction and AI class (W2, PH1)", PHIZ_G, PHIZ,
                       "`w0510`, faction 35 and npc flags 2 until the accept (PH1)", CLS_PHIZ, "no GetAI of the module: the row's AI name (none) or the core's default",
                       2, 35, "faction 35, neutral to every race (PH1)", "Phizzlethorpe is not there or dead: `.respawn` brings him back (he is back at once after a walk's end)", lead)
    accept = phiz_accept(lead)
    mv_pre = lambda tag, after, before: E(MOVE(PHIZ_E), "wire", after=after, before=before, premise=True, mn=1,
                                          quote="the escort walks: a wire `%s` in the step's first seconds (PH3); otherwise nothing is escorted (D4, rows) and the step cannot be judged" % MOVE(PHIZ_E).strip())
    # Walk: follow, the first lines
    acts = [lua("trtDf = nil trtDN = 0 return 'ah defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            mark("pr"), lua("return trtha('264')", "the premise of the step: the accept's line -1000264 is in the record (the module's hook ran)"), w(1), mark("pre"),
            until("trtkm(true) return trtSay['267'] ~= nil or trtel(trtAcc) >= 50", every=1, mx=66, mk="w44", face=True,
                  c="%s follows Phizzlethorpe (FollowUnit, a player's) until -1000267 is in the record (point 8, about 44 s after the accept), at most 50 s after it, "
                    "and kills what he fights on the way; the step ends at once, so the Cave step's mark comes before the surges (point 9, about 10 s later)" % lead)]
    acts += lread("r5", "return trtsayat('265', trtAcc, 18, 25) .. ' ' .. trtsayat('266', trtAcc, 20, 27) .. ' ' .. trtsayat('267', trtAcc, 40, 48)",
                  "PH4: -1000265 in acc+18..acc+25, -1000266 in acc+20..acc+27, -1000267 in acc+40..acc+48 (one read)")
    acts += lread("qf", "return 'ah qfail=' .. (trtQF and 'yes' or 'no') .. ' ' .. trtq(trtQT)", "665 has not failed on the way (the quest log's event and its state)")
    acts += status_read("qw", Q_ST, "the quest as the server holds it at the walk's end (not failed); its reply is the chat line inside the chat forbid's window")
    chk = [mv_pre("mv", S["Walk"], "r5"),
           PREM_SAY("pr", "264", PHIZ, "the accept started the escort: -1000264 is in the record (a rows world: no hook, no line; a move of the unit alone could be a turn to the player), "
                    "otherwise the step cannot be judged"),
           ALIVE(PHIZ_E, PHIZ, S["Walk"], "qwe", "nothing on the beach attacks him before the cave"),
           E("ah say265=ok", "lua", after="r5", before="r5e", mn=1,
             quote="PH4: -1000265 (\"... I discovered this cave ...\", `ah:73-75`, point 4) 18 to 25 s after the accept (the walk to point 4: 20.9 s in w1-20261114-175717 and "
                   "i2-20261114-180443, 20.8 s by the path's points; benilla's text unverified); D4: rows say nothing"),
           E("ah say266=ok", "lua", after="r5", before="r5e", mn=1,
             quote="PH4: -1000266 (\"... drawing energy ...\", `ah:76-78`, point 5 after point 4's 2 s wait) 20 to 27 s after the accept (22.2 and 23.2 s measured, 23.0 by the path); D4"),
           E("ah say267=ok", "lua", after="r5", before="r5e", mn=1,
             quote="PH4: -1000267 (\"... tinkering with the goggles ...\", `ah:79-81`, point 8 after point 5's 4 s wait) 40 to 48 s after the accept (42.8 and 43.7 s measured, "
                   "43.6 by the path; the 10 s wait at point 8 comes after); D4"),
           F("ah qfail=yes", "lua", after=S["Walk"], before="qfe", quote="the quest does not fail on the walk: the lead follows within the lost check's 100 yd (`esc:307-327`); no quest-log event reads 665 as failed"),
           F("ah q=failed", "lua", after=S["Walk"], before="qfe", quote="and the quest log does not read 665 as failed at the step's end"),
           F("Quest ID: %d - [FAILED]" % Q_ST, "chat", after=S["Walk"], before="qwe", quote="PH4: and the server does not hold 665 as FAILED: no `[FAILED]` line in the status reply, which is itself the chat line inside the window")]
    s_walk = Step("Walk", "%s follows Phizzlethorpe to the cave: his three lines on the way, 665 does not fail (PH4)" % lead, acts, chk, timeout=160)

    # Cave: the surges
    acts = [lua("trtDf = nil return 'ah defence armed'", "the follow tick's defence starts clean"), mark("cv"),
            until("trtkm(true) return trtscan('%s') or trtel(trtAcc) > 62" % SURGE, every=0.5, mx=100, mk="s", face=True,
                  c="%s follows him to the cave, until a Vengeful Surge stands (the unit scan), at most 62 s after the accept (the surges come after the line of the tinkering at the cave)" % lead),
            lua("trtS = GetTime() trtD0 = trtDT trtGH = 0 trtGK = 0 trtGS = 0 trtGT = nil return 'ah s clock'",
                "the clock of the surges' arrival; the death count at it; the guard's sum of hits on him starts clean"), MELEE_ON,
            until("trtft({'%s'}) trtgd('%s', 530, '%s') return (trtDc['%s'] or 0) >= 2" % (SURGE, PHIZ, SURGE, SURGE), every=0.5, mx=120, mk="k",
                  c="the lead selects a surge, the hold walks him in and he starts his swing once in reach, until both surges are dead (their death events), at most 60 s; "
                    "FALLBACK, recorded: each 530 of the surges' hits on Phizzlethorpe (30 % of his 1764) a `.damage 8000` on the selected surge (the lab character kills one "
                    "surge in about 38 s, and two kill him in 40: i2-20261114-180443)"),
            lua("trtK = GetTime() return 'ah k clock guard=' .. (trtGK or 0)", "the clock of the second surge's death; the guard's blows (recorded)"), MELEE_OFF]
    acts += damage_fallback(SURGE, 2, "surgedmg", "a surge the lead's fight left standing would kill the escort: `.damage` on it (his faction 113 may be a valid target of "
                                                  "an AoE), after the windows of the ambush have been read")
    acts += lread("q8", "return trtsayat('268', trtS, -1.5, 4)", "PH6: -1000268 in s..s+4")
    acts += [until("trtkm(true) return trtSay['269'] ~= nil or trtel(trtK) > 28", every=0.5, mx=70, mk="p10", face=True,
                   c="the lead follows Phizzlethorpe again (he works at the cave) until -1000269 is in the record, at most 28 s after the second death"),
             lua("trtP10 = trtSay['269'] or GetTime() return 'ah p10 clock'", "the clock of -1000269")]
    acts += lread("r9", "return trtsayat('269', trtK, 2, 25)", "PH7: -1000269 in k+2..k+25")
    acts += [until("trtkm(true) return trtSay['270'] ~= nil or trtel(trtP10) > 14", every=0.5, mx=36, mk="p11", face=True,
                   c="the lead stands by him until -1000270 is in the record, at most 14 s after -1000269"),
             lua("trtP11 = trtSay['270'] or GetTime() return 'ah p11 clock'", "the clock of -1000270")]
    acts += lread("r0", "return trtsayat('270', trtP10, 9, 12)", "PH7: -1000270 in p10+9..p10+12")
    acts += lread("pa", "return trtha('267')", "the premise of the step: -1000267 was heard in the Walk step, so he reached the cave")
    chk = [PREM_SAY("pa", "267", PHIZ, "the escort walked to the cave: -1000267 is in the record (D4: rows have no path, and the step cannot be judged)"),
           ALIVE(PHIZ_E, PHIZ, S["Cave"], "r0e", "the lead killed the surges before they did"),
           E("seen %d " % SURGE_E, "wire", after="cv", before="s+2", mn=2, per_unit=True,
             quote="PH5: at the cave two Vengeful Surges 2776 appear (`ah:82-85`, `TemporarySummon`): two wire `seen %d ` from the walk to the cave to 2 s after the lead's scan saw one (the scan lags "
                   "the creation by at most a second); D4: rows summon none (R1)" % SURGE_E),
           E("target %d -> %d " % (SURGE_E, PHIZ_E), "wire", after="cv", before="s+4", mn=2, per_caster=True,
             quote="PH5: both attack him at once (`ah:109-112`, `JustSummoned`: AttackStart on the professor): two surges whose target is he, wire `target %d -> %d ` "
                   "counted once per surge (the first guid of the line) from the walk to the cave to s+4. Their `attack start` is sent in the summon's own tick, before "
                   "the client has the surge, so the wire never shows it (i2-20261114-221310: both `seen 2776` at 22:16:49.175, each with `target 2776 -> 2768`, and "
                   "the one `attack start by 2776 on ` is a surge turning on the lead 3 s later); the target field the create block carries is the attack's "
                   "trace" % (SURGE_E, PHIZ_E)),
           E("ah say268=ok", "lua", after="q8", before="q8e", mn=1,
             quote="PH6: -1000268 (\"Get these things off me!\", `ah:104-107`, his Aggro) in s..s+4 (the scan sees them up to 1.5 s after the summon; benilla's text unverified); D4"),
           E("ah say269=ok", "lua", after="r9", before="r9e", mn=1,
             quote="PH7: -1000269 (\"Almost done ...\", `ah:86-88`, point 10) in k+2..k+25 (the second death); D4"),
           E("ah say270=ok", "lua", after="r0", before="r0e", mn=1,
             quote="PH7: -1000270 (\"... I have harnessed ...\", `ah:89-92`, point 11, he runs from here) in p10+9..p10+12; D4")]
    s_cave = Step("Cave", "At the cave two Vengeful Surges attack: %s kills them, Phizzlethorpe finishes the goggles and speaks (PH5-PH7)" % lead, acts, chk, timeout=300)

    # Back: the run home
    acts = [until("trtkm(true) return trtSay['271'] ~= nil or trtel(trtP11) > 30", every=0.5, mx=70, mk="p19", face=True,
                  c="%s follows him home (he runs now) until -1000271 is in the record, at most 30 s after -1000270" % lead),
            lua("trtP19 = trtSay['271'] or GetTime() return 'ah p19 clock'", "the clock of -1000271")]
    acts += lread("r1", "return trtsayat('271', trtP11, 12, 25)", "PH8: -1000271 in p11+12..p11+25")
    acts += lread("pb", "return trtha('270')", "the premise of the step: -1000270 was heard in the Cave step")
    chk = [PREM_SAY("pb", "270", PHIZ, "the escort walked on from the cave: -1000270 is in the record (D4: rows have no path, and the step cannot be judged)"),
           ALIVE(PHIZ_E, PHIZ, S["Back"], "pbe", "nothing on the way back killed him"),
           E("ah say271=ok", "lua", after="r1", before="r1e", mn=1,
             quote="PH8: -1000271 (\"Glad to be back ...\", `ah:93-95`, point 19) at the end of the run home, 12 to 25 s after -1000270 (the 20 s wait at the cave is before it); D4")]
    s_back = Step("Back", "%s follows Phizzlethorpe back: -1000271 at the end of the run home (PH8)" % lead, acts, chk, timeout=160)

    # End: his lines at the end, the despawn and the instant respawn
    acts = lread("pe", "return trtha('271')", "the premise of the step: -1000271 was heard in the Back step (he reached point 19)")
    acts += [until("trtkm(true) return trtq(trtQT) == 'ah q=complete' or trtel(trtP19) > 14", every=0.5, mx=36, mk="h", face=True,
                   c="the lead follows him until the quest log reads 665 complete, at most 14 s after -1000271 (the step starts before the credit: the despawn comes seconds after it)"),
             lua("trtH = trtQC or GetTime() return 'ah h clock'", "the clock of the credit: the quest log's event, else this read")]
    acts += lread("qc", "return trtat('qc', trtQC, trtP19, 5, 9) .. ' ' .. trtq(trtQT)", "PH8: the quest log's 665 complete in p19+5..p19+9")
    acts += [hold_until("trtH", 2.5)]
    acts += lread("r2", "return trtsayat('272', trtH, -1, 2) .. ' ' .. trtsayat('273', trtH, -1, 2)", "PH8: -1000272 and -1000273 in h-1..h+2")
    acts += status_read("es", Q_ST, "PH8: the quest as the server holds it at h + 2 (COMPLETE, not rewarded)")
    acts += [hold_until("trtH", 7), clear_target(), w(0.5), pick(PHIZ, every=1, mx=12), w(0.5)]
    acts += npc_info("f2", "PH9: his flags and faction after the instant respawn (GM mode stays off)")
    chk = [PREM_SAY("pe", "271", PHIZ, "the escort ran home: -1000271 is in the record (D4: rows have no path, and the step cannot be judged)"),
           E("ah qc=ok", "lua", after="qc", before="qce", mn=1,
             quote="PH8: at point 20 the escort's player has 665 complete (`ah:96-100`, `GroupEventHappens`): the quest log's event in p19+5..p19+9; D6: nothing on rows completes the event quest"),
           E("ah say272=ok", "lua", after="r2", before="r2e", mn=1,
             quote="PH8: -1000272 (\"... the glowing goggles ...\", `ah:96-100`; C++: \"one glowing goggles\", rows' text \"the glowing goggles\", D18, so a tolerant word) within h-1..h+2; D4"),
           E("ah say273=ok", "lua", after="r2", before="r2e", mn=1, quote="PH8: -1000273 (\"... further instructions ...\", `ah:96-100`) within h-1..h+2; D4"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_ST, "chat", after="es", before="ese", mn=1,
             quote="PH8: the server holds 665 as COMPLETE, not rewarded at h + 2 (`.quest status`, `Commands.cpp:4276`); D6"),
           E("follow: the followee is gone", "trt", after="h", within=5, mn=1,
             quote="PH9: 2 s after point 20 he is despawned (`esc:252-283`, `DisappearAndDie`; rows: the despawn at second 8 of the end clock, 2 s after the credit): the lead still "
                   "follows him from the until that ended at h, and the client drops the followed unit, trt.log `follow: the followee is gone` within 5 s of the credit's mark h "
                   "(h+1.4 and h+1.5 in w1-20261114-221307 and i2-20261114-221310). The wire tap writes no `gone %d` and no `seen %d` here: the respawn creates the same guid "
                   "again inside the 2 s of the client's fade, and the tap reads the fading unit until the new one is indexed; D6" % (PHIZ_E, PHIZ_E)),
           E("-> \"%s\" guid" % PHIZ, "trt", anchor="follow: the followee is gone", anchor_log="trt", within=8, mn=1,
             quote="PH9: and he is back at once (`cre` respawn 400, yet `esc:275-281` respawns him in the same update; rows: back after 1 s): the next pick by name finds him, a trt.log "
                   "`by-name: ... -> \"%s\" guid` within 8 s of the despawn (the pick comes at h+7, 5.6 s after it in both round-2 runs; a missing unit reads `-> NO MATCH`); D6" % PHIZ),
           E("Faction: 35.", "chat", after="f2", before="f2e", mn=1, quote="PH9: after the respawn he is the template again: `.npc info` says \"Faction: 35.\" (not the escort's 113); D6"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="PH9: and a quest giver again: \"npcFlags: 2.\"; D6")]
    s_end = Step("End", "Phizzlethorpe is gone at the end of the path and back at once, a quest giver again; 665 is complete, not rewarded (PH8, PH9)", acts, chk, timeout=120)

    # Turn-in at Draxlegauge
    acts, tprem = turnin_premise(Q_ST, "the End step's credit")
    acts += near_click(DRAX, DRAX_G, "665's ender")
    acts += lread("di", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_ST), every=2, mx=12, mk="r",
                   c="the player works the dialog of 665 to the reward (the quest's reward is one fixed item or a choice: the first is taken)"), w(2)]
    acts += status_read("ts", Q_ST, "PH10: the quest as the server holds it after the turn-in (rewarded)")
    chk = [tprem, E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_ST, "chat", after="ts", before="tse", mn=1,
             quote="PH10: Doctor Draxlegauge ends 665 and the server holds it as rewarded (`.quest status`, `Commands.cpp:4276`); D6: on rows 665 never completes, so the turn-in is no dialog")]
    s_turn = Step("Turn-in", "%s turns 665 in at Doctor Draxlegauge (PH10)" % lead, acts, chk, timeout=120)

    steps = finish(setup, [accept, s_walk, s_cave, s_back, s_end, s_turn])
    assert [s.name for s in steps[1:]] == names
    add("ah-sunken-treasure", "Sunken-Treasure", "Arathi Highlands: %s escorts Professor Phizzlethorpe to the cave: two Vengeful Surges, the goggles, the run home and the turn-in (W2, PH1-PH10)" % lead,
        steps, 420, SETUP_WHY, trash_why_cove(), {}, {"quests_absent": [Q_ST]}, lead, [lead], False, [
            "Measures W2, PH1-PH10 (SHEET 5: Setup, Accept, Walk, Cave, Back, End, Turn-in; Phizzlethorpe 11348, the quest 665, Draxlegauge 11221). Lead faction: Orko (Horde): 665 is open to "
            "every race and the Blackwater Raiders are neutral. FALLBACKs: the hop, god mode, the reads, `.respawn` for a Phizzlethorpe who is not there, and `.damage` on the selected surge (each 530 of "
            "the surges' hits on him in the fight, and after the ambush's windows for a surge left standing; not `.aoedamage`: his faction 113 may be a valid target of it). Every window hangs on a mark of its own step: Walk's, Cave's and Back's lines are read from the record by the clocks "
            "(trtAcc, the kill, the lines' own times), the wire windows from the step marks (`seen` of the surges from the walk to the cave to s+2 and their `target 2776 -> 2768` to s+4; the despawn is the client's own log, "
            "trt.log's `follow: the followee is gone` within 5 s of the credit's mark h, and his return the next pick by name within 8 s of it: the wire tap writes no `gone` "
            "and no `seen` for a guid destroyed and created again inside the 2 s of the client's fade). The `seen` of the surges in s-1 is not expressible as a mark (the offset of a "
            "mark is not negative): it is judged from the start of the walk to the cave to s+2, a window in which nothing else summons a 2776; the target field comes with the summon "
            "(`ah:109-112`), so it shares that start. KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`). Module defects (SHEET 8.2) are recorded, not expect-failed. About 7 min. RERUN: Phizzlethorpe is back at once; run "
            "ah-sunken-treasure-lost first on a world, then this card; never with Shakes's waves running."])


def card_sunken_lost(lead="Orko"):
    names = ["Accept", "Away", "Back"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Professor Phizzlethorpe, his flags, faction and AI class (W2, PH1)", PHIZ_G, PHIZ,
                       "`w0510`, faction 35 and npc flags 2 until the accept (PH1)", CLS_PHIZ, "no GetAI of the module: the row's AI name (none) or the core's default",
                       2, 35, "faction 35, neutral to every race (PH1)", "Phizzlethorpe is not there or dead: `.respawn` brings him back (he is back at once after a walk's end)", lead)
    accept = phiz_accept(lead)

    acts = lread("pr", "return trtha('264')", "the premise of the step: the accept's line -1000264 is in the record (the module's hook ran)")
    acts += [hold_until("trtAcc", 3)]
    acts += [mark("a0")] + [walk(x, y, "PH11: the lead runs north-west along the beach, the one straight leg of the checked line (125 yd from his spawn)") for (x, y) in PHIZ_AWAY]
    acts += from_point("ad", PHIZ_AT[0], PHIZ_AT[1], "the premise that the lead is beyond the lost check's 100 yd from his spawn")
    acts += fallback_go(FB_PHIZ_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring the lead %d yd off (a blocked leg): the spot by `.go xyz`, then the player again" % AWAY_MIN)
    acts += from_point("ar", PHIZ_AT[0], PHIZ_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'ah ad away' or 'ah ad near'" % AWAY_MIN, "the distance from his spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'ah l clock'", "the clock of the arrival away"),
             until("return trtq(trtQT) == 'ah q=failed'", every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 665 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = trtQF or GetTime() return 'ah f clock=' .. (trtQF and 'event' or 'read')", "the clock of the fail: the quest log's own event if the client gave one, else this read")]
    acts += lread("qf", "return trtq(trtQT)", "PH11: the quest log's 665 after the lost check")
    acts += status_read("fs", Q_ST, "PH11: the quest as the server holds it after the loss (FAILED)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E(MOVE(PHIZ_E), "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="he is walking when the lead goes: a wire move of 2768 between the step's start and the arrival away; otherwise the step cannot be judged (D4: rows have no escort)"),
           PREM_SAY("pr", "264", PHIZ, "the accept started the escort: -1000264 is in the record (a rows world: no hook, no line), otherwise the step cannot be judged"),
           E("ah ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="the lead stands farther than %d yd (2D) from his spawn after the run (125 yd; the escort has walked on to the south, away from the spot): beyond the lost check's 100 yd; "
                   "otherwise cannot judge" % AWAY_MIN),
           E("ah q=failed", "lua", after="l", before="qfe", mn=1,
             quote="PH11: the lead is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 665 (`esc:307-327`, `Player.cpp:15994`): the quest log reads it failed at "
                   "most 15 s after the arrival away (the fail mostly comes on the way); D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_ST, "chat", after="fs", before="fse", mn=1, quote="PH11: and the server holds 665 as FAILED (`.quest status`, `Commands.cpp:4276`) at f+1"),
           F("ah q=complete", "lua", after=S["Away"], before="qfe", quote="PH11: 665 is not complete (the cave is never reached): no quest-log read of complete"),
           F("Quest ID: %d - [COMPLETE]" % Q_ST, "chat", after=S["Away"], before="pge", quote="PH11: and the server does not hold 665 as COMPLETE; a `.gps` reply is inside the window"),
           F("seen %d " % SURGE_E, "wire", after=S["Away"], before="pge", quote="PH11: no Vengeful Surge appears: the walk never reaches the cave while the lead is away")]
    s_away = Step("Away", "%s runs 125 yd away from the escort: the lost check fails 665 (PH11)" % lead, acts, chk, timeout=150)

    acts = lread("bq", "return trtq(trtQT)", "the premise: 665 failed in the Away step")
    acts += [walk(PHIZ_AT[0], PHIZ_AT[1], "the player walks back to his spawn: the one straight leg of the checked line")]
    acts += from_point("hm", PHIZ_AT[0], PHIZ_AT[1], "the place of the wait")
    acts += fallback_go(FB_PHIZ_HOME, "not trtD or trtD > 15", "home", "the walk did not bring the lead to his spawn (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [mark("b"), w(2), clear_target(), w(0.5), pick(PHIZ, every=1, mx=15), w(0.5)]
    acts += lread("bu", "return trtunit('%s', false)" % esc(PHIZ), "PH11: Phizzlethorpe at b + 1: found, alive")
    acts += npc_info("f2", "PH11: his npc flags and faction after the loss (GM mode stays off)")
    acts += unit_at("bp", PHIZ_AT[0], PHIZ_AT[1], 3, "PH11: his place against his spawn")
    acts += abandon(QT_ST, "the failed 665 is abandoned, so a rerun starts clean")
    chk = [E("ah q=failed", "lua", after="bq", before="bqe", mn=1, premise=True, quote="the quest failed in the step before; otherwise the escort never walked and the step cannot be judged"),
           E("ah unit=ok", "lua", after="bu", before="bue", mn=1,
             quote="PH11: Phizzlethorpe is found by name at b+1 and alive: after the fail he goes home and is back at once (`esc:316-318`, `cre` respawn 0)"),
           E("Faction: 35.", "chat", after="f2", before="f2e", mn=1, quote="PH11: and he is the template again, \"Faction: 35.\""),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="PH11: and a quest giver again, \"npcFlags: 2.\""),
           E("ah bp ok", "lua", after="bp", before="bpe", mn=1, quote="PH11: and he stands within 3 yd of his spawn (-2066.46, -2085.97): home")]
    s_back = Step("Back", "%s walks back: Phizzlethorpe is home and a quest giver again (PH11)" % lead, acts, chk, timeout=150)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == names
    add("ah-sunken-treasure-lost", "Sunken-Treasure", "Arathi Highlands: %s runs 125 yd away from Phizzlethorpe's escort: the lost check fails 665 and he is home again (W2, PH2, PH3, PH11)" % lead,
        steps, 260, SETUP_WHY, trash_why_cove(), {}, {"quests_absent": [Q_ST]}, lead, [lead], False, [
            "Measures W2, PH2, PH3, PH11 (SHEET 5: Setup, Accept, Away, Back; Phizzlethorpe 11348, the quest 665). Lead faction: Orko (Horde), the same reason. SHEET points not followed as "
            "written: the candidate (-2095 -1975) is seabed (z -16) and (-2005 -1955) is a hill at z 120, and Shakes's dock is surrounded by water, so the run-away spot is the one "
            "straight leg found on the extracted map (a 3 yd flood over the walkable ground, simplified to lines that pass a 1.5 yd floor check along the whole line): "
            "(%g, %g), 125 yd from his spawn, with `.go xyz` as the FALLBACK (the path of 2768 runs south, away from it). The Back step walks the same leg in reverse to his "
            "spawn. KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`). About 4 min. RERUN: Phizzlethorpe is back at once; run this card before ah-sunken-treasure."
            % PHIZ_AWAY[-1]])


# ---------------------------------------------------------------------------------------------------------------------------------------- ah-death-from-below
def shakes_accept(lead):
    acts = accept_acts(SHAKES_G, SHAKES, QT_DB, "the lead presses Accept on 667 \"Death From Below\" (the clock trtAcc is the accept: the module's hook runs at it)")
    acts += accept_tail("battle")
    acts += aiinfo_read("ai2", "the selected Shakes at the accept + 2 s: a record, not judged (the C++ escort's internal state, 0x5 paused; a rows world has "
                               "no escort AI to print one, so SH2 is judged by the npc flags and SH3 by no move)")
    acts += status_read("qs", Q_DB, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [mark("ae")]
    chk = accept_checks(SHAKES, Q_DB, QT_DB, SHAKES_E, "SH2",
                        "SH2: at the accept of 667 his npc flags go to 0 (`ah:305-307`, `esc:513`): `.npc info` at acc + 1 says \"npcFlags: 0.\"; D3: rows have no accept hook (R1)",
                        "battle", "SH2: at the accept he yells -1000xxx, \"All hands to battle stations!\" (`ah:305`, benilla's text unverified): the record holds it in acc..acc+2 (the type of the line "
                                  "-- yell or say -- is recorded in the next read, not judged); D3: rows say nothing")
    chk.append(F(MOVE(SHAKES_E), "wire", after="acc", within=8,
                 quote="SH3: he does not walk: no wire move of 2610 in acc..acc+8 (the escort has one point and is paused at the accept, `ah:305-307`); the window holds the step open to its end, "
                       "which stays before acc+15, the next step's mark; the first wave and his fight come later"))
    return Step("Accept", "%s accepts 667 through Shakes's dialog: his yell, npc flags 0, no move; the escort state recorded (SH2, SH3)" % lead, acts, chk, timeout=100)


def back_to_shakes(why):
    """Between two waves the lead lets the melee go and follows Shakes back to his side (within 9.9 yd for two ticks), at most 12 s; not when his wave 3 say
    has already come."""
    return [MELEE_OFF,
            until("return trtSay['hold'] ~= nil or trtnear('%s', 2)" % esc(SHAKES), every=0.5, mx=24,
                  c="the lead walks back to Shakes's side (follow, within 9.9 yd for two ticks), %s; at most 12 s" % why)]


def card_dfb(lead="Orko"):
    names = ["Accept", "Waves", "Credit", "Turn-in"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Shakes O'Breen, his flags, faction and AI class (W2, SH1)", SHAKES_G, SHAKES,
                       "`w0510`, faction 390 and npc flags 2 until the accept (SH1)", CLS_SHAKES, "no GetAI of the module: the row's AI name (none) or the core's default",
                       2, 390, "faction 390, a quest giver (SH1)", "Shakes is dead: `.respawn` brings him back, recorded (after the lost card he is gone for 400 s, which `.respawn` cannot undo: run this card first)", lead)
    accept = shakes_accept(lead)
    NAGA = "{'%s', '%s'}" % (RAIDER, SORC)
    prem = lambda tag, text: E("ah hasbattle=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)

    # Waves: one step for the three waves (the C++ wave timer runs on while the lead still fights a wave, so a wave can come before the last one is dead)
    nd = "trtng() - trtN0"
    acts = [lua("trtNeed = 4 trtN0 = trtng() trtW2 = nil trtW3 = nil trtD8 = nil trtEv = trtSay['battle'] return 'ah waves base'",
                "the naga death count before the waves; the waves' clocks start empty; trtEv: the accept's yell was heard (none on a rows world: no fight is waited for)"),
            until("if trtel(trtAcc) >= 15 then trtA15 = trtel(trtAcc) return true end return false", every=0.25, mx=100, mk="a15",
                  c="the lead stands at Shakes's side to 15 s after the accept (the first wave comes 18-25 s after it); the mark a15 is acc+15 when the step began before it")]
    acts += lread("pm", "return trtha('battle')", "the premise of the step: Shakes yelled at the accept")
    acts += lread("at", "return (trtA15 and trtA15 < 16) and 'ah a15=ok' or 'ah a15=late'", "the premise of wave 1's windows: the mark a15 came at acc+15 (the Accept step ended before it)")
    acts += [MELEE_ON,
             until("trtft(%s) if not trtEv then return true end return %s >= 3 or trtel(trtSay['naga'] or (trtAcc + 20)) > 18" % (NAGA, nd), every=0.5, mx=120, mk="k1",
                   c="wave 1: the lead picks a naga by name (else the nearest enemy), the hold walks him in and he swings once in reach, until the three of the wave are dead "
                     "(their death events), at most 18 s after the wave's yell (the next wave is 20 s or more after it)"),
             lua("return trtdead('%s') .. ' ' .. trtdead('%s')" % (RAIDER, SORC), "a record: the naga dead after wave 1")]
    acts += aoe_fallback("trtEv and %s < 3" % nd, 40, "w1aoe", "a naga of wave 1 left standing would kill Shakes: `.aoedamage` under GM, before wave 2; the windows are wire lines, written as they come")
    acts += lread("nd", "return trtsayat('naga', trtAcc, 17.5, 26) .. ' ' .. trttyp('naga')", "SH4: the naga yell in w1..w1+2 (w1 in acc+18..acc+25; its type recorded)")
    acts += back_to_shakes("after wave 1")
    acts += [lua("trtFR = 4 return 'ah gate 30'", "from wave 2 on the lead takes a naga only within 30 yd (CheckInteractDistance 4): he waits at Shakes's side for the "
                                                 "naga, which run to a spot 26 yd from him, and does not run out to meet them (i2-20261114-221939: at 42 yd from Shakes he "
                                                 "missed Shakes's wave 3 say, whose reach is 25 yd)"),
             MELEE_ON,
             until("trtft(%s) if not trtEv then return true end if not trtW2 and %s >= 3 and UnitHealth('target') > 0 then trtW2 = GetTime() end "
                   "return %s >= 5 or trtSay['hold'] ~= nil or (trtW2 ~= nil and trtel(trtW2) > 6) or trtel(trtSay['naga'] or (trtAcc + 20)) > 62" % (NAGA, nd, nd),
                   every=0.5, mx=140, mk="k2",
                   c="wave 2: the lead waits at Shakes's side and fights the two raiders when they come within 30 yd (the clock trtW2 is his first pick of them), until "
                     "they are dead, or Shakes's wave 3 line comes, or 6 s after the pick, at most 62 s after the first wave's yell (wave 3 may come 20 s after wave 2: the "
                     "fallback and the walk back must fall before it)"),
             lua("return trtdead('%s') .. ' ' .. trtdead('%s')" % (RAIDER, SORC), "a record: the naga dead after wave 2")]
    acts += aoe_fallback("trtEv and %s < 5" % nd, 40, "w2aoe", "a naga of wave 2 left standing would kill Shakes: `.aoedamage` under GM, before wave 3")
    acts += back_to_shakes("after wave 2, so Shakes's wave 3 say (25 yd) reaches him")
    acts += [MELEE_ON,
             until("trtft(%s) if not trtEv then return true end if not trtW3 and (trtSay['hold'] or (%s >= 5 and UnitHealth('target') > 0)) then "
                   "trtW3 = trtSay['hold'] or GetTime() end return %s >= 8 or (trtW3 ~= nil and trtel(trtW3) > 18) or trtel(trtSay['naga'] or (trtAcc + 20)) > 110"
                   % (NAGA, nd, nd), every=0.5, mx=200, mk="k3",
                   c="wave 3: the lead waits at Shakes's side and fights the last three within 30 yd (the clock trtW3 is Shakes's line, else the first pick), until the "
                     "eighth naga is dead, at most 18 s after the wave and 110 s after the first wave's yell"),
             MELEE_OFF]
    acts += aoe_fallback("trtEv and %s < 8" % nd, 40, "w3aoe", "a naga of wave 3 left standing would kill Shakes: `.aoedamage` under GM, after the wave's windows")
    acts += [lua("trtFR = nil if trtEv and %s >= 8 then trtD8 = trtDL end return 'ah naga dead=' .. tostring(%s)" % (nd, nd),
                 "the clock d: the eighth naga's death event (the last death of the count), set only when all eight died")]
    acts += lread("hd", "return trtsayat('hold', trtSay['naga'], 39, 82) .. ' ' .. trttyp('hold')", "SH5: Shakes's \"If we can just hold them now\" at w3 in w1+40..w1+80 (w2 + 20..40, w2 in w1+20..40)")
    acts += lread("ld", "return trtdead('%s') .. ' ' .. trtdead('%s')" % (RAIDER, SORC), "a record: the naga dead; the loot window of a corpse is for the eyes (SH7)")
    acts += [mark("ldd")]
    chk = [prem("pm", "Shakes yelled at the accept (SH2): the escort is paused at his post; otherwise nothing was accepted (D3, rows) and the step cannot be judged"),
           E("ah a15=ok", "lua", after="at", before="ate", mn=1, premise=True,
             quote="the mark a15 is the accept + 15 s (within a second): the windows of wave 1 and wave 3 count from it; a late mark (an Accept step that ran on) and they cannot be judged"),
           ALIVE(SHAKES_E, SHAKES, S["Waves"], "ldd", "the lead killed every wave before it killed him"),
           E("seen %d " % RAIDER_E, "wire", after="a15+2", within=10, mn=2, per_unit=True,
             quote="SH4: wave 1: two Daggerspine Raiders 2595 appear 90 yd off (`ah:194-214`, `TemporarySummon`) at w1 in acc+18..acc+25 (the 20 s timer from the accept): two wire `seen %d ` "
                   "in a15+2..a15+12 (a15 is acc+15: the SHEET's w1-1..w1+2 over w1 in acc+18..acc+25); D5: rows summon none (R1)" % RAIDER_E),
           E("seen %d " % SORC_E, "wire", after="a15+2", within=10, mn=1, quote="SH4: and one Daggerspine Sorceress 2596 in the same window"),
           E("ah saynaga=ok", "lua", after="nd", before="nde", mn=1,
             quote="SH4: the naga yell, \"You've plundered our treasures too long ...\" (`ah:233-244`, wave 1's raider at its summon; benilla's text unverified), within 17.5..26 s of the accept "
                   "(the half second is the press); D5"),
           E("attack start by %d on " % RAIDER_E, "wire", anchor="seen %d " % RAIDER_E, plus=5, within=15, mn=1,
             quote="SH4: the raiders run 64 yd to the target 26 yd from Shakes and he and they take threat on each other (`ah:252-259`): wire `attack start by %d on ` in w1+5..w1+20 (w1 is the "
                   "first `seen %d` of the step; the victim is in the line, recorded)" % (RAIDER_E, RAIDER_E)),
           E("seen %d " % RAIDER_E, "wire", anchor="seen %d " % RAIDER_E, plus=19, within=26, mn=2, per_unit=True,
             quote="SH5: wave 2: two raiders appear (`ah:194-214`) at w2 in w1+19..w1+45: the 20 s timer runs from w1 and every evade of Shakes restarts it (`ah:171-181`, `esc:197-211`), "
                   "so w2 lies in w1+20..w1+40 whatever the fight lasts; two new wire `seen %d ` in the window (w1 is the step's first; a third wave in the window adds, never hides); "
                   "D5: rows' interval is a timer too (D11)" % RAIDER_E),
           E("seen %d " % RAIDER_E, "wire", after="a15+15", anchor="seen %d " % RAIDER_E, plus=19, within=26, mn=2, per_unit=True,
             quote="SH5: wave 3: two raiders at w3 in w2+19..w2+45 (the same timer); w2 is the first `seen %d ` after a15+15 = acc+30 (wave 1's last is by acc+27, wave 2's first not "
                   "before acc+38)" % RAIDER_E),
           E("seen %d " % SORC_E, "wire", after="a15+15", anchor="seen %d " % RAIDER_E, plus=19, within=26, mn=1,
             quote="SH5: and wave 3's Sorceress 2596 in the same window (wave 1's is in acc+18..acc+25)"),
           E("ah sayhold=ok", "lua", after="hd", before="hde", mn=1,
             quote="SH5: Shakes says \"If we can just hold them now, ...\" at w3 (`ah:197-198`), so in w1+39..w1+82 by the record's clocks (the first yell is w1; benilla's text unverified; its type "
                   "recorded); D5; the gaps and Shakes's combat ends are in the record and the wire log (D11)")]
    s_waves = Step("Waves", "Three waves of Daggerspine naga come 90 yd off and run at Shakes, each 20 s or more after the last: %s kills the eight (SH4, SH5, SH7)" % lead,
                   acts, chk, timeout=300)

    # Credit
    acts = lread("pd", "return trtD8 and 'ah naga8=yes' or 'ah naga8=no'", "the premise: the eighth naga died in the Waves step (the clock d)")
    acts += [until("return trtq(trtQT) == 'ah q=complete' or not trtD8 or trtel(trtD8) > 26", every=0.5, mx=64, mk="h",
                   c="the quest log reads 667 complete, at most 26 s after the eighth death (the check waits for the wave timer's 20 s)")]
    acts += lread("qc", "return trtat('qc', trtQC, trtD8, -0.5, 22) .. ' ' .. trtq(trtQT)", "SH6: the quest log's 667 complete in d..d+22 (the event's own time against the eighth death)")
    acts += status_read("cs", Q_DB, "SH6: the quest as the server holds it at h + 1 (COMPLETE, not rewarded)")
    acts += [clear_target(), w(0.5), pick(SHAKES, every=1, mx=12), w(0.5)]
    acts += npc_info("f3", "SH6: his npc flags after the credit (GM mode stays off)")
    acts += aiinfo_read("ai3", "the selected Shakes at h + 2: a record, not judged (the C++ escort's state, 0x0 after the credit; none on a rows world)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("ah naga8=yes", "lua", after="pd", before="pde", mn=1, premise=True,
             quote="the premise: all eight naga died in the Waves step, so the clock d is set (D5, rows: no wave); otherwise the step cannot be judged"),
           E("ah qc=ok", "lua", after="qc", before="qce", mn=1,
             quote="SH6: after wave 3 the check runs when the wave timer ends and then every 1 s (`ah:276-291`); when every naga is dead the escort's player has 667 complete "
                   "(`ah:216-231`, `GroupEventHappens`): the quest log's event in d..d+22. The SHEET's d..d+3 misses the timer: the check first runs 20 s after wave 3 or after "
                   "Shakes's last evade (`ah:171-181`), so the credit comes at d+20 when he fought the last naga and at most a second after max(d, w3+20) when not; -0.5: "
                   "the event may come in the death's own tick; D6: nothing on rows completes the event quest"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_DB, "chat", after="cs", before="cse", mn=1, quote="SH6: and the server holds 667 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D6"),
           E("npcFlags: 2.", "chat", after="f3", before="f3e", mn=1, quote="SH6: after the credit he is a quest giver again: \"npcFlags: 2.\" (`ah:246-250`); D6"),
           F("Quest ID: %d - [FAILED]" % Q_DB, "chat", after=S["Credit"], before="pge", quote="SH6: 667 is not failed; a `.gps` reply is inside the window")]
    s_credit = Step("Credit", "667 completes when every naga is dead and the wave timer has run; Shakes is a quest giver again (SH6)", acts, chk, timeout=120)

    # Turn-in
    acts, tprem = turnin_premise(Q_DB, "the Credit step's credit")
    acts += [say(".go creature %d" % SHAKES_G, "FALLBACK, turn-in: the one hop back to Shakes; the waves leave the lead below his dock, where neither a walk (blocked "
                 "after 5 yd) nor following him gets the lead within the click's reach; the turn-in's dialog, not the way back, is what this step judges"), w(3)]
    acts += near_click(SHAKES, SHAKES_G, "667's ender; the waves may have left the lead tens of yards off")
    acts += lread("di", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_DB), every=2, mx=12, mk="r",
                   c="the player works the dialog of 667 to the reward (the first choice, if any, is taken)"), w(2)]
    acts += status_read("ts", Q_DB, "SH15: the quest as the server holds it after the turn-in (rewarded)")
    chk = [tprem, E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_DB, "chat", after="ts", before="tse", mn=1,
             quote="SH15: Shakes ends 667 and the server holds it as rewarded (`.quest status`, `Commands.cpp:4276`); D6: on rows 667 never completes")]
    s_turn = Step("Turn-in", "%s turns 667 in at Shakes (SH15)" % lead, acts, chk, timeout=120)

    steps = finish(setup, [accept, s_waves, s_credit, s_turn])
    assert [s.name for s in steps[1:]] == names
    add("ah-death-from-below", "Death-From-Below", "Arathi Highlands: %s defends Shakes O'Breen against three waves of Daggerspine naga: 667 completes and Shakes rewards it (W2, SH1-SH7, SH15)" % lead,
        steps, 330, SETUP_WHY, trash_why_cove(), {}, {"quests_rewarded": [665, 666, 668, 669, 670], "quests_absent": [Q_DB]}, lead, [lead], False, [
            "Measures W2, SH1-SH7, SH15 (SHEET 5: Setup, Accept, Waves, Credit, Turn-in; Shakes 11311, the quest 667, the naga 2595 and 2596). Lead faction: Orko (Horde): 667 is open to every race "
            "and the Blackwater Raiders are neutral. FALLBACKs: the hop, god mode, the reads, `.respawn` for a Shakes who is dead, and an `.aoedamage` for a wave's naga left standing before the next wave. "
            "SHEET points not followed as written: the three waves are one step, Waves (the wave timer runs on while the lead still fights, so a wave can come before the last one is dead and "
            "no step cut can be sure to fall between them); wave 1's window counts from a mark a15 = acc+15 (a premise checks it came on time), wave 2's from the step's first `seen 2595` "
            "+19..+45, wave 3's from the first `seen 2595` after acc+30 +19..+45 (a mark's offset is not negative, so w1-1 is not expressible: the windows are the SHEET's widened by a second "
            "at the start), the \"hold them now\" line by the record's clocks, w1+39..w1+82. SH6's credit window is d..d+22, not d..d+3: the module's check first runs when the 20 s wave "
            "timer ends after wave 3 or after Shakes's last evade (`ah:171-181`, `ah:276-291`). The wave fights are the lead's own (a melee hold with the naga by name or the nearest enemy; "
            "the standing place is the hop's, not 3 yd north-west of Shakes, whose dock is surrounded by water; the naga run to a spot 26 yd from him, inside the lead's pick). "
            "KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`). About 5.5 min. RERUN: run this card before ah-death-from-below-lost on a world: after the lost card Shakes is gone for 400 s, and "
            "`.respawn` cannot bring him back (it acts on the server's selection, which the client's ClearTarget leaves on the lead), so a rerun after the lost card waits 420 s. "
            "Never with Phizzlethorpe's event running."])


def card_dfb_lost(lead="Orko"):
    names = ["Accept", "Away", "Back"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Shakes O'Breen, his flags, faction and AI class (W2, SH1)", SHAKES_G, SHAKES,
                       "`w0510`, faction 390 and npc flags 2 until the accept (SH1)", CLS_SHAKES, "no GetAI of the module: the row's AI name (none) or the core's default",
                       2, 390, "faction 390, a quest giver (SH1)", "Shakes is dead: `.respawn` brings him back, recorded (after an earlier run's loss he is gone for 400 s, which `.respawn` cannot undo: wait 420 s)", lead)
    accept = shakes_accept(lead)

    acts = [hold_until("trtAcc", 2)]
    acts += [mark("a0")] + [walk(x, y, "SH9: the lead runs south off Shakes's dock and over the ground behind the beach (the checked legs, 105 yd and more)") for (x, y) in SHAKES_AWAY]
    acts += from_point("ad", SHAKES_AT[0], SHAKES_AT[1], "the premise that the lead is beyond the lost check's 100 yd and inside Shakes's own 150 yd")
    acts += fallback_go(FB_SHAKES_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring the lead %d yd off (a blocked leg): the spot by `.go xyz`, then the player again" % AWAY_MIN)
    acts += from_point("ar", SHAKES_AT[0], SHAKES_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and trtD < %d and 'ah ad away' or 'ah ad off'" % (AWAY_MIN, LOST_MAX), "the distance from his spawn against the lost check's 100 yd and his own 150 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'ah l clock'", "the clock of the arrival away"),
             until("return trtq(trtQT) == 'ah q=failed'", every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 667 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = trtQF or GetTime() return 'ah f clock=' .. (trtQF and 'event' or 'read')", "the clock of the fail: the quest log's own event if the client gave one, else this read")]
    acts += lread("qf", "return trtq(trtQT)", "SH9: the quest log's 667 after the lost check")
    acts += status_read("fs", Q_DB, "SH9: the quest as the server holds it after the loss (FAILED)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("ah hasbattle=yes", "lua", after="rb", before="rbe", mn=1, premise=True,
             quote="Shakes yelled at the accept (SH2): the quest was accepted and the escort started; otherwise nothing is escorted (D3, rows) and the step cannot be judged"),
           E("ah ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="the lead stands between %d and %d yd (2D) from Shakes's spawn after the run: beyond the lost check's 100 yd and inside his own 150 yd check, so only the base check can end it; "
                   "otherwise cannot judge" % (AWAY_MIN, LOST_MAX)),
           E("ah q=failed", "lua", after="l", before="qfe", mn=1,
             quote="SH9: the lead is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 667 (`esc:307-327`, `Player.cpp:15994`): the quest log reads it failed at "
                   "most 15 s after the arrival away (the fail mostly comes on the way); D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_DB, "chat", after="fs", before="fse", mn=1, quote="SH9: and the server holds 667 as FAILED (`.quest status`, `Commands.cpp:4276`) at f+1"),
           F("ah q=complete", "lua", after=S["Away"], before="qfe", quote="SH9: 667 is not complete: no quest-log read of complete"),
           F("Quest ID: %d - [COMPLETE]" % Q_DB, "chat", after=S["Away"], before="pge", quote="SH9: and the server does not hold 667 as COMPLETE; a `.gps` reply is inside the window")]
    acts = [mark("rb"), lua("return trtha('battle')", "the premise of the step: Shakes yelled at the accept"), w(1), mark("rbe")] + acts
    s_away = Step("Away", "%s runs 105 yd and more away from Shakes: the lost check fails 667; wave 1's raiders may come first (SH9)" % lead, acts, chk, timeout=150)

    acts = lread("bq", "return trtq(trtQT)", "the premise: 667 failed in the Away step")
    back = list(reversed(SHAKES_AWAY[:-1]))
    acts += [walk(x, y, "the player walks back to Shakes's dock along the same checked legs") for (x, y) in back]
    acts += from_point("hm", SHAKES_AWAY[0][0], SHAKES_AWAY[0][1], "the place of the wait")
    acts += fallback_go(FB_SHAKES_HOME, "not trtD or trtD > 15", "home", "the walk did not bring the lead back to the dock (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += gps_probe("b") + [w(8)]
    acts += abandon(QT_DB, "the failed 667 is abandoned, so a rerun starts clean")
    chk = [E("ah q=failed", "lua", after="bq", before="bqe", mn=1, premise=True, quote="the quest failed in the step before; otherwise the escort never started and the step cannot be judged"),
           F("seen %d " % SHAKES_E, "wire", after="b", within=10,
             quote="SH9: Shakes is gone after the loss (`esc:316-318`, `DisappearAndDie`, `cre` respawn 400): no wire `seen %d ` in b..b+10 (the lead is back within 20 yd of his spot; the window holds the step open); "
                   "D7: on rows he stays" % SHAKES_E)]
    s_back = Step("Back", "%s walks back to Shakes's dock: Shakes is gone for 400 s (SH9)" % lead, acts, chk, timeout=150)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == names
    add("ah-death-from-below-lost", "Death-From-Below", "Arathi Highlands: %s runs more than 100 yd away from Shakes: the lost check fails 667 and Shakes is gone (W2, SH2, SH3, SH9)" % lead,
        steps, 260, SETUP_WHY, trash_why_cove(), {}, {"quests_rewarded": [665, 666, 668, 669, 670], "quests_absent": [Q_DB]}, lead, [lead], False, [
            "Measures W2, SH2, SH3, SH9 (SHEET 5: Setup, Accept, Away, Back; Shakes 11311, the quest 667). Lead faction: Orko (Horde), the same reason. SHEET points not followed as written: the candidate "
            "(-2005 -1955) is a hill at z 120 and the beach's inland ground is water round his dock, so the run-away spot is the one found on the extracted map (a 3 yd flood over the walkable ground, simplified to "
            "straight legs that pass a 1.5 yd floor check): his dock, then south along the track walked north in w1-20261114-180425 to (%g, %g), 114 yd from his spawn, inside his own 150 yd check, with `.go xyz` as the "
            "FALLBACK. The naga come from the north-west, away from it; wave 1's raiders may come before the fail and are recorded. The Back step walks the same legs in reverse. KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`). "
            "About 4 min. RERUN: Shakes is gone for 400 s after this card, and `.respawn` cannot bring him back (it acts on the server's selection, which the client's ClearTarget leaves "
            "on the lead): run ah-death-from-below first, and wait 420 s after this card before either card again on the same world."
            % SHAKES_AWAY[-1]])


# ---------------------------------------------------------------------------------------------------------------------------------------- ah-new-plague
def kin_accept(lead):
    acts = accept_acts(KIN_G, KIN, QT_NP, "the lead presses Accept on 660 \"Hints of a New Plague?\" (the clock trtAcc is the accept: the module's hook runs at it)")
    acts += accept_tail("948")
    acts += status_read("qs", Q_NP, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [mark("ae")]
    chk = accept_checks(KIN, Q_NP, QT_NP, KIN_E, "KI2",
                        "KI2: at the accept of 660 her npc flags go to 0 and her IMMUNE_TO_NPC flag drops (`ah:451`, `esc:513`): `.npc info` at acc + 1 says \"npcFlags: 0.\" (her \"Unit Flags:\" line is recorded; "
                        "4608 at rest); D3: rows have no accept hook (R1)",
                        "948", "KI2: at the accept she says -1000948, \"... let's get this started\" (`ah:450`, `SAY_START`; benilla's text unverified): the record holds it in acc..acc+2; D3: rows say nothing")
    chk.append(E(MOVE(KIN_E), "wire", after="acc+1", within=5, mn=1,
                 quote="KI3: after the accept she walks the 35 points of `script_waypoint` 2713 (`ah:452`, `swp`): her first wire `%s` in acc+1..acc+6; this is the premise of every later step; D4: rows have no path (R1)"
                       % MOVE(KIN_E).strip()))
    return Step("Accept", "%s accepts 660 through Kinelory's dialog: her line, npc flags 0, her first move (KI2, KI3)" % lead, acts, chk, timeout=100)


TRASH_WHY_KIN = ("nothing hostile stands in Kinelory's camp or by the lead's runs away within aggro of a level 60 (open ground north-east of the camp, checked on the extracted map); the Hammerfall "
                 "units are the quest's content: they attack Kinelory on her path and the lead fights them as the escort's player does, so the trash is played, not cleared")


def card_plague(lead="One"):
    names = ["Accept", "Bottom", "Hammerfall", "Jorell", "Escape", "Finish", "Gone", "Turn-in"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Kinelory, her flags, faction and AI class (W2, KI1)", KIN_G, KIN,
                       "`w0510`, faction 231, npc flags 2 and unit flags 4608 until the accept (KI1)", CLS_KIN,
                       "CreatureEventAI from the rows (ai_name 'EventAI')", 2, 231, "faction 231 is the Alliance's, friendly to the lead (KI1)",
                       "Kinelory is not there or dead (back 60 s after an earlier run's end): `.respawn` brings her back, recorded", lead)
    accept = kin_accept(lead)
    pm = lambda tag, k, who, text: E("ah has%s=yes" % k, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)

    # Bottom
    acts = [lua("trtDf = nil trtDN = 0 trtSpare = {['%s'] = true} return 'ah defence armed'" % JORELL,
                "the follow tick's defence starts clean: no earlier target, no count; its 15 s blow spares Jorell (his fight is a step of its own)"),
            mark("pr"), lua("return trtha('948')", "the premise of the step: the accept's line -1000948 is in the record (the module's hook ran)"), w(1), mark("pre"),
            until("trtkm(true, true, 15) return trtSay['949'] ~= nil or trtel(trtAcc) > 155", every=1, mx=180, mk="p9", face=True,
                  c="%s follows Kinelory (FollowUnit, a player's) to the bottom of the slope, where she says -1000949, at most 155 s after the accept, and defends her on the way: "
                    "a fight of hers longer than 15 s ends in the named FALLBACK `.damage 5000` on that foe alone (never an AoE: Jorell's house is near; a Hammerfall Grunt held her 76 s on both modes "
                    "with no blow, w2-20261116-162601, w1-20261116-162646, and -1000949 came after the window)" % lead),
            lua("trtP9 = trtSay['949'] or GetTime() return 'ah p9 clock'", "the clock of -1000949")]
    acts += lread("r9", "return trtsayat('949', trtAcc, 50, 150)", "KI7: -1000949 in acc+50..acc+150")
    acts += lread("qf", "return 'ah qfail=' .. (trtQF and 'yes' or 'no') .. ' ' .. trtq(trtQT)", "660 has not failed on the way (the quest log's event and its state)")
    acts += status_read("qb", Q_NP, "the quest as the server holds it at the bottom (not failed)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E(MOVE(KIN_E), "wire", after=S["Bottom"], within=10, premise=True, mn=1,
             quote="the escort walks: a wire `%s` in the step's first seconds (KI3); otherwise nothing is escorted (D4, rows) and the step cannot be judged" % MOVE(KIN_E).strip()),
           PREM_SAY("pr", "948", KIN, "the accept started the escort: -1000948 is in the record (a rows world: no hook, no line; a move of the unit alone could be a turn to the player), "
                    "otherwise the step cannot be judged"),
           ALIVE(KIN_E, KIN, S["Bottom"], "pge", "nothing on the slope killed her"),
           E("ah say949=ok", "lua", after="r9", before="r9e", mn=1,
             quote="KI7: at the bottom she says -1000949, \"... on our paws ...\" (`ah:373`, `SAY_REACH_BOTTOM`, waypoint 9; benilla's text unverified): the record holds it 50 to 150 s after the accept (the walk "
                   "to point 9 is 190 yd, about 85 s with her 5 s wait, and a grunt's fight on the slope up to about 15 s plus the blow's reach); rows on both modes"),
           F("ah qfail=yes", "lua", after=S["Bottom"], before="qfe", quote="the quest does not fail on the way: the lead follows within the lost check's 100 yd (`esc:307-327`)"),
           F("ah q=failed", "lua", after=S["Bottom"], before="qfe", quote="and the quest log does not read 660 as failed at the step's end"),
           F("Quest ID: %d - [FAILED]" % Q_NP, "chat", after=S["Bottom"], before="pge", quote="KI7: and the server does not hold 660 as FAILED; a `.gps` reply is inside the window")]
    s_bottom = Step("Bottom", "%s follows Kinelory down the slope: -1000949 at the bottom, 660 does not fail (KI7)" % lead, acts, chk, timeout=240)

    # Hammerfall
    acts = lread("pa", "return trtha('949')", "the premise of the step: -1000949 was heard in the Bottom step")
    acts += [MELEE_ON,
             until("trtkm(true, true, 15) return trtTW['%s'] ~= nil or trtSay['951'] ~= nil or trtSay['952'] ~= nil or trtel(trtP9) > 180" % JORELL, every=1, mx=210, mk="c", face=True,
                   c="%s follows her into Hammerfall and fights every attacker (the follow tick's defence; the melee hold turns him to the foe and walks him into reach, "
                     "FollowUnit refuses a hostile) until he has taken Apothecary Jorell as his target (Jorell's fight starts), or she is past the house (-1000952), at most "
                     "180 s after -1000949 (her fights stop her walk: in i2-20261114-182700 one grunt held her 74 s, so a fight longer than 15 s ends in the named FALLBACK `.damage 5000` on that foe alone; Jorell never takes it, he is the next step's)" % lead)]
    acts += lread("hn", "return trtn('950') .. ' defended=' .. (trtDN or 0)", "a record, not judged: the count of -1000950 and how many of her foes the lead took on")
    chk = [pm("pa", "949", KIN, "the escort walked to the bottom: -1000949 is in the record (D4: rows have no path, and the step cannot be judged)"),
           ALIVE(KIN_E, KIN, S["Hammerfall"], "hne", "the lead killed her attackers before they did"),
           E("spell 4948 by %d" % KIN_E, "wire", any_=["start 4948 by %d" % KIN_E], anchor="attack start by %d on " % KIN_E, plus=4, within=5, mn=1,
             quote="KI5: she turns into a bear 4-9 s after her first `attack start` (`ah:356-360` and `ah:411-436`, spell 4948; the C++ timers are 100 ms, a rows spell list ticks 1.25-1.35 s, so the window is c+4..c+9 and not "
                   "c+4.5..c+7.5): wire `spell 4948 by %d` or `start 4948 by %d` after her first `attack start by %d on `; the anchor never coming is cannot-judge; every 3627 cast and its target is recorded in the log" % (KIN_E, KIN_E, KIN_E))]
    s_ham = Step("Hammerfall", "%s follows Kinelory into Hammerfall and fights her attackers: her Bear Form (KI4-KI6)" % lead, acts, chk, timeout=340)

    # Jorell
    acts = lread("jr", "return 'ah jorell=' .. ((trtTW['%s'] or trtSay['951']) and 'yes' or 'no') .. ' ' .. trtha('949')" % JORELL,
                 "the premise of the step: Jorell's fight began in the Hammerfall step: the lead took him as a target, or her Aggro hook's line -1000951 (spoken by him) is in the record")
    acts += [lua("trtJ = trtTW['%s'] or trtSay['951'] or GetTime() trtHL = nil trtJR = nil if not trtHF then trtHF = CreateFrame('Frame') trtHF:RegisterEvent('CHAT_MSG_COMBAT_SELF_HITS') trtHF:SetScript('OnEvent', function() trtHL = GetTime() end) end return 'ah j clock'" % JORELL, "the clock of Jorell's fight (one Jorell stands in the run, so any death of his counts); the time of the lead's last landed hit is kept (trtHL)"), MELEE_ON,
             until("if not (trtTW['%s'] or trtSay['951']) then return true end if (trtDc['%s'] or 0) > 0 then return true end trtft({'%s'}) if UnitExists('target') and UnitName('target') == '%s' and UnitHealth('target') > 0 and GetTime() - (trtHL or trtJ) >= 3 and GetTime() - (trtJR or 0) >= 3 and CheckInteractDistance('target', 3) then trtJR = GetTime() AttackTarget() end return trtel(trtJ) > 12" % (JORELL, JORELL, JORELL, JORELL), every=0.5, mx=130, mk="jk",
                   c="the lead kills Apothecary Jorell (his death event), at most 12 s after his fight began; when no hit of his has landed for 3 s the swing is pressed again on the living Jorell (a swing refused for range leaves the client thinking it swings)"), MELEE_OFF]
    acts += blow_fallback("(trtTW['%s'] or trtSay['951']) and (trtDc['%s'] or 0) == 0" % (JORELL, JORELL), JORELL, "jblow",
                          "Jorell, once fought and left standing, would kill her: one `.damage 8000` on him alone as the player, after the windows have been read "
                          "(never an AoE: Kinelory stands in it)")
    acts += lread("j1", "return trtsayat('951', trtJ, -3, 3) .. ' ' .. trttyp('951')", "a record, not judged (KI8): Jorell's line in j..j+2 (two on C++, one on rows), its type")
    chk = [E("ah jorell=yes", "lua", after="jr", before="jre", mn=1, premise=True, quote="Jorell's fight began: the lead took him as a target, or -1000951 is in the record (her Aggro hook, `ah:403-407`; a slope FALLBACK blow can kill him before the lead picks him, w2-20261116-231405 23:17:49); otherwise the escort did not reach his house and the step cannot be judged"),
           ALIVE(KIN_E, KIN, S["Jorell"], "j1e", "the lead killed Jorell before he did")]
    s_jor = Step("Jorell", "Apothecary Jorell attacks Kinelory: %s kills him; his lines are recorded (KI8)" % lead, acts, chk, timeout=220)

    # Escape
    acts = [lua("trtDf = nil return 'ah defence armed'", "the follow tick's defence starts clean"),
            until("trtkm(true, true, 15) return trtSay['952'] ~= nil or trtel(trtJ) > 120" , every=0.5, mx=260, mk="r16", face=True,
                  c="%s follows her out of the house until -1000952 is in the record, at most 120 s after Jorell's fight began: a foe still on her holds her path (a Hammerfall Grunt kept her in combat 2 min after Jorell, i3-20261116-153648); the defence starts no swing and its FALLBACK `.damage 5000` on that foe alone ends a defence after 15 s" % lead),
            lua("trtR16 = trtSay['952'] or GetTime() return 'ah r16 clock'", "the clock of -1000952")]
    acts += lread("r3", "return trtsayat('953', trtR16, -0.5, 2)", "KI9: -1000953 within 2 s of r16")
    acts += [until("trtkm(true, true, 15) return trtSay['954'] ~= nil or trtel(trtR16) > 8", every=0.5, mx=24, mk="r17", face=True, c="the lead follows until -1000954 is in the record, at most 8 s after -1000952"),
             lua("trtR17 = trtSay['954'] or GetTime() return 'ah r17 clock'", "the clock of -1000954")]
    acts += lread("r4", "return trtsayat('954', trtR16, 2, 6)", "KI9: -1000954 in r16+2..r16+6")
    acts += [until("trtkm(true, true, 15) return trtSay['955'] ~= nil or trtel(trtR17) > 10", every=0.5, mx=30, c="the lead follows until -1000955 is in the record, at most 10 s after -1000954")]
    acts += lread("r5", "return trtsayat('955', trtR17, 4, 8)", "KI9: -1000955 in r17+4..r17+8")
    chk = [E("ah has949=yes", "lua", after="pj", before="pje", mn=1, premise=True, quote="the escort walked to the bottom: -1000949 is in the record (D4, rows); a Jorell never taken as a target does not stop the escape's judgement"),
           ALIVE(KIN_E, KIN, S["Escape"], "r5e", "the lead killed her attackers before they did"),
           E("ah say953=ok", "lua", after="r3", before="r3e", mn=1, quote="KI9: -1000953, her emote (\"... rummaging ...\", `ah:377`, `EMOTE_BELONGINGS`) within 2 s of -1000952 (\"Watch my rear ...\", `ah:376`); D4"),
           E("ah say954=ok", "lua", after="r4", before="r4e", mn=1, quote="KI9: -1000954 (\"... Quae'll think ...\", `ah:380`, `SAY_DATA_FOUND`) in r16+2..r16+6; D4"),
           E("ah say955=ok", "lua", after="r5", before="r5e", mn=1, quote="KI9: -1000955 (\"... quick quick ...\", `ah:383`, `SAY_ESCAPE`) in r17+4..r17+8; D4")]
    acts = [mark("pj"), lua("return trtha('949')", "the premise of the step: the walk is on"), w(1), mark("pje")] + acts
    s_esc = Step("Escape", "%s follows her out of Jorell's house: her three lines on the way (KI9)" % lead, acts, chk, timeout=330)

    # Finish
    acts = [until("trtkm(true, true, 15) return trtSay['956'] ~= nil or trtel(trtR16) > 150", every=1, mx=170, mk="q", face=True,
                  c="%s follows her to the camp until -1000956 is in the record, at most 150 s after -1000952" % lead),
            lua("trtQ = trtSay['956'] or GetTime() return 'ah q clock'", "the clock of -1000956")]
    acts += lread("r6", "return trtsayat('956', trtR16, 40, 150)", "KI10: -1000956 in r16+40..r16+150")
    acts += lread("r7", "return trtsayat('957', trtQ, 0, 1)", "KI10: -1000957, her emote, in q..q+1")
    chk = [E("ah has955=yes", "lua", after="pf", before="pfe", mn=1, premise=True, quote="the escape line -1000955 is in the record from the step before (D4, rows); otherwise the step cannot be judged"),
           ALIVE(KIN_E, KIN, S["Finish"], "r7e", "nothing on the way home killed her"),
           E("ah say956=ok", "lua", after="r6", before="r6e", mn=1, quote="KI10: -1000956 (\"We made it ...\", `ah:389`, `SAY_FINISH`) at the end of the path, 40 to 150 s after -1000952 (the run home is about 450 yd); D4"),
           E("ah say957=ok", "lua", after="r7", before="r7e", mn=1, quote="KI10: -1000957, her emote that hands her pack to Quae (`ah:392`, `EMOTE_HAND_PACK`), within 1 s of -1000956; D4")]
    acts = [mark("pf"), lua("return trtha('955')", "the premise of the step"), w(1), mark("pfe")] + acts
    s_fin = Step("Finish", "%s follows her home: -1000956 and her pack handed to Quae (KI10)" % lead, acts, chk, timeout=300)

    # Gone
    acts = [until("trtkm(false) return trtq(trtQT) == 'ah q=complete' or trtel(trtQ) > 12", every=0.5, mx=36, mk="h",
                  c="the lead stays by her until the quest log reads 660 complete, at most 12 s after -1000956 (the step starts before the credit: she is gone at once at it)"),
            lua("trtH = trtQC or GetTime() return 'ah h clock'", "the clock of the credit")]
    acts += lread("qc", "return trtat('qc', trtQC, trtQ, 4, 9) .. ' ' .. trtq(trtQT)", "KI11: the quest log's 660 complete in q+4..q+9")
    acts += status_read("gs", Q_NP, "KI11: the quest as the server holds it at h + 2 (COMPLETE, not rewarded)")
    acts += gps_probe("pg2") + [mark("pge2"), w(2)]
    chk = [E("ah has956=yes", "lua", after="gq", before="gqe", mn=1, premise=True, quote="she reached the camp: -1000956 is in the record (D4, rows); otherwise the step cannot be judged"),
           E("ah qc=ok", "lua", after="qc", before="qce", mn=1,
             quote="KI11: at point 34, the end of the path, the escort's player has 660 complete (`ah:396-399`, `GroupEventHappens`): the quest log's event in q+4..q+9; D6: nothing on rows "
                   "completes the event quest"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_NP, "chat", after="gs", before="gse", mn=1, quote="KI11: the server holds 660 as COMPLETE, not rewarded at h + 1 (`.quest status`, `Commands.cpp:4276`); D6"),
           E("gone %d" % KIN_E, "wire", after=S["Gone"], within=14, mn=1,
             quote="KI12: at the end of the path she is despawned (`esc:252-283`, `DisappearAndDie`; point 34 has no wait): wire `gone %d` from the step's start (q + 2 s) to 14 s after it, "
                   "the credit at q+4..q+9 and the despawn with it inside; she is back after 60 s (`cre`); D6" % KIN_E),
           F("Quest ID: %d - [FAILED]" % Q_NP, "chat", after=S["Gone"], before="pge2", quote="KI12: 660 is not failed at her end; a `.gps` reply is inside the window")]
    acts = [mark("gq"), lua("return trtha('956')", "the premise of the step: her line at the camp is in the record"), w(1), mark("gqe")] + acts
    s_gone = Step("Gone", "At the end of the path 660 completes and Kinelory is gone; 660 is complete, not rewarded (KI11, KI12)", acts, chk, timeout=120)

    # Turn-in at Quae
    acts, tprem = turnin_premise(Q_NP, "the Gone step's credit")
    acts += near_click(QUAE, QUAE_G, "660's ender")
    acts += lread("di", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_NP), every=2, mx=12, mk="r",
                   c="the player works the dialog of 660 to the reward (the first choice, if any, is taken)"), w(2)]
    acts += status_read("ts", Q_NP, "KI18: the quest as the server holds it after the turn-in (rewarded)")
    chk = [tprem, E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_NP, "chat", after="ts", before="tse", mn=1,
             quote="KI18: Quae ends 660 and the server holds it as rewarded (`.quest status`, `Commands.cpp:4276`); D6: on rows 660 never completes")]
    s_turn = Step("Turn-in", "%s turns 660 in at Quae (KI18)" % lead, acts, chk, timeout=120)

    steps = finish(setup, [accept, s_bottom, s_ham, s_jor, s_esc, s_fin, s_gone, s_turn])
    assert [s.name for s in steps[1:]] == names
    add("ah-new-plague", "Hints-of-a-New-Plague", "Arathi Highlands: %s escorts Kinelory into Hammerfall and home: Jorell, the escape, 660 completes and Quae rewards it (W2, KI1-KI12, KI18)" % lead,
        steps, 660, SETUP_WHY, TRASH_WHY_KIN, {}, {"quests_rewarded": [659, 658, 657], "quests_absent": [Q_NP]}, lead, [lead], False, [
            "Measures W2, KI1-KI12, KI18 (SHEET 5: Setup, Accept, Bottom, Hammerfall, Jorell, Escape, Finish, Gone, Turn-in; Kinelory 14653, Quae 14650, Jorell 2733, the quest 660). Lead faction: One (Alliance): 660 "
            "is Alliance only; Kinelory and Quae are Alliance, her foes are Hammerfall's Horde. FALLBACKs: the hop, god mode, the reads, `.respawn` for a Kinelory who is not there, and single-target `.damage` blows only, never an AoE near Kinelory or Jorell: one on a foe that holds her more than 15 s (Jorell excepted), "
            "one on a Jorell the lead fought and left standing. The lead follows her the whole way (`FollowUnit`) and takes her target when she fights, so the Hammerfall units attack her and are killed. SHEET points not followed as written: the "
            "Jorell step's `until` on the wire `attack start by 2733` is the client's own: Hammerfall ends when the lead has taken Jorell as a target (a Lua clock; the wire window of KI8 is a premise and a record, "
            "recorded not judged). Her lines are read from the record by the clocks of the lines themselves (r16, r17 and q are the lines' own times; the SHEET's `mark` there is the clock). KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`)."
            " About 11 min. RERUN: Kinelory is back 60 s after the end (`.respawn` in the Setup if not); run ah-new-plague-lost first on a world."])


def card_plague_lost(lead="One"):
    names = ["Accept", "Away", "Back", "Return"]
    S = step_marks(names)
    setup = setup_step("Setup: god mode, one hop to Kinelory, her flags, faction and AI class (W2, KI1)", KIN_G, KIN,
                       "`w0510`, faction 231, npc flags 2 and unit flags 4608 until the accept (KI1)", CLS_KIN,
                       "CreatureEventAI from the rows (ai_name 'EventAI')", 2, 231, "faction 231 is the Alliance's, friendly to the lead (KI1)",
                       "Kinelory is not there or dead (back 60 s after an earlier run's end): `.respawn` brings her back, recorded", lead)
    accept = kin_accept(lead)

    acts = lread("pr", "return trtha('948')", "the premise of the step: the accept's line -1000948 is in the record (the module's hook ran)")
    acts += [hold_until("trtAcc", 3)]
    acts += [mark("a0")] + [walk(x, y, "KI13: the lead runs east from her camp, then north over open ground (the checked legs: 32 yd, then 100 yd, both 40 yd and more from the Hammerfall Grunt standing 60 yd north of her camp)") for (x, y) in KIN_AWAY]
    acts += from_point("ad", KIN_AT[0], KIN_AT[1], "the premise that the lead is beyond the lost check's 100 yd from her spawn")
    acts += fallback_go(FB_KIN_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring the lead %d yd off (a blocked leg): the spot by `.go xyz`, then the player again" % AWAY_MIN)
    acts += from_point("ar", KIN_AT[0], KIN_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'ah ad away' or 'ah ad near'" % AWAY_MIN, "the distance from her spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'ah l clock'", "the clock of the arrival away"),
             until("return trtq(trtQT) == 'ah q=failed'", every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 660 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = trtQF or GetTime() return 'ah f clock=' .. (trtQF and 'event' or 'read')", "the clock of the fail: the quest log's own event if the client gave one, else this read; her respawn is 60 s after it")]
    acts += lread("qf", "return trtq(trtQT)", "KI13: the quest log's 660 after the lost check")
    acts += status_read("fs", Q_NP, "KI13: the quest as the server holds it after the loss (FAILED)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E(MOVE(KIN_E), "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="she is walking when the lead goes: a wire move of 2713 between the step's start and the arrival away; otherwise the step cannot be judged (D4: rows have no escort)"),
           PREM_SAY("pr", "948", KIN, "the accept started the escort: -1000948 is in the record (a rows world: no hook, no line), otherwise the step cannot be judged"),
           E("ah ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="the lead stands farther than %d yd (2D) from her spawn after the run (121 yd; her path runs south-west into Hammerfall, away from the spot): beyond the lost check's 100 yd; "
                   "otherwise cannot judge" % AWAY_MIN),
           E("ah q=failed", "lua", after="l", before="qfe", mn=1,
             quote="KI13: the lead is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 660 (`esc:307-327`, `Player.cpp:15994`): the quest log reads it failed at "
                   "most 15 s after the arrival away (the fail mostly comes on the way); D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_NP, "chat", after="fs", before="fse", mn=1, quote="KI13: and the server holds 660 as FAILED (`.quest status`, `Commands.cpp:4276`) at f+1"),
           F("ah q=complete", "lua", after=S["Away"], before="qfe", quote="KI13: 660 is not complete: no quest-log read of complete"),
           F("Quest ID: %d - [COMPLETE]" % Q_NP, "chat", after=S["Away"], before="pge", quote="KI13: and the server does not hold 660 as COMPLETE; a `.gps` reply is inside the window")]
    s_away = Step("Away", "%s runs 32 yd east and 100 yd north, away from Hammerfall: the lost check fails 660 (KI13)" % lead, acts, chk, timeout=150)

    acts = lread("bq", "return trtq(trtQT)", "the premise: 660 failed in the Away step")
    acts += [walk(x, y, "the player walks back to Quae and her camp along the same checked legs") for (x, y) in [KIN_AWAY[0], KIN_AT[:2]]]
    acts += from_point("hm", KIN_AT[0], KIN_AT[1], "the place of the wait")
    acts += fallback_go(FB_KIN_HOME, "not trtD or trtD > 10", "home", "the walk did not bring the lead to her camp (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += gps_probe("b") + [w(3)]
    chk = [E("ah q=failed", "lua", after="bq", before="bqe", mn=1, premise=True, quote="the quest failed in the step before; otherwise the escort never started and the step cannot be judged"),
           F("seen %d " % KIN_E, "wire", after="b", within=5,
             quote="KI13: after the fail she goes home and is gone (`esc:316-318`, `DisappearAndDie`, `cre` respawn 60): no wire `seen %d ` in b..b+5 (the lead is back within 10 yd of her spawn; the "
                   "window holds the step open); D7: on rows she stays" % KIN_E)]
    s_back = Step("Back", "%s walks back to Quae: Kinelory is gone (KI13)" % lead, acts, chk, timeout=150)

    acts = [lua("return trtq(trtQT) .. ' fclock=' .. (trtF and 'yes' or 'no')", "the premise of the step: the failed quest and the clock of the fail"), w(1),
            until("return (trtF ~= nil) and trtel(trtF) >= 55", every=0.5, mx=160, mk="r55", c="the lead waits at the camp to 55 s after the fail: she is back 60 s after her despawn, which comes 7-12 s before the quest log's event"),
            until("trtscan('%s') return trtel(trtF) > 80" % KIN, every=0.5, mx=70, mk="r75", c="the lead scans for Kinelory until she stands, at most 80 s after the fail"),
            clear_target(), w(0.5), pick(KIN, every=1, mx=15), w(0.5)]
    acts += npc_info("f2", "KI12: her npc flags after the respawn (GM mode stays off); her \"Unit Flags:\" line is recorded (4608 expected)")
    acts += abandon(QT_NP, "the failed 660 is abandoned, so a rerun starts clean")
    chk = [E("ah q=failed", "lua", after=S["Return"], within=3, mn=1, premise=True, quote="the quest failed in the Away step: the clock of her return is the fail's; otherwise the step cannot be judged (D7, rows)"),
           E("seen %d " % KIN_E, "wire", after="r55", within=20, mn=1,
             quote="KI12: she is back 60 s after her despawn (`cre` respawn 60, `esc:180-195`): wire `seen %d ` in f+55..f+75 (f is the quest log's event, 7-12 s after her despawn: the window opens at "
                   "f+55 and holds the step to f+75); D7" % KIN_E),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="KI12: and she is a quest giver again (npc flags 2, the template), \"npcFlags: 2.\"; D7")]
    s_ret = Step("Return", "%s waits at her camp: Kinelory is back 60 s after the loss with her quest giver flag (KI12)" % lead, acts, chk, timeout=280)

    steps = finish(setup, [accept, s_away, s_back, s_ret])
    assert [s.name for s in steps[1:]] == names
    add("ah-new-plague-lost", "Hints-of-a-New-Plague", "Arathi Highlands: %s runs 121 yd away from Kinelory's escort: the lost check fails 660 and she comes back after 60 s (W2, KI2, KI3, KI12, KI13)" % lead,
        steps, 360, SETUP_WHY, TRASH_WHY_KIN, {}, {"quests_rewarded": [659, 658, 657], "quests_absent": [Q_NP]}, lead, [lead], False, [
            "Measures W2, KI2, KI3, KI12, KI13 (SHEET 5: Setup, Accept, Away, Back, Return; Kinelory 14653, the quest 660). Lead faction: One (Alliance), the same reason. The run-away spot (%g, %g) is the SHEET's "
            "candidate checked on the extracted map: 121 yd north-east of her camp over open ground, two straight legs that pass a 1.5 yd floor check, `.go xyz` as the FALLBACK; her path runs south-west, away from it. "
            "The Back step walks the legs in reverse to her spawn. Return's windows count from the fail's clock (f+55..f+75; her despawn comes 7-12 s before the quest log's event). KNOWN FAILS: none (the rows updates 20261114220000, R1, and 20261115050000, the surges' pacing and Shakes's turn, are in `depends`)."
            " About 6 min. RERUN: she is back 60 s after the loss; run this card before ah-new-plague." % KIN_AWAY[-1]])


# ---------------------------------------------------------------------------------------------------------------------------------------- render
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Arathi-Highlands/ah_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Arathi-Highlands/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded (Accept is red there until the rows exist, R1).")
    L.append("# Plays like a player: the accepts, the follows, the fights, the run away and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the place),")
    L.append("# the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`) and the marked FALLBACKs (`.respawn`, `.aoedamage`, `.go xyz`).")
    L.append("# Lead faction: %s." % {
        "Orko": "Orko (Horde): neutral Blackwater Raiders content, 665 and 667 open to every race",
        "One": "One (Alliance): 660 is Alliance only; Kinelory and Quae are Alliance, her foes are Hammerfall's Horde"}[c.lead])
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr("n/a" if c.cid.startswith(("ah-sunken", "ah-death")) else "keep"))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ah"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Arathi Highlands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-arathi-highlands/",')
    L.append("]")
    L.append('dungeon = "Arathi Highlands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-arathi-highlands/", "rows:20261114220000", "rows:20261115050000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-arathi-highlands"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = false")
    L.append("")
    if c.quests:
        L.append("[setup]")
        for k in ("quests_rewarded", "quests_absent"):
            if k in c.quests:
                L.append("%s = %s" % (k, tv(c.quests[k])))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.quests, self.lead, self.party, self.group_run = quests, lead, party, group_run
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout))


def main():
    card_sunken("Orko")
    card_sunken_lost("Orko")
    card_dfb("Orko")
    card_dfb_lost("Orko")
    card_plague("One")
    card_plague_lost("One")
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
