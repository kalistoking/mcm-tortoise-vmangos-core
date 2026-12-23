import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Wetlands/wl_cards.py"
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




# ==== Wetlands pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "wl_floor.tsv"), "test-cases/Wetlands/wl_cards.py", check=CHECK_ONLY)

LEAD = "One"
MIK_G, TAP_G = 9432, 10873  # Mikhail's and Tapoke's spawns (`cre`)
TAP_E, FR_E = 4962, 4971
Q_DIP, QT_DIP = 1249, "The Missing Diplomat"  # the chain's quests 1248-1250 and 1264 carry one title; the log holds one of them at a time
Q_CHAIN = 1250
M_AT = (-3822.89, -827.898)  # Mikhail's spawn 9432, respawn 30 s, behind the bar
T_AT = (-3808.82, -825.612)  # Tapoke's spawn 10873, respawn 300 s, on his stool 14.3 yd from Mikhail
L1 = (-3804.2, -830.5)  # the legs from the bar to the inn door and the street, by Tapoke's own points 0-2
L2 = (-3802.2, -836.1)
S_AT = (-3792.0, -836.5)  # the stand: 4 yd east of point 3 on his way
S_E = (-3788.0, -836.9)  # 4 yd past the stand on his way: the last leg comes back west from here, so One stops facing him
M4 = (-3818.9, -828.0)  # 4 yd east of Mikhail
T4 = (-3808.0, -829.6)  # 4 yd south-west of Tapoke's stool
P3 = (-3795.98, -836.212)  # point 3 of his path (`swp`): the mailbox, where he runs and turns neutral
PTS = [(-3766.63, -838.984), (-3730.4, -840.066), (-3707.9, -851.156), (-3685.95, -846.704)]  # points 4-7
P9 = (-3659.13, -839.593)  # point 9, the gate
for (a, b, lo, hi) in [(T_AT, M_AT, 14, 14.6), (M4, M_AT, 3.9, 4.1), (T4, T_AT, 4.0, 4.2), (S_AT, P3, 3.9, 4.1), (S_E, S_AT, 3.9, 4.1)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b, math.hypot(a[0] - b[0], a[1] - b[1]))

CLS_TAPOKE = ("npc_tapoke_slim_jahnAI", ["AggressorAI", "CreatureEventAI"])

TXT = {  # the monster-say record: a plain word of each text (`bt:49`, benilla's client: unverified)
    "5827": "on now",
    "5828": "way more than",
    "1743": "No need to get all violent",
    "1744": "notes from the job",
    "4169": "commotions died down",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_WL = (
    _pat() + "trtTN = 'Tapoke \"Slim\" Jahn' trtSay = {} trtCnt = {} trtSpk = {} trtSp = {} "
    # the record: monster says (the time of the first hearing, the count, the speaker), the `.gps` parse, Tapoke's death lines, One's blows on him
    # (a hit or a miss in the combat log names him: the swing's proof), the spells that reach One counted
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', 'CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE', 'CHAT_MSG_SPELL_PERIODIC_SELF_DAMAGE', "
    "'CHAT_MSG_SPELL_CREATURE_VS_SELF_BUFF' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then if string.find(m, 'Jahn dies', 1, true) then trtTD = (trtTD or 0) + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then "
    "if string.find(m, 'Jahn', 1, true) then trtHL = GetTime() trtHit = (trtHit or 0) + 1 trtHit1 = trtHit1 or GetTime() end "
    "elseif event == 'CHAT_MSG_MONSTER_SAY' or event == 'CHAT_MSG_MONSTER_EMOTE' then "
    "for k, p in pairs(trtPat) do if string.find(m, p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end "
    "else for _, s in ipairs({ 'Pummel', 'Slowing Poison', 'Backstab', 'Poison Proc' }) do "
    "if string.find(m, s, 1, true) then trtSp[s] = (trtSp[s] or 0) + 1 end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtSp = {} trtTD = 0 trtHit = 0 trtHit1 = nil trtHL = nil return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    # the surrender as the client sees it, with or without the friend's line: Tapoke is the target, alive and no longer attackable (faction 35) after One's first
    # blow; the first such tick is kept (trtSur); trtsurat() is the surrender's clock: the earlier of the line 5828 and that tick
    "function trtsur() local n = UnitName('target') if trtHit1 and n and string.find(n, 'Tapoke', 1, true) and UnitHealth('target') > 0 "
    "and not UnitCanAttack('player', 'target') then trtSur = trtSur or GetTime() end return trtSur ~= nil end "
    "function trtsurat() local a, b = trtSay['5828'], trtSur if a and b then return math.min(a, b) end return a or b end "
    # Tapoke's health as the client sees it (re-picked by name when he is not the target): a rise of 40 points of his maximum or more between two samples
    # is kept as trtJmp. A living creature's regeneration gives at most a third (33.3 points) per 2 s tick (`Creature::RegenerateHealth`); from the
    # surrender's 20 % one tick fits before the despawn (1 s after the credit), so the respawn's full health still jumps 46 points or more (C++
    # w2-20261114-222653: 721/1407, one tick after the credit, then 1407/1407, +48.8 points, which the old 50 missed); only a
    # respawn's full health (`Creature.cpp` JUST_ALIVED) jumps that far
    "function trthp() local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) then TargetByName(trtTN, true) return end "
    "local m = UnitHealthMax('target') if not m or m <= 0 then return end local p = UnitHealth('target') * 100 / m "
    "if trtHP and p - trtHP >= 40 then trtJmp = trtJmp or GetTime() end trtHP = p end "
    # the blink watch, armed at the surrender: a frame's OnUpdate, every 0.25 s and apart from the step's actions (a read, a wait or a walk does not stop it),
    # samples Tapoke's health (trthp, a re-pick by name only when he is not the target) and stamps trtH at the first tick the quest log reads the quest
    # complete; the steps after the surrender read no other target, so the pick stays his; trtbwoff() ends it
    "function trtbwtick() if GetTime() - (trtBWt or 0) < 0.25 then return end trtBWt = GetTime() trthp() "
    "if not trtH and trtq(trtBQ) == 'wl q=complete' then trtH = GetTime() end end "
    "function trtbwon(q) trtBQ = q trtH = nil trtHP = nil trtJmp = nil trtBWt = nil if not trtBW then trtBW = CreateFrame('Frame') end "
    "trtBW:SetScript('OnUpdate', trtbwtick) trtBWon = true return 'wl watch=on' end "
    "function trtbwoff() if trtBW then trtBW:SetScript('OnUpdate', nil) end trtBWon = nil return 'wl watch=off' end trtbwoff() "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'wl say' .. k .. '=none' end if not b then return 'wl say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'wl say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'wl say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtyes(k) return 'wl said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the order of the lines with their seconds from the first blow (a record, not judged), and the spells that reached One (a record)
    "function trtseq() local s = 'wl seq' for _, k in ipairs({ '5827', '5828', '1743', '1744' }) do s = s .. ' ' .. k .. '=' .. "
    "(trtSay[k] and trtF and string.format('%.1f', trtSay[k] - trtF) or 'none') end return s end "
    "function trtspells() return 'wl spells pummel=' .. (trtSp['Pummel'] or 0) .. ' slowing=' .. (trtSp['Slowing Poison'] or 0) .. ' backstab=' .. "
    "(trtSp['Backstab'] or 0) .. ' poison=' .. (trtSp['Poison Proc'] or 0) .. ' hits=' .. (trtHit or 0) .. ' deaths=' .. (trtTD or 0) end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'wl q=complete' elseif d == -1 then return 'wl q=failed' end return 'wl q=open' end end return 'wl q=absent' end "
    # Tapoke as One sees him: selected, alive by health (a lying unit reads dead by UnitIsDead), in or out of combat
    "function trtunit() local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) then return 'wl unit=wrong ' .. tostring(n) end "
    "if UnitHealth('target') <= 0 then return 'wl unit=dead' end return 'wl unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtalive() local n = UnitName('target') return 'wl alive=' .. ((n and string.find(n, 'Tapoke', 1, true) and UnitHealth('target') > 0) and 'yes' or 'no') .. "
    "' hp=' .. tostring(UnitHealth('target')) end "
    # the buffs of the selected unit (Stealth 6634 shows as an icon path: a record)
    "function trtbuffs() local s = '' for i = 1, 16 do local b = UnitBuff('target', i) if not b then break end s = s .. tostring(b) .. ';' end return 'wl buffs=' .. s end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'wl dlg=' .. tostring(t) end "
    # Mikhail's dialog as the gate leaves it: a gossip window with no available quest (the text 1713), or a quest dialog with one (the gossip lists give two values per quest)
    "function trtgate() if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } "
    "return 'wl gate=gossip avail=' .. tostring(table.getn(a) / 2) end "
    "if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then return 'wl gate=detail' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then return 'wl gate=greeting avail=' .. tostring(GetNumAvailableQuests()) end return 'wl gate=none' end "
    "function trtclose() if CloseGossip then CloseGossip() end if CloseQuest then CloseQuest() end return 'wl dialog closed' end "
    # the accept and the turn-in by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'wl abandon=yes' end end return 'wl abandon=none' end "
    # Tapoke selected by the client by his full name (an exact pick: 'Tapoke "Slim" Jahn', `ct`; a pick is a frame late)
    "function trtpt() local n = UnitName('target') if n and string.find(n, 'Tapoke', 1, true) then return true end TargetByName(trtTN, true) return false end "
    # one tick of the mailbox watch: Tapoke picked (his buffs recorded once), then the first tick that finds him attackable is point 3 (faction 189 there, 11 or 123 before:
    # the client's own read of the flip); with `atk` the swing is started in the same tick when he is within 9.9 yd, before he runs past
    "function trtflip(atk) local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) then TargetByName(trtTN, true) return false end "
    "if not trtBuf then trtBuf = trtbuffs() end if UnitCanAttack('player', 'target') then trtP3 = GetTime() "
    "if atk and CheckInteractDistance('target', 3) then trtSwT = GetTime() AttackTarget() end return true end return false end "
    # one tick of the fight on Tapoke: he is the target (re-picked by name); at the first tick the faction read (`.npc info`) is asked once, for the server's selection is
    # Tapoke; the swing is started only within 9.9 yd and again while no blow of One's (a hit or a miss in the combat log) has named him for 4.5 s, at most once in 2.5 s
    # (a swing from beyond reach is refused, and one AttackTarget alone is unreliable); before the first blow a swing on a unit beyond 9.9 yd is stopped
    "function trtfw() local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) or UnitHealth('target') <= 0 then TargetByName(trtTN, true) return false end "
    "if not trtNI then trtNI = true SendChatMessage('.npc info', 'SAY') end "
    "if CheckInteractDistance('target', 3) then if GetTime() - (trtHL or 0) >= 4.5 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() AttackTarget() end "
    "elseif not trtHit1 and StopAttack then StopAttack() end return false end "
    "return 'wl helpers'")

GM_OFF = [say(".gm off", "One is a player again: the accepts, the walks, the fight, the chase and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-wetlands loaded: Tapoke's escort AI, Slim's Friend and the accept hook of Mikhail for "
    "quest 1249, the fight that ends in a surrender and the credit, the blink home) and on a rows world (rows run: i3 / w1, the module not loaded: Tapoke is an "
    "AggressorAI that stays on his stool and does nothing at the accept, 1249 is an event quest nothing completes, without the rows updates in `depends`; "
    "the \"(R1)\" notes in the quotes describe a rows world before them). The world picks the mode; the card neither cleans nor switches it, and the Setup records his AI class as the world proof (W2). Lead faction: "
    "One (Alliance): the quests are Alliance only (RequiredRaces 589), Mikhail and Tapoke are Stormwind NPCs in the Deepwater Tavern of Menethil Harbor, and the "
    "chain starts in Stormwind. The lead is One, the level 60 Human Paladin; God mode keeps him alive (the lead keeps `.god on` for the whole card). "
    "Quote keys: ws = modules/mod-zone-wetlands/src/wetlands.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, "
    "w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, rel = "
    "sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, swp = sql/base/tw_world_script_waypoint.sql, "
    "ct = sql/base/tw_world_creature_template.sql, bt = sql/base/tw_world_broadcast_text.sql:49; the rows of SHEET 1 (W, TS, GG, DP, FT, Q) are cited in the quotes. "
    "Setup is the shortest legal way to the subject: one hop, god mode, the premises and the AI read; the accepts, the walks, the attack, the chase, the abandon and "
    "the turn-ins are a player's, GM off. Tapoke is picked by his full name 'Tapoke \"Slim\" Jahn' (`ct`; an exact pick of 'Tapoke' alone finds nobody). "
    "A quest's server state is read by `.quest status` (never `.quest complete` as a premise: it leaves spell-cast counters at 0), the client's `isComplete` beside it. "
    "The speakers' lines as benilla shows them and the dialogs' texts are unverified until a first run, so the monster-say record matches a plain word of each text. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next "
    "visibility pass, `GameObject.cpp:1278-1284`). Every window hangs on a mark and ends inside its step; a chat forbid has a "
    "`.gps` reply (or the `.quest status` reply) inside its window. The checks that read a clock window from a mark an `until` sets start 2 s before it (the mark is "
    "a moment seen). The timing is the module's: the first move 0.75 s after the accept, point 3 about 8.4 s after it (19 yd at walk 2.5 yd/s), then a run at "
    "7 yd/s, so the Accept is lean (no read between the accept and the walk) and One is at the stand about 2 s before Tapoke. Point 3 is read on the client: the "
    "first tick (every 0.25 s) that finds the selected Tapoke attackable (faction 189 there, friendly 11 / 123 before); his walk to point 3 is read on the wire "
    "(the spline to point 3 is sent at point 2, inside 60 yd of One). The fight is a player's: the swing is started only within 9.9 yd (a swing from beyond reach "
    "is refused) and again while no blow of One's has named him; the named FALLBACKs are `.aoedamage 50 30` (the player's valid targets only: in this friendly "
    "town only the neutral Tapoke) when no blow has landed 3 s after the mailbox (he runs off at 7 yd/s, so a 10 yd radius would miss him) and `.damage 2000` "
    "when no surrender has come 60 s after the first blow (above his health, so his clamp turns it into the surrender, `ws:389`); both are recorded. Tapoke's "
    "blink home and his vanish at the gate are a real despawn (ForcedDespawn and DisappearAndDie kill and remove him, `ws:340-345`, `esc:252-283`), not a "
    "Respawn of a living creature, so the client sees `gone` and, at the respawn, `seen`. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "Both cards use Tapoke, so on one world they run one after the other: wl-diplomat first (it ends with him blinked home in 2 s and the respawn delay "
    "restored), then wl-diplomat-escape (its TS3 forbid falls only when that 2 s blink ran before it on the world; it ends with him back after his 300 s "
    "vanish, so either card can be rerun). `depends` holds the module, the rows updates 20261115000000 (SHEET R1), 20261115070000 (the friend's surrender and Tapoke kept in combat "
    "to the blink, FT6, FT8), 20261115110000 (Mikhail's gossip gate) and 20261117020000 (the rows of the module fixes: the refused accept fails 1249, the beaten "
    "Tapoke's aggro is silent, Mikhail's 4169 only at a respawn; no clause of these cards reaches a changed path) and the runner.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the inn), god mode, the premises and the AI read"
TRASH_WHY = ("Menethil is a friendly town: only town NPCs stand within 100 yd of the path (eight Menethil Sentries 1434, shopkeepers, the two NPCs of the quest; "
             "SHEET 1.2), all friendly to One, and every unit that fights One (Tapoke in the chase, his friend) is a subject")
KNOWN_FAILS = ("KNOWN FAILS: the rows updates 20261115000000 (R1, SHEET 8.2), 20261115070000, 20261115110000 and 20261117020000 are in `depends`, so the escort, the friend's "
               "surrender, the blink, Mikhail's gossip gate and the surrender's phases on millisecond timers run on the rows worlds (i3, w1) too; %s.")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, pre=""):
    """Hold the step until `secs` seconds after the stamp `var`; with no stamp (the act did not happen, rows today) the hold ends at once. `pre` runs in every tick."""
    return until("if not %s then return true end %sreturn GetTime() - %s >= %g" % (var, pre, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: ", plain=False):
    """`.npc info` on the server's selection ("Faction: N.\\nnpcFlags: N." in one reply, mangos_string 539). The Setup (a control step) waits for the reply;
    later steps use a plain wait (`plain`), so a pick that missed (the reply is then "select a creature") leaves the clause unjudged and does not stop the timeline."""
    if plain:
        return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), w(1.5), mark(tag + "e")]
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def pick_tap(every=0.5, mx=16):
    """Select Tapoke as a player: re-pick until the target's name holds Tapoke (a pick is a frame late)."""
    return [until("return trtpt()", every=every, mx=mx), w(0.3)]


def gps_read(tag, what):
    """`.gps` on the selected unit (the reply is parsed into trtGX / trtGY / trtGZ by the record)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5), mark(tag + "e")]


def unit_gps(tag, x, y, near, what):
    """`.gps` on the selected unit, its distance (2D) to a point as 'wl <tag> ok|off'."""
    return gps_read(tag, what) + [
        lua("if not (trtGX and trtGY) then return 'wl %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
            "if d <= %d then return 'wl %s ok d=' .. string.format('%%.1f', d) end return 'wl %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, near, tag, tag), what),
        w(1), mark(tag + "x")]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` on himself (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'wl %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'wl %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def fallback_go(cmd, cond, tag, why):
    """`.go ...` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'wl %s=fallback' end return 'wl %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def walk_legs(pts, c):
    return [walk(x, y, c if i == 0 else "the next leg") for i, (x, y) in enumerate(pts)]


def back_to_mikhail(tag):
    """The way back to 4 yd of Mikhail: One's distance read, and the named FALLBACK `.go creature` only if the walk was blocked."""
    return from_point(tag, M4[0], M4[1], "the premise that One stands at Mikhail again (a click needs 5.56 yd)") + \
        fallback_go(".go creature %d" % MIK_G, "not trtD or trtD > 8", tag + "f", "the walk did not bring One to Mikhail (a blocked leg): the one hop to him, then the player again")


def click_mikhail(c):
    return [click(MIK_G, c), w(1)]


def close_dialog(c):
    return [lua("return trtclose()", c), w(0.5)]


def wire_xy(p):
    """A point as the wire log writes a spline's end: x and y rounded to 0.1 (`wire.rs` coord)."""
    return "%.1f %.1f" % (p[0], p[1])


def pick_tapoke_alive(mk, mx, extra=""):
    """Re-pick Tapoke by name until a living one is the target (his return after a despawn)."""
    return until("local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) or UnitHealth('target') <= 0 then TargetByName(trtTN, true) return false end "
                 "%sreturn true" % extra, every=1, mx=mx, mk=mk,
                 c="Tapoke is selected again and alive (a pick by his full name), at most %d s" % mx)


def setup_tapoke(text):
    """The Setup of both cards: god mode, the hop to Mikhail and a walk to 4 yd of him (the start of every walk), Tapoke's premises (alive, at rest on his stool,
    within 15 yd and |dz| < 3 of One), the W2 read, GM off, and a wire forbid on the friend."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WL, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the mailbox watch, the fight tick"),
            lua("return trtwatch()", "the monster-say record, Tapoke's death lines, One's blows on him and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % MIK_G, "FALLBACK, setup: the one hop to Mikhail in the Deepwater Tavern (no game_tele names the inn)"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += [walk(M4[0], M4[1], "One steps off Mikhail's own spot to 4 yd of him: the click and every walk out start here")]
    acts += [lua("TargetByName(trtTN, true) return 'wl pre'", "Tapoke by his full name (a frame late)"), w(0.5),
             lua("local n = UnitName('target') if not (n and string.find(n, 'Tapoke', 1, true)) or UnitHealth('target') <= 0 then "
                 "SendChatMessage('.respawn', 'SAY') return 'wl respawn=fallback' end return 'wl respawn=none'",
                 "FALLBACK, setup, recorded: a Tapoke who is dead or not there (an earlier run's kill: his spawn's 300 s) is brought back by `.respawn`: it acts on the "
                 "server's selection (his corpse) and with none it respawns the dead the player sees; a Tapoke alive but away (an escort not over) is left to the premises"),
             w(3)]
    acts += pick_tap()
    acts += lread("v0", "return trtunit()", "Tapoke: selected, alive, out of combat (the client's read)")
    acts += gps_read("gt", "Tapoke's own place, the premise that he stands on his stool")
    acts += [lua("trtTX = trtGX trtTY = trtGY trtTZ = trtGZ return 'wl tapoke gps'", "Tapoke's place is kept"), SELF, w(0.5)]
    acts += gps_read("gs", "One's own place, the premise that Tapoke is within 15 yd")
    acts += [lua("if not (trtTX and trtGX) then return 'wl near=noread' end local d = math.sqrt((trtTX - trtGX) ^ 2 + (trtTY - trtGY) ^ 2) "
                 "local dz = math.abs(trtTZ - trtGZ) local r = math.sqrt((trtTX - (%.2f)) ^ 2 + (trtTY - (%.2f)) ^ 2) "
                 "return (d <= 15 and dz < 3 and 'wl near=ok' or 'wl near=off') .. ' d=' .. string.format('%%.1f dz=%%.1f', d, dz) .. "
                 "(r <= 3 and ' wl rest=ok' or ' wl rest=off') .. string.format(' r=%%.1f', r)" % (T_AT[0], T_AT[1]),
                 "Tapoke is within 15 yd and |dz| < 3 of One and on his stool (3 yd of his spawn)"), w(1), mark("npe")]
    acts += pick_tap()
    acts += npc_info("ni", "his flags and faction before the accept (TS1: the faction is recorded, not judged)")
    acts += aiinfo_read("ai", "the selected Tapoke")
    acts += [lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5)]
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("wl unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Tapoke is alive and out of combat (faction 123 / 11 is friendly to the Alliance, `w0510:6085`); otherwise an earlier run's escort, a pull or a corpse "
                   "is there and the card cannot be judged"),
           E("wl near=ok", "lua", after="gs", before="npe", mn=1, premise=True,
             quote="Tapoke stands within 15 yd and |dz| < 3 of One (Mikhail 9432 and Tapoke 10873 are 14.3 yd apart, `cre`; One is 4 yd from Mikhail); otherwise the hop or the "
                   "step landed elsewhere and the card cannot be judged"),
           E("wl rest=ok", "lua", after="gs", before="npe", mn=1, premise=True,
             quote="Tapoke stands on his stool, within 3 yd of his spawn (%.2f, %.2f) (`cre:57`); otherwise an earlier escort is not over (he is back 300 s after a vanish) and the card cannot be judged" % T_AT),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest Tapoke gives 1250 (npc flags 2, `w0510:6085`); otherwise an earlier run's escort is not over and the card cannot be judged"),
           E("Faction: ", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="TS1: his faction at rest is read and recorded in the chat log, not judged (11 on C++ by `ws:229`, 123 on rows by `w0510:6085`: module defect 1, D9)")]
    chk += aiinfo_checks("ai", CLS_TAPOKE, "Tapoke", "AggressorAI from his template today (ai_name ''), CreatureEventAI from the rows package")
    chk.append(F("seen %d " % FR_E, "wire", after="s0", before="su", premise=True,
                 quote="no Slim's Friend is seen from the Setup's start to its end: nothing summons him before the fight (FT1); otherwise an earlier run's friend is "
                       "still there and the card cannot be judged; a `.gps` reply is inside the window"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_step():
    """GG1: the accept by Mikhail's own dialog (`.quest add` passes no giver, so no hook). The step is lean: Tapoke's first move comes 0.75 s after the accept and he
    is at the mailbox about 8.4 s after it, and One needs about 5.5 s to the stand, so every read of the accept is made on the way (the Walk step)."""
    acts = [lua("trtAcc = nil trtP3 = nil trtBuf = nil return trtwatch()", "the record is armed afresh at the accept (no earlier run's clock is left)")]
    acts += click_mikhail("the player's click on Mikhail opens his quest dialog (a quest giver with 1249 to give, `rel:7796`; one quest opens its details at once, `Player.cpp:14523`)")
    acts += lread("dd", "return trtdlg()", "GG1: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_DIP, every=1, mx=10, mk="acc",
                   c="the player presses Accept on 1249 \"The Missing Diplomat\" (the clock trtAcc is the accept: Mikhail's hook runs at it); the step ends here")]
    chk = [E("wl dlg=%s" % QT_DIP, "lua", after="dd", before="dde", mn=1,
             quote="GG1: with 1248 rewarded and Tapoke at home Mikhail's click opens the quest dialog of 1249 at once (his plain quest menu, `ws:490-495`, the one-quest auto-open of "
                   "`Player.cpp:14523`; the gossip, greeting and detail panels all read the title; benilla, unverified); equal on both")]
    return Step("Accept", "One accepts 1249 through Mikhail's dialog: the details open at once (GG1)", acts, chk, timeout=90)


def walk_step(atk):
    """DP4: One walks out (run mode) to the stand S, 4 yd east of point 3 on Tapoke's way, the last leg from the east so that One faces west, the way he comes;
    the accept and the quest log are read on the way. Then Tapoke is picked and watched every 0.25 s: the first tick that finds him attackable is the mark p3
    (`trtflip`); with `atk` the swing starts in that tick (he runs past One at 7 yd/s, so the step ends there and the Fight follows at once)."""
    acts = [lua("trtP3 = nil trtBuf = nil trtNI = nil return 'wl walk armed'", "no earlier read of his place is left")]
    acts += [walk(L1[0], L1[1], "DP4: One walks (run mode) out of the bar to the stand: the first leg to the inn door (his point 0)"),
             mark("ap"),
             lua("return (trtAcc and 'wl accept=pressed' or 'wl accept=none') .. ' ' .. trtq('%s')" % QT_DIP,
                 "the accept and the quest log's 1249, read on the way (no wait: the walk goes on)"),
             walk(L2[0], L2[1], "the next leg: the street door (his point 2)"),
             walk(S_E[0], S_E[1], "the next leg: 4 yd past the stand"),
             walk(S_AT[0], S_AT[1], "the last leg back west to the stand: One stops facing west, the way Tapoke comes"),
             mark("wk")]
    acts += [until("return trtflip(%s)" % ("true" if atk else "false"), every=0.25, mx=120, mk="p3",
                   c="DP5: Tapoke picked and watched every 0.25 s: the first tick that finds him attackable (faction 189 at point 3) is the mark p3, at most 30 s; "
                     + ("the swing starts in the same tick within 9.9 yd" if atk else "no attack: One only watches")), mark("p3x")]
    chk = [E("wl accept=pressed", "lua", after="ap", before="wk", mn=1, premise=True,
             quote="the dialog's Accept was pressed (the flow's own read); otherwise the accept was not played and the step cannot be judged"),
           E("wl q=open", "lua", after="ap", before="wk", mn=1, premise=True,
             quote="1249 is in the quest log and neither complete nor failed after the accept (`w0507:2159`, Alliance, 1248 rewarded by the Setup); otherwise the accept did not happen"),
           E("move %d walk to %s" % (TAP_E, wire_xy(P3)), "wire", after="s2", before="p3x", mn=1, any_=["move %d ?walk to %s" % (TAP_E, wire_xy(P3))],
             quote="DP4: he walks his points 0-3 out of the inn without waits (`swp`, `ws:196`, `esc:248-305`): the spline to the mailbox, point 3 (%.2f, %.2f), sent at "
                   "point 2 about 6 s after the accept, is on the wire from the step's start to the end of the watch; D2: rows keep him on his stool (R1)" % P3)]
    return acts, chk


def P_P3(tag):
    return E("wl p3=ok", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="he reached the mailbox in the Walk step (the client found him attackable, faction 189); otherwise (rows today) there is no escort and the step cannot be judged")


def P_B():
    return E("wl b=set", "lua", after="fr", before="fre", mn=1, premise=True,
             quote="the surrender was seen in the Fight step: the friend's line 5828 (the monster-say record) or Tapoke alive and no longer attackable after One's blows "
                   "(faction 35); otherwise there is no surrender to judge")


def P_T2():
    return E("wl t2=set", "lua", after="l2", before="l2e", mn=1, premise=True,
             quote="the line 1744 was heard in the Beaten step; otherwise there is no blink home to judge")


def P_HOME():
    return E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_DIP, "chat", after="hs", before="hse", mn=1, premise=True,
             quote="the server holds 1249 as COMPLETE and not yet rewarded after the blink home (the Home step's read; rows read INCOMPLETE); otherwise there is nothing to turn in")


# ---------------------------------------------------------------------------------------------------------------------------------------- wl-diplomat
def card_diplomat():
    setup = setup_tapoke("Setup: god mode, one hop to Mikhail, Tapoke's place, flags and faction before the accept and his AI class read (W2)")
    accept = accept_step()
    wacts, wchk = walk_step(True)
    walk_s = Step("Walk", "Tapoke walks out of the inn to the mailbox without a stop (DP4); One waits at the stand and swings as he turns attackable", wacts, wchk, timeout=90)

    # Fight: One holds melee on him from the mailbox, the friend comes, the faction read, the surrender line; then the friend leaves.
    acts = [lua("trtNI = nil trtF = nil trtFB = nil trtB = nil trtSur = nil return 'wl fight armed'", "the fight's clocks are armed afresh (the first blow of the Walk's swing is kept)"),
            A({"melee": True}, "the player holds melee on Tapoke: turned to him and within reach (the swing is restarted by the fight tick)"),
            until("if not trtP3 then return true end trtfw() return trtHit1 ~= nil or GetTime() - trtP3 >= 3", every=0.25, mx=24, mk="f",
                  c="FT1-FT3, DP1, DP5: the fight tick asks `.npc info` once, re-picks Tapoke and starts the swing within 9.9 yd until a combat-log blow names him, at most 3 s after the mailbox"),
            lua("if trtP3 and not trtHit1 then SendChatMessage('.aoedamage 50 30', 'SAY') trtFB = (trtFB or 0) + 1 end trtF = trtHit1 or GetTime() "
                "return 'wl fallback aoe=' .. tostring(trtFB or 0)",
                "FALLBACK, named (SHEET decision 7, radius widened): `.aoedamage 50 30` hits the player's valid targets only (the neutral Tapoke), when no blow landed 3 s after the "
                "mailbox; the count is recorded"),
            w(1)]
    acts += [until("if not trtP3 then return true end trtfw() trtsur() return trtsaid('5828') or trtSur ~= nil or GetTime() - trtF >= 60", every=0.5, mx=130, mk="b",
                   c="the fight goes on (the swing restarted while no blow names him) until the surrender: the line 5828 is heard or Tapoke, alive, is no longer "
                     "attackable (faction 35), at most 60 s after the first blow; the hold ends there, before it can walk to another target"),
             lua("if trtP3 and not trtsaid('5828') and not trtSur then SendChatMessage('.damage 2000', 'SAY') trtFB = (trtFB or 0) + 10 end "
                 "return 'wl fallback dmg=' .. tostring(trtFB or 0)",
                 "FALLBACK, named: `.damage 2000` on the server's selection (Tapoke, re-picked by the tick) only when no surrender (line or faction) came 60 s after the first "
                 "blow: above his health, so his clamp makes it the surrender (`ws:389`); never after a surrender (he is mortal again 12 s after it); the count is recorded"),
             until("if not trtP3 then return true end trtfw() trtsur() return trtsaid('5828') or trtSur ~= nil", every=0.5, mx=8, c="the surrender, up to 4 s after the fallback"),
             A({"melee": False}, "the hold ends and the swing stops"), w(0.5),
             lua("if trtsurat() then return trtbwon('%s') end return 'wl watch=idle'" % QT_DIP,
                 "the blink watch is armed at the surrender (Tapoke stays the target): his health and the quest log are sampled every 0.25 s from here on")]
    acts += lread("fr", "trtB = trtsurat() return trtsayat('5827', trtF, -1, 3.5) .. ' ' .. trtsayat('5828', trtF, 0, 70) .. ' ' .. "
                        "(trtB and 'wl b=set' or 'wl b=none') .. ' wl sur=' .. (trtSur and string.format('%.1f', trtSur - trtF) or 'none') .. ' ' .. (trtP3 and 'wl p3=ok' or 'wl p3=none') .. ' ' .. trtseq() .. ' ' .. trtspells() .. ' ' .. tostring(trtBuf)",
                  "FT2, FT6 and the premises in one read (a 1 s window): 5827 and 5828 in seconds from the first blow, the surrender seen (the line or the faction) and the "
                  "seconds of its faction tick from the first blow, the mailbox seen; FT11 / FT4 / DP3 records: "
                  "the order of the lines, the spells and blows counted, his buffs at the first pick")
    acts += [until("if not trtB then return true end return trtsaid('1743')", every=0.5, mx=24, mk="t1",
                   c="the line 1743 \"No need to get all violent\" is heard (the friend is unsummoned with it), at most 12 s after the surrender"),
             w(4), mark("fe")]
    chk = [P_P3("fr"),
           E("npcFlags: 0.", "chat", after="s3", before="fe", mn=1,
             quote="DP1: the escort cleared his npc flags at the accept (`ws:430-458`, `esc:513`): the `.npc info` of the fight's first tick says \"npcFlags: 0.\"; D1: rows keep 2 (R1)"),
           E("Faction: 189.", "chat", after="s3", before="fe", mn=1,
             quote="DP5: at the mailbox he turns to faction 189 (`ws:242-247`): the `.npc info` of the fight's first tick, at the mailbox, says \"Faction: 189.\"; D2: rows keep 123 (R1)"),
           E("seen %d " % FR_E, "wire", after="s3", before="b", mn=1,
             quote="FT1: attacked, he casts Call Friends: Slim's Friend 4971 is summoned beside him and seen by One (`ws:262-269`, `st:12724`); D3: rows summon none (R1)"),
           E("attack start by %d on " % FR_E, "wire", after="s3", before="b", mn=1,
             quote="FT3: the friend attacks his owner's attacker, One (`ws:138-152`); D3: rows summon none (R1)"),
           E("wl say5827=ok", "lua", after="fr", before="fre", mn=1,
             quote="FT2: with the cast taken and the escort on he says 5827 \"... on now\", from 1 s before to 3.5 s after the first blow (`ws:271-272`, `bt:49`; benilla, unverified); D3"),
           E("wl say5828=ok", "lua", after="fr", before="fre", mn=1,
             quote="FT6: below 20 % the friend stops and says 5828 \"... way more than ...\" (`ws:389-403`, `bt:49`; benilla, unverified), within 70 s of the first blow; D4"),
           E("gone %d " % FR_E, "wire", after="b", before="fe", mn=1,
             quote="FT7: Slim's Friend is unsummoned 2 s after the surrender, with the line 1743 (`ws:297-319`); One's client drops him about 2 s after that line (C++ "
                   "w2-20261114-180101: 1743 at 18:02:36.5, `gone 4971` at 18:02:38.5), so the window runs from the surrender to 4 s after 1743; D4")]
    s_fight = Step("Fight", "One fights Tapoke at the mailbox: faction 189, his friend comes and attacks, he says 5827, the friend surrenders for him with 5828 and leaves "
                   "(DP1, DP5, FT1-FT3, FT6, FT7)", acts, chk, timeout=150)

    # Beaten: faction 35, he stays alive, 1249 still open, the lines 1743 and 1744, the credit and the blink home.
    acts = [lua("trtB = trtsurat() if trtB and not trtBWon then trtbwon('%s') end if StopAttack then StopAttack() end return 'wl beaten'" % QT_DIP,
                "the fight is over: the swing ends, Tapoke stays the target and the blink watch runs (armed here if the Fight did not)"), w(0.5)]
    acts += [walk(L2[0], L2[1], "One steps back to the street door (his point 2), 22 yd from Mikhail: well inside the 40 yd of a say (`ListenRange.Say`), so he "
                                "hears 4169 at the respawn; the walk comes first, so no read's length can keep him away")]
    acts += pick_tap()
    acts += [mark("qs"), lua("SendChatMessage('.quest status %d ' .. UnitName('player'), 'SAY') return 'wl status'" % Q_DIP,
                             "FALLBACK, a GM read: FT7, 1249 is still open after the surrender (One by name: the selection stays Tapoke's; the credit comes 12 s "
                             "after the surrender, this read about 8 s after it)"), w(2), mark("qse")]
    acts += npc_info("fn", "FT5: his faction after the surrender", plain=True)
    acts += lread("al", "return trtalive()", "FT5: Tapoke is alive after the surrender (the client's health read)")
    acts += [until("if not trtB then return true end return trtsaid('1744')", every=0.5, mx=24, mk="t2",
                   c="the line 1744 \"notes from the job\" is heard, at most 12 s after this point (the blink watch samples his health meanwhile)")]
    acts += lread("l2", "return trtsayat('1743', trtB, 1, 4.5) .. ' ' .. trtsayat('1744', trtSay['1743'], 3, 6.5) .. ' ' .. (trtSay['1744'] and 'wl t2=set' or 'wl t2=none') .. "
                        "' wl nodeath=' .. ((trtTD or 0) == 0 and 'ok' or 'died')",
                  "FT7: 1743 from the surrender and 1744 from 1743 in seconds, the premise of the later steps, FT5: no \"Jahn dies\" line in the combat log (one read)")
    acts += [until("if not trtSay['1744'] then return true end return trtH ~= nil", every=0.5, mx=60, mk="h",
                   c="the blink watch has seen 1249 complete in the quest log (the credit comes with the blink home), at most 30 s"),
             hold_until("trtH", 20, every=0.5, mx_extra=20),
             mark("bz")]
    acts += lread("hq", "trtbwoff() return trtq('%s') .. ' ' .. ((trtH and trtSay['1744'] and trtH - trtSay['1744'] >= 5 and trtH - trtSay['1744'] <= 7.5) and 'wl hdt=ok' or 'wl hdt=off') "
                        ".. ' dh=' .. ((trtH and trtSay['1744']) and string.format('%%.1f', trtH - trtSay['1744']) or 'none') "
                        ".. ' ' .. trtsayat('4169', trtSay['1744'], 7, 12) .. ' wl blink=' .. ((trtJmp and trtH and trtJmp - trtH >= 2 and trtJmp - trtH <= 4.5) and 'jump' or 'none') "
                        ".. ' dt=' .. ((trtJmp and trtH) and string.format('%%.1f', trtJmp - trtH) or 'none') .. string.format(' hp=%%.0f', trtHP or -1)" % QT_DIP,
                  "FT7 / TS2 / FT8: the blink watch ends; the quest log's 1249 complete, the seconds from 1744 to the credit (5-7.5), the line 4169 from 1744 (7-12) "
                  "and the health jump of the respawn in seconds from the credit (2-4.5)")
    chk = [P_B(),
           E("Faction: 35.", "chat", after="fn", before="fne", mn=1,
             quote="FT5: after the surrender he is on faction 35, friendly to all (`ws:384-414`): `.npc info` says \"Faction: 35.\"; D4: rows keep 123 and he dies (R1)"),
           E("wl alive=yes", "lua", after="al", before="ale", mn=1,
             quote="FT5: he surrenders and does not die (the blow set to 0, the health stays above 0, `ws:389-391`); D4: rows (R1)"),
           E("wl nodeath=ok", "lua", after="l2", before="l2e", mn=1,
             quote="FT5: no \"Jahn dies\" line in the combat log (only the death line is counted, not \"You have slain\"): the module's surrender stops the fight at low health"),
           E("Quest ID: %d - [INCOMPLETE] - Rewarded: No" % Q_DIP, "chat", after="qs", before="qse", mn=1,
             quote="FT7: the surrender alone does not complete 1249: about 8 s after it the server still holds it INCOMPLETE (the credit comes 12 s after the surrender, `ws:335-345`)"),
           E("wl say1743=ok", "lua", after="l2", before="l2e", mn=1,
             quote="FT7: 1743 \"No need to get all violent\" 1-4.5 s after the surrender (`ws:297-314`, `bt:49`; benilla, unverified); D4"),
           E("wl say1744=ok", "lua", after="l2", before="l2e", mn=1,
             quote="FT7: 1744 \"notes from the job\" 3-6.5 s after 1743 (`ws:315-334`, `bt:49`; benilla, unverified); D4"),
           E("wl q=complete", "lua", after="hq", before="hqe", mn=1,
             quote="FT7: the surrender ends with the credit for 1249 and the quest log reads it complete (`ws:335-345`, GroupEventHappens); D5: rows complete nothing (R1)"),
           E("wl hdt=ok", "lua", after="hq", before="hqe", mn=1,
             quote="FT7: the credit comes 6 s after the line 1744 (`ws:335-345`): the blink watch, polling the quest log every 0.25 s from the surrender, sees it "
                   "5-7.5 s after 1744 as heard (both reach One on the same connection; C++ w2-20261115-002509 and rows w1-20261115-002509 put the respawn, 3 s "
                   "after the credit, 8.8 and 9.0 s after 1744); D5"),
           E("wl say4169=ok", "lua", after="hq", before="hqe", mn=1,
             quote="TS2: Mikhail says 4169 \"commotions died down\" when Tapoke is back: at his respawn, 9 s after 1744 (the credit 6 s after 1744, the despawn 1 s "
                   "later, the respawn 2 s after that, `ws:232-235`, `ws:335-345`, `bt:49`; benilla, unverified), so 7-12 s after the line 1744 as heard (C++ "
                   "w2-20261115-002509: 8.8 s); One waits at the street door, 22 yd from him; D5"),
           E("wl blink=jump", "lua", after="hq", before="hqe", mn=1,
             quote="FT8: the blink home is a despawn and a respawn: ForcedDespawn(1000) kills him and the spawn's 2 s delay brings him back whole (`ws:340-345`, "
                   "`Creature.cpp` JUST_ALIVED), so his health, low since the surrender, rises by 40 points or more in one sample of the blink watch 2-4.5 s after "
                   "the credit it saw (3 s: C++ w2-20261115-002509 `hp+ 4962 1407/1407 (+701)` 8.8 s after 1744; a regeneration tick gives at most a third, "
                   "`Creature::RegenerateHealth`, and one fits before the despawn: 237 -> 706 there). One's client keeps the object over the 2 s blink: no gone or "
                   "seen comes (C++ w2-20261114-180101); D5")]
    s_beat = Step("Beaten", "Tapoke surrenders: faction 35, he stays alive, 1249 still open, he says 1743 and 1744, 1249 completes and he blinks home (FT5, FT7, FT8, TS2)",
                  acts, chk, timeout=150)

    # Home: One walks back, he is on his stool as a quest giver.
    acts = [lua("return trtbwoff()", "the blink watch is off (the Beaten step's last read ends it; this one if that step stopped early)")]
    acts += walk_legs([L1, M4], "One walks back to the bar, first leg: the inn door (his point 0)")
    acts += back_to_mikhail("hb")
    acts += [pick_tapoke_alive("rs", 40), w(1)]
    acts += unit_gps("hg", T_AT[0], T_AT[1], 3, "TS2 / FT8: Tapoke is back within 3 yd of his spawn")
    acts += npc_info("hf", "FT8: his npc flags after the blink home", plain=True)
    acts += status_read("hs", Q_DIP, "the server holds 1249 as COMPLETE and not yet rewarded")
    chk = [P_T2(),
           E("wl hg ok", "lua", after="hg", before="hgx", mn=1,
             quote="FT8: Tapoke is back within 3 yd of his spawn (%.2f, %.2f) (`cre:57`): the place, beside the health jump of the respawn (Beaten)" % T_AT),
           E("npcFlags: 2.", "chat", after="hf", before="hfe", mn=1,
             quote="FT8: back on his stool he is a quest giver again, npc flags 2 (`esc:252-283`, `w0510:6085`); D5"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_DIP, "chat", after="hs", before="hse", mn=1,
             quote="FT7: the server holds 1249 as COMPLETE, not yet rewarded (`.quest status`, `Commands.cpp:4276`); D5")]
    s_home = Step("Home", "One walks back to the bar: Tapoke is on his stool, a quest giver again, and 1249 is complete (FT7, FT8)", acts, chk, timeout=150)

    # Turn-in.
    acts = click_mikhail("the player's click on Mikhail with 1249 complete opens the progress or reward panel")
    acts += [until("local r = trtturnin('%s') return r == 'reward'" % QT_DIP, every=2, mx=10, mk="r",
                   c="the player completes the quest and takes the reward (progress panel, then the reward panel)"), w(2)]
    acts += status_read("q3", Q_DIP, "Q3: the server holds 1249 rewarded")
    chk = [P_HOME(),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_DIP, "chat", after="q3", before="q3e", mn=1,
             quote="Q3: Mikhail takes 1249 (`rel:1630`) and the server holds it rewarded (`.quest status`, `Commands.cpp:4276`); D5")]
    s_turn = Step("Turn-in", "One hands 1249 in to Mikhail (Q3)", acts, chk, timeout=90)

    # Chain: 1250 from Tapoke, back to Mikhail, 1264 opens.
    acts = walk_legs([L1, T4], "One walks to Tapoke, first leg: the door side of the bar")
    acts += from_point("cb", T_AT[0], T_AT[1], "the premise that One stands at Tapoke (a click needs 5.56 yd)")
    acts += fallback_go(".go creature %d" % TAP_G, "not trtD or trtD > 9", "cbf", "the walk did not bring One to Tapoke (a blocked leg): the one hop, then the player again")
    acts += [click(TAP_G, "the player's click on Tapoke opens his quest dialog (1250)"), w(1),
             until("local r = trtaccept('%s') return r == 'accepted'" % QT_DIP, every=2, mx=10, mk="c1",
                   c="the player presses Accept on 1250 (the same title)"), w(1)]
    acts += lread("c2", "return trtq('%s')" % QT_DIP, "1250 is in the quest log")
    acts += close_dialog("the dialog closes")
    acts += walk_legs([L1, M4], "One walks back to Mikhail, first leg: the door side of the bar")
    acts += back_to_mikhail("cm")
    acts += click_mikhail("the player's click on Mikhail with 1250 complete opens the progress or reward panel")
    acts += [until("local r = trtturnin('%s') return r == 'reward'" % QT_DIP, every=2, mx=10, mk="c",
                   c="the player completes the quest and takes the reward"), w(2)]
    acts += status_read("q4", Q_CHAIN, "Q4: the server holds 1250 rewarded")
    acts += lread("dq", "return trtdlg()", "Q5: a record, not judged: Mikhail's dialog after the turn-in (1264 may open at once)")
    acts += close_dialog("the dialog closes")
    chk = [P_HOME(),
           E("wl q=open", "lua", after="c2", before="c2e", mn=1, premise=True,
             quote="1250 is in the quest log after the accept; otherwise Tapoke gave no quest and the step cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_CHAIN, "chat", after="q4", before="q4e", mn=1,
             quote="Q4: Tapoke gives 1250 and Mikhail takes it (`rel:7795`, `rel:1631`; it needs no kill: the dialog's own completion) and the server holds it rewarded "
                   "(`.quest status`, `Commands.cpp:4276`); D5")]
    s_chain = Step("Chain", "Tapoke gives 1250 and Mikhail takes it (Q4, Q5)", acts, chk, timeout=200)

    steps = finish(setup, [accept, walk_s, s_fight, s_beat, s_home, s_turn, s_chain])
    add("wl-diplomat", "The-Missing-Diplomat",
        "Wetlands: One takes 1249 from Mikhail, Tapoke walks to the mailbox, fights, surrenders and blinks home, and the chain 1250 follows (W2, GG1, DP1, DP4, DP5, FT1-FT8, TS2, Q3-Q5)",
        steps, 200, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, GG1, DP1, DP4, DP5, FT1-FT8, TS1, TS2, Q3-Q5 (SHEET 5: Setup, Accept, Walk, Fight, Beaten, Home, Turn-in, Chain; Mikhail 9432, Tapoke 10873). FALLBACKs: "
            "the hop to Mikhail, god mode, `.respawn` for a Tapoke dead or not there at the Setup, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), `.aoedamage 50 30` and `.damage 2000` in the fight (named, counted in the "
            "record) and a `.go creature` only if a walk is blocked. " + (KNOWN_FAILS % "none: every judged step is expected green on both modes") +
            " The Fight, Beaten, Home, Turn-in and Chain steps wait on p3 and fall to \"nelze posoudit\" by their premises when the escort does not start (p3 unset, no 5828, no 1744, 1249 INCOMPLETE). "
            "The Walk ends at the tick that sees Tapoke turn attackable and the Fight follows at once (he runs past the stand at 7 yd/s), so DP1 and DP5 are read in the Fight's "
            "first tick (one `.npc info`: \"Faction: 189.\" and \"npcFlags: 0.\") and the friend's leave (FT7) closes the Fight. The INCOMPLETE of 1249 is a judged FT7 clause "
            "read about 8 s after the surrender (a premise would hide an early credit). The blink home is judged in Beaten by his health's jump to full (the respawn; the client "
            "keeps the object over the 2 s blink, so no gone or seen comes) and the place in Home. A blink watch (a frame's OnUpdate, armed at the surrender) samples "
            "his health and the quest log every 0.25 s whatever the step does, so the credit's time (FT7) and the jump (FT8) do not wait on the reads or the walk; "
            "Beaten walks to the street door first, then reads, and no read after the surrender selects anyone but Tapoke (`.quest status` names One). The Fight ends at the surrender, the line 5828 or the client's "
            "first tick that finds him alive and no longer attackable, so the fallback `.damage 2000` never lands after a surrender. Module defects are notes: no clause reads them. About 3.5 min. RERUN: he is back on his stool after the blink with the respawn delay "
            "restored; abandon nothing. Not covered: U / E rows."])


# ---------------------------------------------------------------------------------------------------------------------------------------- wl-diplomat-escape
def card_escape():
    setup = setup_tapoke("Setup: god mode, one hop to Mikhail, Tapoke's place, flags and faction before the accept and his AI class read (W2)")
    accept = accept_step()
    wacts, wchk = walk_step(False)
    wacts = wacts + npc_info("fn", "DP1, DP5: his npc flags and faction at the mailbox (rows: at the watch's end; GM mode stays off: the command asks the account's level)", plain=True)
    wacts += lread("p3r", "return (trtP3 and trtAcc and 'wl p3=ok dt=' .. string.format('%.1f', trtP3 - trtAcc) or 'wl p3=none') .. ' ' .. tostring(trtBuf)",
                   "the premise of the later steps: the mailbox seen, with its seconds from the accept (a record: SHEET 7.2) and his buffs at the first pick (DP3, a record)")
    wchk = wchk + [
        E("npcFlags: 0.", "chat", after="fn", before="fne", mn=1,
          quote="DP1: the escort cleared his npc flags at the accept (`ws:430-458`, `esc:513`): `.npc info` at the mailbox says \"npcFlags: 0.\"; D1: rows keep \"npcFlags: 2.\" (R1)"),
        E("Faction: 189.", "chat", after="fn", before="fne", mn=1,
          quote="DP5: at the mailbox he turns to faction 189 (`ws:242-247`): `.npc info` says \"Faction: 189.\"; D2: rows keep 123 (R1)"),
        E("move %d run to %s" % (TAP_E, wire_xy(PTS[0])), "wire", after="s2", before="p3re", mn=1, any_=["move %d ?run to %s" % (TAP_E, wire_xy(PTS[0]))],
          quote="DP5: from the mailbox he runs: the spline to point 4 (%.2f, %.2f) is a run (`ws:242-247` SetRun, `swp`); D2: rows keep him on his stool (R1)" % PTS[0])]
    walk_s = Step("Walk", "Tapoke walks out of the inn to the mailbox without a stop, turns to faction 189 and runs (DP1, DP4, DP5)", wacts, wchk, timeout=90)

    # Run: One follows to point 7; he runs to the gate, the quest fails and he vanishes.
    acts = [lua("trtG = nil return 'wl run armed'", "no earlier read is left")]
    acts += walk_legs(PTS, "One follows Tapoke on foot (run mode, never attacking) along his path, points 4-7, first leg")
    acts += [until("if not trtP3 then return true end if trtq('%s') == 'wl q=failed' then trtG = GetTime() return true end return false" % QT_DIP, every=0.5, mx=60, mk="g",
                   c="the quest log reads 1249 failed: the gate, point 9 (he fails it there and vanishes at once), at most 30 s after One's last leg")]
    acts += status_read("fs", Q_DIP, "DP7: the server holds 1249 as FAILED")
    acts += lread("sy", "return trtyes('5827') .. ' ' .. trtyes('5828') .. ' ' .. trtyes('1743') .. ' ' .. (trtG and 'wl g=set' or 'wl g=none')",
                  "no fight line was said on the way, and the premise of the Respawn step (the gate seen)")
    acts += gps_probe("rg") + [mark("rge")]
    chk = [P_P3("p3r"),
           E("move %d run to %s" % (TAP_E, wire_xy(P9)), "wire", after="s3", before="rge", mn=1, any_=["move %d ?run to %s" % (TAP_E, wire_xy(P9))],
             quote="DP6: he runs points 4-9 to the gate (`swp`, `ws:193`): the spline from point 8 to the gate, point 9 (%.2f, %.2f), is on the wire (One follows within 60 yd); "
                   "D6: rows (R1)" % P9),
           E("Quest ID: %d - [FAILED]" % Q_DIP, "chat", after="fs", before="fse", mn=1,
             quote="DP7: at the gate the escort fails the quest (`ws:249-257`, `Player.cpp:15994-16008`): the server holds 1249 as FAILED (`.quest status`, `Commands.cpp:4276`); D6: rows (R1)"),
           E("gone %d " % TAP_E, "wire", after="g", before="rge", mn=1,
             quote="DP8: at the path's end he vanishes: DisappearAndDie kills and removes him (`esc:252-283`), so One's client destroys him (the window starts 2 s before the "
                   "failed quest was seen); D6"),
           E("wl said5827=no", "lua", after="sy", before="sye", mn=1,
             quote="no fight: the line 5827 was not said on the way"),
           E("wl said5828=no", "lua", after="sy", before="sye", mn=1,
             quote="no fight: the line 5828 was not said on the way"),
           E("wl said1743=no", "lua", after="sy", before="sye", mn=1,
             quote="no fight: the line 1743 was not said on the way"),
           F("seen %d " % FR_E, "wire", after="s3", before="rge",
             quote="no friend is summoned when nobody fights him; a `.gps` reply is inside the window"),
           F("seen %d " % TAP_E, "wire", after="g", before="rge",
             quote="TS3: he stays away after the vanish (the start of the g..g+60 forbid; the Gate step holds the rest); a `.gps` reply is inside the window")]
    s_run = Step("Run", "One follows Tapoke toward the gate: he runs there, 1249 fails and he vanishes (DP6, DP7, DP8)", acts, chk, timeout=150)

    # Gate: the quest is abandoned, Mikhail's dialog offers none, the 58 s forbid.
    acts = walk_legs([PTS[2], PTS[1], PTS[0], S_AT, L2, L1, M4], "One walks back to the bar, the way he came, first leg: point 6")
    acts += back_to_mikhail("gb")
    acts += [lua("return trtabandon('%s')" % QT_DIP, "the player abandons the failed 1249"), mark("ab"), w(2)]
    acts += lread("qa", "return trtq('%s')" % QT_DIP, "the premise that 1249 is gone from the quest log")
    acts += click_mikhail("the player's click on Mikhail: his dialog after the failed escort")
    acts += lread("gq", "return trtgate()", "GG2: Mikhail's dialog offers no quest (the text 1713, `ws:471-478`)")
    acts += close_dialog("the dialog closes")
    acts += [hold_until("trtG", 58, mk="gh")]
    acts += gps_probe("gp") + [mark("gpe")]
    chk = [
           E("wl q=absent", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="1249 is not in the quest log after the abandon; otherwise the gate dialog cannot be judged"),
           E("wl gate=gossip avail=0", "lua", after="gq", before="gqe", mn=1, any_=["wl gate=greeting avail=0"],
             quote="GG2: while Tapoke is away Mikhail offers no quest: a gossip window with none (the text 1713, `ws:471-478`; the gossip list gives two values per quest) "
                   "or an empty greeting; rows: menu 1150070's text 1713 under the gate 1150066 and its quest giver option under the gate reversed 1150067, update 20261115110000, D8 closed"),
           F("seen %d " % TAP_E, "wire", after="s4", before="gpe",
             quote="TS3: he stays away for his 300 s despawn: no sighting from the step's start to g + 58 s (`ws:199`, `ws:227`: the 2 s of a blink is not kept; a `.gps` reply "
                   "is inside the window); rows: the failure script 1150021 despawns him and the spawn's 300 s stand (R1)")]
    s_gate = Step("Gate", "One abandons the failed quest: Mikhail offers none and Tapoke stays away (GG2, TS3)", acts, chk, timeout=200)

    # Respawn: back after 300 s.
    acts = [lua("trtRS = nil return 'wl respawn armed'", "the respawn clock is armed afresh"),
            hold_until("trtG", 280, mk="w0"),
            pick_tapoke_alive("rs", 62, extra="trtRS = trtRS or GetTime() "), w(2)]
    acts += pick_tap()
    acts += lread("r4", "return trtsayat('4169', trtRS, -3, 6)", "TS2: the line 4169 around the respawn")
    acts += npc_info("rf", "DP8: his npc flags after the respawn", plain=True)
    acts += click_mikhail("the player's click on Mikhail: the dialog after the respawn")
    acts += lread("gd", "return trtdlg()", "GG1: Mikhail offers 1249 again (a record, not judged)")
    acts += close_dialog("the dialog closes")
    chk = [E("wl g=set", "lua", after="sy", before="sye", mn=1, premise=True,
             quote="the gate was seen in the Run step (1249 failed in the quest log); otherwise there is no vanish to wait for and the step cannot be judged"),
           E("seen %d " % TAP_E, "wire", after="w0", within=70, mn=1,
             quote="DP8: after his 300 s vanish Tapoke is created again on his stool and seen by One (`cre:57`: respawn 300 s; the window g+278..g+348); D6"),
           E("npcFlags: 2.", "chat", after="rf", before="rfe", mn=1,
             quote="DP8: back on his stool he is a quest giver again, npc flags 2 (`esc:252-283`, `w0510:6085`); D6"),
           E("wl say4169=ok", "lua", after="r4", before="r4e", mn=1,
             quote="TS2: Mikhail says 4169 \"commotions died down\" within 3 s before to 6 s after Tapoke's return (`ws:232-235`, `bt:49`; benilla, unverified); D5")]
    s_resp = Step("Respawn", "After 300 s Tapoke is back on his stool, a quest giver again, and Mikhail says 4169 (DP8, TS2)", acts, chk, timeout=420)

    steps = finish(setup, [accept, walk_s, s_run, s_gate, s_resp])
    add("wl-diplomat-escape", "The-Missing-Diplomat",
        "Wetlands: One follows Tapoke to the gate, the escort fails 1249, Mikhail offers nothing and Tapoke is back after 300 s (W2, GG1, GG2, DP1, DP4-DP8, TS2, TS3)",
        steps, 480, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, GG1, GG2, DP1, DP4, DP5, DP6, DP7, DP8, TS1, TS2, TS3 (SHEET 5: Setup, Accept, Walk, Run, Gate, Respawn; Mikhail 9432, Tapoke 10873). FALLBACKs: the "
            "hop to Mikhail, god mode, `.respawn` for a Tapoke dead or not there at the Setup, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`) and a `.go creature` only if a walk is blocked. "
            + (KNOWN_FAILS % ("none: since 20261115110000 Mikhail's hello holds text 1713 and no quest on rows too while Tapoke is away (D8 closed), so every judged step "
                    "is expected green on both modes; the update's open divergence that a GM sees the quests whatever the gate is not read (the click is GM off)")) +
            " The Run and Respawn steps are judged on both modes; they fall to \"nelze posoudit\" by their premises only when the escort does not start or the gate is "
            "not seen (p3 unset, no failed 1249), and every hold on the gate's clock ends at once without it. One stands at the stand without attacking (a player passes through him; nothing fights him, so the escort never stalls) and follows to point 7: "
            "the gate is the quest log's FAILED (he fails it and vanishes at point 9 in one moment), the run to the gate is the wire's spline to point 9. The full 300 s "
            "respawn wait is played (SHEET decision 6). Module defects are notes: no clause reads them. About 8 min. RERUN: he is back after the wait with 1249 "
            "abandoned; wl-diplomat can follow on the same world. Not covered: U / E rows."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Wetlands/wl_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Wetlands/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: One (Alliance, the level 60 Human Paladin): the quests are Alliance only, Mikhail and Tapoke are Stormwind NPCs in Menethil Harbor.")
    L.append("# Plays like a player: the quest dialogs, the walks, the fight and the turn-ins where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-wetlands"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wl"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Wetlands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-wetlands/",')
    L.append("]")
    L.append('dungeon = "Wetlands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-wetlands/", "rows:20261115000000", "rows:20261115070000", "rows:20261115110000", "rows:20261117020000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    L.append("[setup]")
    L.append("quests_rewarded = [1247, 1248]")
    L.append("quests_absent = [1249, 1250, 1264]")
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "n/a"
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout))


def main():
    card_diplomat()
    card_escape()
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
