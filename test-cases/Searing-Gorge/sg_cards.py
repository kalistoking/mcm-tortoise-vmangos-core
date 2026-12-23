import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Searing-Gorge/sg_cards.py"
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




GM_OFF = [say(".gm off", "One is a player again: the accept, the walks, the fights and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def here(tag, x, y, z, near, why):
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'sg <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'sg %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'sg %s ok ' .. t end return 'sg %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("sg %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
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


def unit_premise(tag, name, why, near=False):
    return E("sg unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'sg %s=fallback' end return 'sg %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'sg %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'sg %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)



# ==== Searing Gorge pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "sg_floor.tsv"), "test-cases/Searing-Gorge/sg_cards.py", check=CHECK_ONLY)

LEAD = "One"
DORIUS, DORIUS_E, DORIUS_G = "Dorius Stonetender", 8284, 6823
STEEL, STEEL_E = "Dark Iron Steelshifter", 8337
OBS, OBS_E, OBS_G = "Obsidion", 8400, 5799
LATH, LATH_E = "Lathoric the Black", 8391
LATH_AKA = "Dorius"  # the summon's first name: the client's by-name search keys it by its guid's entry, 8421, after the change to 8391
DOR2_E = 8421  # the summoned Dorius of Obsidion's event
ARCH, ARCH_E, ARCH_G = "Dying Archaeologist", 8417, 5569
LETTER_E = 175704
Q_SUN, QT_SUN = 3367, "Suntara Stones"  # 3368 carries the same title
Q_SUN2 = 3368
Q_ROB, QT_ROB = 3566, "Rise, Obsidion!"
DORIUS_AT = (-7007.21, -1749.16, 234.182)  # Dorius's spawn 6823 (`cre`), 500 s respawn
ARCH_AT = (-6480.21, -1240.93, 180.21)  # the archaeologist's spawn 5569, 22.8 yd from Obsidion's 5799
CAMP = (-7004.0, -1746.0)  # a standing place by Dorius's spawn, 4.2 yd from it
MID_AT = (-6959.0, -1691.7)  # 75 yd from the spawn, north-east over open ground (a leg is at most 150 yd)
AWAY_AT = (-6910.8, -1634.3)  # 150.0 yd from the spawn, 28 yd from the nearest spawn (a Glassweb Spider, outside the aggro)
FB_AWAY = FLOOR.go(0, AWAY_AT[0], AWAY_AT[1], 242.7, "away: 150 yd north-east of Dorius's spawn, open ground")
FB_HOME = FLOOR.go(0, CAMP[0], CAMP[1], 234.1, "home: the camp, by Dorius's spawn")
AWAY_MIN = 110  # yd: a walk that left One nearer than this to Dorius's spawn is finished by the fallback
LETTER_AT = (-6386.89, -1984.05, 246.73)  # the Signed Letter's summon point (`sg:100`), 3.8 yd from point 33 (-6389.78 -1986.54)
LETTER_BY = (-6388.03, -1985.03)  # 1.5 yd from the letter on point 33's side: in reach of a click from where One stops following
FB_LETTER = FLOOR.go(0, LETTER_AT[0], LETTER_AT[1], LETTER_AT[2], "the letter: by point 33 of Dorius's path (rows: no escort brings One there)")
for (a, b, lo, hi) in [(MID_AT, DORIUS_AT, 74, 76), (AWAY_AT, DORIUS_AT, 149.5, 150.5), (CAMP, DORIUS_AT, 4, 4.6), (LETTER_BY, LETTER_AT, 1.4, 1.6)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)

CLS_DORIUS = ("npc_dorius_stonetenderAI", ["AggressorAI", "CreatureEventAI"])
CLS_OBS = ("npc_obsidionAI", ["CreatureEventAI"])
MOVE_WALK = "move %d walk to" % DORIUS_E

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per broadcast text (4391-4399, `bt`)
    "4393": "Bravo",
    "4394": "feeble emotions",
    "4395": "Twilight",
    "4396": "Grimesilt",
    "4397": "Obsidion be built",
    "4398": "reborn as",
    "4391": "meet your doom",
    "4392": "serve your master",
    "4399": "laughter trails off",
}


def DORIUS_ALIVE(after, before, why):
    """The escort's premise: Dorius did not die in the window (nothing keeps him alive but One; a dead Dorius fails 3367 and ends the walk)."""
    return F("hp- %d 0/" % DORIUS_E, "wire", after=after, before=before, premise=True,
             quote="Dorius is alive: no wire `hp- %d 0/` from the mark to the window's end (%s); otherwise the escort is over and the step cannot be judged" % (DORIUS_E, why))


ROWS_UPDATE = "20261114190000"  # the dated update that writes the module's behaviour as rows (fork/1181dev)


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_SG = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtQT = nil "
    # the record: monster says and emotes (the time of the first hearing, the count, the speaker), the `.gps` parse, the quest log's event (the time
    # the quest named in trtQT read failed), the hostile deaths (the steelshifters' count and the fourth's time, Lathoric's, Obsidion's)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if not trtQF and trtQT and trtqx(trtQT) == -1 then trtQF = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local s = tostring(arg1) "
    "if string.find(s, 'Dark Iron Steelshifter', 1, true) then trtSD = (trtSD or 0) + 1 if trtSD >= 4 and not trtSK then trtSK = GetTime() end end "
    "if string.find(s, 'Lathoric', 1, true) and not trtLK then trtLK = GetTime() end "
    "if string.find(s, 'Obsidion', 1, true) and not trtOK then trtOK = GetTime() end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtQF = nil trtSD = 0 trtSK = nil trtLK = nil trtOK = nil return 'watch' end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'sg say' .. k .. '=none' end if not b then return 'sg say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'sg say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'sg say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtn(k) return 'sg n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    # a quest by its title: isComplete (nil open, 1 complete, -1 failed), without the header expand (also read inside the quest-log event)
    "function trtqx(t) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) if ti == t then return d end end return nil end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'sg q=complete' elseif d == -1 then return 'sg q=failed' end return 'sg q=open' end end return 'sg q=absent' end "
    # a unit as One sees it: the selected unit is the name, alive, (near: within 11 yd), in or out of combat. Alive is read by the health:
    # UnitIsDead, as the 1.12 client's, also reads stand state 7 as dead, and Dorius, Obsidion and the archaeologist all lie in it at rest
    "function trtunit(n, near) if UnitName('target') ~= n then return 'sg unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'sg unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'sg unit=far' end "
    "return 'sg unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # a pick by name with a second name: the client's by-name search keys a unit by its guid's entry, so the summon that becomes Lathoric
    # (entry 8421 -> 8391) answers only to 'Dorius' there, while UnitName reads its new name (a summoned 8391 answers to its own). Both picks are
    # sent (the selection is read a frame late); a pick that finds nothing keeps the selection, and an exact 'Dorius' is never Dorius Stonetender
    "trtAka = { ['Lathoric the Black'] = 'Dorius' } "
    "function trtpk(n) TargetByName(n, true) if trtAka[n] then TargetByName(trtAka[n], true) end end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'sg dlg=' .. tostring(t) end "
    # the open dialog's quest titles as a record: the gossip lists give 2 values per quest (benilla), a greeting one title per call
    "function trtlist() local out = '' if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then "
    "for i = 1, GetNumAvailableQuests() do out = out .. '[' .. tostring(GetAvailableTitle(i)) .. ']' end "
    "for i = 1, GetNumActiveQuests() do out = out .. '{' .. tostring(GetActiveTitle(i)) .. '}' end return 'frame=greeting ' .. out end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do out = out .. '[' .. tostring(a[i]) .. ']' end "
    "local b = { GetGossipActiveQuests() } for i = 1, table.getn(b), 2 do out = out .. '{' .. tostring(b[i]) .. '}' end return 'frame=gossip ' .. out end "
    "if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then return 'frame=detail [' .. tostring(GetTitleText()) .. ']' end "
    "return 'frame=none' end "
    # is the quest title t listed (offered or active) in the open dialog: 'sg listed=yes|no <the record>'
    "function trtlisted(t) local s = trtlist() if string.find(s, t, 1, true) then return 'sg listed=yes ' .. s end return 'sg listed=no ' .. s end "
    # the accept by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'sg abandon=yes' end end return 'sg abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # Dorius as the escort's player follows him: selected, alive, followed (a tick; false = go on). With df the tick also defends him as the
    # escort's player does: when Dorius is in combat, One takes Dorius's target, else the nearest enemy that is in combat (the escort's passive
    # faction leaves Dorius with no target of his own, so the attacker is not his target: i2-20261114-133204, a spider killed him unanswered),
    # follows it and starts the swing once per target, only within 9.9 yd (a swing from beyond reach is refused), until it is dead, then
    # follows Dorius again. The client refuses FollowUnit on a hostile, so One stays where he stood and a foe that keeps to Dorius is never
    # reached: in i2-20261114-142139 a spider and then 8280 killed Dorius unanswered, and in w1-20261114-142136 two fights held the escort for
    # 100 s and 45 s, so the ambush came 310 s after the accept. With aoe, a foe of Dorius's that is not a steelshifter and has been fought for
    # 3 s gets the camp's FALLBACK blow (`.aoedamage 20000 30`, the player's valid targets only: Dorius is friendly), at most once in 5 s
    # With ns the tick never swings: a swing from the client's 9.9 yd is out of melee reach, and in the Ambush's waits it was refused on a steelshifter
    # running in (w1-20261114-145101, 14:54:46); there the hold and the fight come after the window of their first moves
    "function trtkm(df, aoe, ns) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "FollowUnit('target') if not ns and not trtDs and CheckInteractDistance('target', 3) then trtDs = true AttackTarget() end "
    "if aoe and UnitName('target') ~= 'Dark Iron Steelshifter' and GetTime() - (trtDf0 or GetTime()) >= 3 and GetTime() - (trtAoe or 0) >= 5 then "
    "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end "
    "trtDf = nil trtDs = nil end "
    "if UnitName('target') ~= 'Dorius Stonetender' then TargetByName('Dorius Stonetender', true) return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtDs = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName('Dorius Stonetender', true) end "
    "FollowUnit('target') return false end "
    # one tick of a fight: a hostile of the names as the target (picked by name, else the nearest enemy), the swing started once per target (a target
    # change stops the swing while One stays in combat from the last foe: a lost target or a new name clears the key, the pick lands a frame late);
    # true when none has been left for 4 ticks, or for 1 once `done`; a pick that is none of the names (a neutral the nearest-enemy key found) is let go
    "function trtft(names, done) local function ok() local n = UnitName('target') if not (UnitExists('target') and n and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0) then return false end for _, m in ipairs(names) do if n == m then return true end end return false end "
    "if not ok() then trtSw = nil for _, n in ipairs(names) do trtpk(n) if ok() then break end end end if not ok() then TargetNearestEnemy() end "
    "if ok() then trtNone = 0 trtNone1 = nil local h = UnitName('target') .. tostring(UnitHealthMax('target')) "
    "if h ~= trtSw or not UnitAffectingCombat('player') then trtSw = h AttackTarget() end return false end "
    "ClearTarget() trtNone = (trtNone or 0) + 1 if trtNone == 1 then trtNone1 = GetTime() end return trtNone >= 4 or (done and trtNone >= 1) end "
    # one tick of the fight on Lathoric: Lathoric is the target (re-picked by trtpk, which falls back to his first name), and the swing is started
    # again within 9.9 yd while no blow of One's (a hit or a miss in the combat log) has named him for 4 s, at most once in 2.5 s: a single swing
    # sent from 8.4 yd only stopped the swing on Obsidion and never started one on Lathoric (i1-20261114-142139), and One's swing speed is 1.3 s
    "function trtfl() if not trtHF then trtHF = CreateFrame('Frame') trtHF:RegisterEvent('CHAT_MSG_COMBAT_SELF_HITS') "
    "trtHF:RegisterEvent('CHAT_MSG_COMBAT_SELF_MISSES') trtHF:SetScript('OnEvent', function() if arg1 and (string.find(arg1, 'Lathoric', 1, true) "
    "or string.find(arg1, 'Dorius', 1, true)) then trtHL = GetTime() end end) end "
    "if UnitName('target') ~= 'Lathoric the Black' or UnitHealth('target') <= 0 then trtpk('Lathoric the Black') end "
    "if UnitName('target') == 'Lathoric the Black' and UnitHealth('target') > 0 and CheckInteractDistance('target', 3) "
    "and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() trtSwL = true AttackTarget() end return false end "
    # the count of Obsidion's Ground Smash as the combat log names it (its hit or its miss on One), one per 3 s, and the first one's time
    "function trtgs() if not trtGF then trtGF = CreateFrame('Frame') for _, e in ipairs({'CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE', "
    "'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE', 'CHAT_MSG_SPELL_CREATURE_VS_PARTY_DAMAGE'}) do trtGF:RegisterEvent(e) end "
    "trtGF:SetScript('OnEvent', function() if arg1 and string.find(arg1, 'Ground Smash', 1, true) and GetTime() - (trtGL or 0) >= 3 then "
    "trtGL = GetTime() trtGn = (trtGn or 0) + 1 trtG1 = trtG1 or trtGL end end) end end "
    "trtNone = 0 trtNone1 = nil trtSw = nil return 'sg helpers'")


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def corpse_reach(tag, name, why, aka=None):
    """A click on a corpse needs One within reach of it (the runner stops on an out-of-range click). Two `.gps` reads, One's place and then the
    corpse's (`.gps` reads the selection); when the corpse lies more than 3.5 yd off, a FALLBACK `.go xyz` onto it (built in Lua from the read), then
    the player again. Benilla's Lua cannot walk One to a place it only learns at run time."""
    n = esc(name)
    pk = ("TargetByName('%s', true) TargetByName('%s', true)" % (n, esc(aka))) if aka else ("TargetByName('%s', true)" % n)
    ok = ("(UnitName('target') ~= '%s' and UnitName('target') ~= '%s')" % (n, esc(aka))) if aka else ("UnitName('target') ~= '%s'" % n)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("trtPX = trtGX trtPY = trtGY trtGX = nil trtGY = nil trtGZ = nil ClearTarget() %s return 'sg pre'" % pk,
                "the corpse by name (a name pick takes a corpse too; a frame late)" + ("; also by its first name, which the client's by-name search keys it by" if aka else "")), w(0.5),
            say(".gps", "FALLBACK, a GM read: the corpse's place"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtPX and trtGX) or %s then return 'sg %s reach=noread' end "
                "local d = math.sqrt((trtGX - trtPX) ^ 2 + (trtGY - trtPY) ^ 2) if d > 3.5 then SendChatMessage('.gm on', 'SAY') "
                "SendChatMessage('.go xyz ' .. string.format('%%.2f %%.2f %%.2f', trtGX, trtGY, trtGZ + 0.5), 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'sg %s reach=fallback d=' .. string.format('%%.1f', d) end "
                "return 'sg %s reach=ok d=' .. string.format('%%.1f', d)" % (ok, tag, tag, tag),
                "FALLBACK: %s more than 3.5 yd off, One is put on it by `.go xyz`, then the player again (recorded)" % why), w(4), mark(tag + "e")]


def setup_acts(first_hop, what):
    return [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SG, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(first_hop, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % what), w(8)]


def respawn_fallback(name, why):
    """The subject is selected by name; a dead one (a corpse an earlier card left) is brought back once by `.respawn` (recorded). `.respawn` acts
    on the server's selection (`Commands.cpp:4979`): a selected corpse comes back, but a unit that is gone (despawned, or a decayed corpse) cannot be
    picked, the selection stays One, and nothing comes back until its own respawn timer: the RERUN notes space the runs for that."""
    return [lua("TargetByName('%s', true) return 'sg pre'" % esc(name), "the subject by name (a frame late)"), w(0.5),
            lua("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'sg respawn=fallback' end return 'sg respawn=none'"
                % esc(name), "FALLBACK, setup: %s; recorded" % why), w(3)]


def home_fallback(name, why):
    """The subject alive but not within 11 yd of One after the hop to its spawn (`.go creature` goes to the spawn's place, not the unit's): a GM kill
    and a `.respawn` put it back on its spawn point, out of combat (both recorded). Only when the pick finds it alive and far."""
    n = esc(name)
    return [lua("trtHF = nil TargetByName('%s', true) return 'sg pre'" % n, "the subject by name (a frame late)"), w(0.5),
            lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 and not CheckInteractDistance('target', 2) then trtHF = true SendChatMessage('.die', 'SAY') "
                "return 'sg home=fallback' end return 'sg home=none'" % n, "FALLBACK, setup: %s; recorded" % why), w(2),
            lua("if trtHF then TargetByName('%s', true) end return 'sg pre'" % n, "its corpse by name (a name pick takes a corpse too; a frame late)"), w(0.5),
            lua("if trtHF and UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'sg home=respawn' end "
                "return 'sg home=' .. (trtHF and 'nocorpse' or 'none')" % n, "FALLBACK, setup: the corpse comes back on its spawn point; recorded"), w(3)]


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-searing-gorge loaded: Dorius's escort AI and the accept hook of quest 3367, Obsidion's "
    "AI and the archaeologist's two hooks) and on a rows world (rows run: i3 / w1, the module not loaded: Dorius and the archaeologist have no AI, Obsidion lies "
    "immune under EventAI, neither quest has a start script, so 3367 and 3566 can never be completed; the D-notes in the quotes describe that world). The rows update " + ROWS_UPDATE + " "
    "(SHEET 8.2 R1, in `depends`) writes Dorius's escort, the event and the gate as rows, so a rows world with it is judged by the same clauses. The "
    "world picks the mode; the card neither cleans nor switches it, and the Setup records the unit's AI class as the world proof (W2). Lead faction: One "
    "(Alliance), alone, no bots: both quests are Alliance only (RequiredRaces 589), Dorius is an Ironforge dwarf on the Escortee faction (the lab, then 10), "
    "the archaeologist is neutral to all (faction 120). God mode keeps One alive. Quote keys: sg = modules/mod-zone-searing-gorge/src/searing_gorge.cpp, "
    "esc = src/game/AI/ScriptedEscortAI.cpp, w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = "
    "sql/database_updates/world/20260507165648_world.sql, rel = sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, "
    "swp = sql/base/tw_world_script_waypoint.sql, bt = sql/base/tw_world_broadcast_text.sql; the rows of SHEET 1 (DO, OB, AR, W, Q) are cited in the quotes. "
    "Setup is the shortest legal way to the subject: one hop, god mode, the premises and the AI read; the accepts, the follow, the fights, the run away, "
    "the click on the letter, the loot and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest "
    "complete` as a premise), the client's `isComplete` beside it; the dialog frames, the texts, the speakers and the quest log's lines as benilla shows "
    "them are unverified until a first run. A read of a spawn, a despawn or an object comes after `.gm off` and at least 2 s (a GM is sent what a player "
    "is not, and the client drops it at the next visibility pass). Every window hangs on a mark set inside its own step; a chat forbid has a `.gps` reply "
    "inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH_WHY_SUN = ("the camp's ring of thirteen Dark Iron Geologists and Tempered War Golems (faction 54, hostile to Dorius on the escort faction, 9 to 51 yd "
                 "off) would start a fight at the accept and hold the walk, so one `.aoedamage 20000 55` from Dorius's spot clears it in Setup (the "
                 "player's valid targets only: Dorius is friendly to One and untouched); the Glassweb Spider by leg 12 and the ambush are fought on the "
                 "way, as the escort's player does")
TRASH_WHY_OBS = ("nothing hostile stands within the aggro of a level 60 of the archaeologist or of the summoned Dorius; the slavers and Slave Master "
                 "Blackheart 19-35 yd off Obsidion's line are recorded if they join, and Obsidion and Lathoric are the subjects")


def setup_dorius(text):
    """The Setup of the Suntara cards: god mode, the hop to Dorius, the camp's clear, his premises, the W2 read, GM off."""
    acts = setup_acts(".go creature %d" % DORIUS_G, "Dorius at his camp")
    acts += here("sp", DORIUS_AT[0], DORIUS_AT[1], DORIUS_AT[2], 15, "the place read after the hop: One on Dorius's level, within reach")
    acts += respawn_fallback(DORIUS, "Dorius is not there (an earlier card's escort is over): `.respawn` brings him and the ring back before the clear")
    acts += home_fallback(DORIUS, "Dorius is alive but more than 11 yd from his spawn (w2-20261114-130014: 44 yd off 10 s after the hop and 96 yd off 13 s later, "
                                  "npc flags 2 and faction 231, as at rest), so the `.die` and `.respawn` put him back on it")
    acts += [say(".aoedamage 20000 55", "FALLBACK, the trash: the ring of geologists and golems within 55 yd dies (the wire deaths are recorded); Dorius is friendly "
                 "and immune to players, so he is untouched"), w(3)]
    acts += [pick(DORIUS, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % DORIUS, "Dorius: alive, within 11 yd of One, out of combat")
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Dorius")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Dorius's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", DORIUS, "faction 231 is the Escortee faction, friendly to Alliance players only, `w0510:7771`", near=True),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="DO1: at rest Dorius is a quest giver (npc flags 2, `w0510:7771`); otherwise an earlier run's escort is not over (he is back 500 s after its end) and the card cannot be judged"),
           E("Faction: 231.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="DO1: at rest Dorius has faction 231 (`w0510:7771`); otherwise cannot judge"),
           E("Unit Flags:", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="DO1: his unit flags are in the `.npc info` reply, recorded in the chat log (4866 expected: SPAWNING, both immune flags, PVP)")]
    chk += aiinfo_checks("ai", CLS_DORIUS, "Dorius", "AggressorAI from his template today (ai_name ''), CreatureEventAI from the rows package")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_dorius():
    """DO2, DO3: the accept by Dorius's own dialog (`.quest add` passes no giver, so no hook), then his flags and faction at acc+1, his first move, a shot."""
    acts = [lua("trtAcc = nil trtQT = '%s' return trtwatch()" % QT_SUN, "the record is armed afresh at the accept (no earlier run's clock is left); the quest log's event watches 3367"),
            pick(DORIUS, every=0.5, mx=16), w(0.5),
            click(DORIUS_G, "the player's click on Dorius opens his quest dialog (a quest giver with one quest)"), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_SUN, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 3367 \"Suntara Stones\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: his npc flags, faction and unit flags (GM mode stays off: the command asks the account's level)")
    acts += lread("ap", "return trtAcc and 'sg accept=pressed' or 'sg accept=none'", "the accept was pressed on Dorius's dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % QT_SUN, "the quest log's 3367 after the accept")
    acts += status_read("qs", Q_SUN, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(0.5),
             mark("ds"), A({"shot": "ds"}, "DO2: Dorius stands (by eyes), at about acc + 5")]
    acts += [mark("ae")]
    chk = [E("sg accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Dorius's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the "
                   "accept was not played and the step cannot be judged"),
           E("sg q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="3367 is in the quest log and neither complete nor failed after the accept (`w0507:2851`, Alliance); otherwise the accept did not happen"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_SUN, "chat", after="qs", before="qse", mn=1,
             quote="the server holds 3367 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           E("Faction: 10.", "chat", after="f1", before="f1e", mn=1,
             quote="DO2: at the accept he takes the escort faction 10 until his respawn (`sg:133`, `SetFactionTemporary(10, TEMPFACTION_RESTORE_RESPAWN)`): `.npc info` at "
                   "the accept + 1 s says \"Faction: 10.\"; D1: rows have no accept hook, he lies on 231 (R1)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="DO2: and his npc flags go to 0, so there is no second accept while he walks (`esc:513`, `Start`): \"npcFlags: 0.\"; D1"),
           E("Unit Flags:", "chat", after="f1", before="f1e", mn=1, premise=True,
             quote="DO2: his unit flags are in the `.npc info` reply, recorded in the chat log (4096 expected: SPAWNING and both immune flags dropped, `sg:68-73`)"),
           E(MOVE_WALK, "wire", after="acc", within=8, mn=1,
             quote="DO3: after the accept he walks (not runs) the 34 points of `script_waypoint` 8284 (`sg:134`, `Start(false, ...)`, `esc:468-527`, `swp`): his first wire `%s` in "
                   "the 8 s from the accept (point 0 waits 3 s, 'stand up'); D1: rows have no path, he lies (R1); this is the premise of every later step" % MOVE_WALK),
           EYES("ds", "DO2: Dorius stands at his spot after the accept (he lay before it); read by eyes")]
    return Step("Accept", "One accepts 3367 through Dorius's dialog: he stands, faction 10, npc flags 0, his first move (DO2, DO3)", acts, chk, timeout=90)


def console_policy(steps, drop, newonly):
    """DO5: each aggro of Dorius logs one console error (a module defect, counted not judged). The steps that first meet it carry no console clause; the
    later ones read only new texts (`new_only`: a text the console wrote in an earlier step is not the window's)."""
    for st in steps:
        if st.name in drop:
            st.checks = [c for c in st.checks if not c.get("forbid_err")]
        elif st.name in newonly:
            st.checks = [dict(c, new_only=True) if c.get("forbid_err") else c for c in st.checks]
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------- sg-suntara
def card_suntara():
    S = step_marks(["Accept", "Walk", "Ambush", "End", "Gone", "Letter"])
    setup = setup_dorius("Setup: god mode, one hop to Dorius, the camp's ring cleared, his flags and faction before the accept and his AI class read (W2)")
    accept = accept_dorius()

    # Walk: One follows Dorius and defends him.
    acts = [lua("trtDf = nil trtDN = 0 trtAoe = nil trtAoeN = 0 return 'sg defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            until("trtkm(true, true) return GetTime() - trtAcc >= 40", every=1, mx=60, mk="p40",
                  c="One follows Dorius (FollowUnit, a player's) to 40 s after the accept, and kills what Dorius fights on the way, as the escort's player does")]
    acts += from_point("pm", DORIUS_AT[0], DORIUS_AT[1], "the escort has left the camp: One, following, stands away from Dorius's spawn")
    acts += [lua("trtMoved = trtD ~= nil and trtD > 30 return 'sg moved=' .. tostring(trtMoved)", "the escort moved if One, who follows him, is more than 30 yd from the spawn")]
    acts += lread("mv", "return 'sg moved=' .. tostring(trtMoved)", "the premise of the step and of every later one: Dorius walks the path")
    acts += [until("trtkm(true, true) return (GetTime() - trtAcc >= 100 and not UnitAffectingCombat('player')) or not trtMoved", every=1, mx=130,
                   c="One follows and defends Dorius to 100 s after the accept (the ambush is about 135 s in) and out of combat, so no swing of his runs into the "
                     "Ambush step; a still Dorius ends it at once")]
    acts += lread("pd", "return 'sg defended=' .. (trtDN or 0) .. ' aoe=' .. (trtAoeN or 0)",
                  "a record, not judged (DO4): how many of Dorius's foes One took on along the way, and how many FALLBACK blows ended a fight")
    acts += lread("pq", "return 'sg qfail=' .. (trtQF and 'yes' or 'no') .. ' ' .. trtq('%s')" % QT_SUN, "3367 has not failed on the way (the quest log's event and its state)")
    chk = [E("sg moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walks: One, who follows Dorius, stands more than 30 yd from his spawn 40 s after the accept; otherwise he lies (D1, rows) and the step cannot be judged"),
           F("sg qfail=yes", "lua", after=S["Walk"], before="pqe",
             quote="DO4: the quest does not fail on the way: One follows Dorius within the lost check's 100 yd (`esc:214-243`, `esc:307-327`); no quest-log event reads 3367 as failed"),
           F("sg q=failed", "lua", after=S["Walk"], before="pqe", quote="and the quest log does not read 3367 as failed at the step's end"),
           DORIUS_ALIVE(S["Walk"], "pqe", "the hostiles on the way (the Glassweb Spider by leg 12) did not kill him; DO4's fights are One's to win")]
    s_walk = Step("Walk", "One follows Dorius along the path and kills what attacks him: 3367 does not fail, he walks on (DO4)", acts, chk, timeout=240)

    # Ambush: point 20, four steelshifters.
    acts = [until("trtkm(true, true, true) return UnitName('target') == '%s' or GetTime() - trtAcc >= 400 or not trtMoved" % STEEL, every=0.5, mx=840, mk="amb",
                  c="One follows Dorius to point 19 / 20, defends him on the way by the FALLBACK blow on a foe that is no steelshifter (no swing here) and takes the first steelshifter "
                    "that attacks him: until the selected unit is one, at most 400 s after the accept (FALLBACK clock, the walk is 328 yd, about 135 s, and 10 s at point 19, "
                    "with room for fights on the way: w1-20261114-142136 met the ambush 310 s in); a still Dorius (rows) ends it at once"),
            lua("trtAmb = GetTime() return 'sg amb clock'", "the clock of the ambush: the first tick that holds a steelshifter")]
    acts += [until("trtkm(true, false, true) return GetTime() - trtAmb >= 4", every=0.25, mx=60, mk="amb4",
                   c="One keeps the steelshifter selected, with no swing, to 4 s after the ambush, the window of their first moves")]
    acts += [say(".aoedamage 20000 30", "FALLBACK, named (the lab character's damage): four steelshifters at about 100 a hit kill Dorius (2439 hp) in about 14 s, and One "
                 "alone swings about 35 a second, so the escort's player cannot win this fight in the lab; after the window of their first moves (DO8) the hostiles within 30 yd "
                 "die (the player's valid targets only: Dorius on the escort faction is friendly to One and untouched; the wire deaths are recorded)"), w(1),
             lua("TargetByName('Dorius Stonetender', true) return 'sg pre'", "a player's assist of Dorius's fight: Dorius first (a frame late)"), w(0.5),
             lua("AssistUnit('target') trtNone = 0 trtNone1 = nil return 'sg assist'", "then his target, as the assist key does"),
             A({"melee": True},"One holds melee with the steelshifter he has selected, as a player does: turned to it and within reach"),
             until("return trtft({'%s'}, (trtSD or 0) >= 4)" % STEEL, every=0.5, mx=360, mk="k",
                   c="One selects a steelshifter and swings, until all four are dead (the fourth death's event, else 4 empty ticks), at most 180 s"),
             lua("trtK = trtSK or trtNone1 or GetTime() return 'sg k clock'", "the clock of the fourth death: the chat line's event, else the first empty tick"),
             A({"melee": False}, "One lets the melee go and stops swinging before he follows Dorius again")]
    acts += lread("kd", "return 'sg dead=' .. (trtSD or 0)", "a record, not judged: how many steelshifter deaths One's client saw")
    acts += [until("trtkm() return GetTime() - trtK >= 8", every=0.5, mx=40, mk="k8", c="One follows Dorius again to 8 s after the fourth death")]
    chk = [E("sg moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Walk step (otherwise there is no point 20 to reach and the step cannot be judged; D1, rows)"),
           DORIUS_ALIVE(S["Ambush"], "k8", "the steelshifters and anything on the way to point 20 did not kill him"),
           E("seen %d " % STEEL_E, "wire", after=S["Ambush"], before="amb4", mn=4, per_unit=True,
             quote="DO8: at point 20 four Dark Iron Steelshifters appear 15 yd from Dorius at the four compass points (`sg:84-92`, `sg:105-109`, `TemporarySummon.cpp:124-145`): four "
                   "wire `seen %d ` from the step's start to 4 s after the first one is selected (FALLBACK clock, lab point 2); D3: rows summon none (R1)" % STEEL_E),
           E("target %d -> %d " % (STEEL_E, DORIUS_E), "wire", after=S["Ambush"], before="amb4", mn=4, per_caster=True,
             quote="DO8: and each attacks Dorius at once (`sg:105-109`; rows: attack target 6 on each summon): four wire `target %d -> %d ` in the same window, one per "
                   "steelshifter. The target is read from the unit itself: each is summoned and set on Dorius in the same server tick, so its `attack start` packet can reach "
                   "the client before the unit does and is dropped there (i3-20261114-124331: 0 of 4 logged, w2-20261114-124328: 2 of 4, both with four `target %d -> %d `); D3"
                   % (STEEL_E, DORIUS_E, STEEL_E, DORIUS_E)),
           E(MOVE_WALK, "wire", after="k", before="k8", mn=1,
             quote="DO4: after the fight he walks back to where it began and on along the path (`esc:557-591`, `esc:371-433`): his wire move again from the fourth death to 8 s "
                   "after it (End's completion proves he walked on); D2")]
    s_amb = Step("Ambush", "At point 20 four Dark Iron Steelshifters attack Dorius and One kills them: Dorius walks on (DO8, DO4)", acts, chk, timeout=720)

    # End: point 33.
    acts = [until("trtkm(true, true) return trtq('%s') == 'sg q=complete' or GetTime() - trtK > 260 or not trtMoved" % QT_SUN, every=1, mx=300, mk="h",
                  c="One follows Dorius to point 33 and defends him as on the path: until the quest log reads 3367 complete, at most 260 s after the fourth steelshifter's "
                    "death; a still Dorius (rows) ends it at once"),
            lua("trtH = GetTime() return 'sg h clock'", "the clock of the end: the first tick that reads 3367 complete")]
    acts += lread("hk", "local d = trtH - trtK if d >= 130 and d <= 262 then return 'sg hk=ok dt=' .. string.format('%.0f', d) end return 'sg hk=off dt=' .. string.format('%.0f', d)",
                  "DO9: the completion within k + 130..262 s (the clock check of the window)")
    acts += [until("trtkm() return GetTime() - trtH >= 2", every=0.5, mx=12, mk="h2", c="One waits to 2 s after the completion: the quest log's and the server's read")]
    acts += [lua("CameraZoomOut(10) return 'zoom'", "out again right before the shot"), w(0.5), mark("hs"),
             A({"shot": "hs"}, "DO10: Dorius at point 33 lies as dead (by eyes), at h + 3")]
    acts += lread("e3", "return trtq('%s')" % QT_SUN, "DO9: the quest log's 3367 at h + 2 or later (complete)")
    acts += status_read("es", Q_SUN, "DO9: the quest as the server holds it at the end (COMPLETE, not rewarded)")
    acts += [lua("ClearTarget() TargetByName('Dorius Stonetender', true) return 'sg pre'", "DO10: a pick of the lying Dorius by name (a frame late)"), w(0.5)]
    acts += lread("dt", "return 'sg dorius=' .. tostring(UnitName('target'))", "a record, not judged (DO10): the selected unit after the pick (not selectable expected: nil)")
    acts += [until("return GetTime() - trtH >= 4", every=0.5, mx=24, mk="h4", c="One waits to 4 s after the completion: the window the letter's `go+` closes in")]
    chk = [E("sg moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Walk step (otherwise there is no end to reach and the step cannot be judged; D1, rows)"),
           DORIUS_ALIVE(S["End"], "h", "up to the completion at point 33, where he lies as dead"),
           E("sg hk=ok", "lua", after="hk", before="hke", mn=1,
             quote="DO9: at point 33 the escort's player has 3367 complete (`sg:95-96`, `Player.cpp:15977`): the quest log reads it 130 to 262 s after the fourth steelshifter's death "
                   "(385 yd of walk at 2.5 yd/s and the 3 s wait); D4: nothing on rows completes the event quest"),
           E("sg q=complete", "lua", after="e3", before="e3e", mn=1,
             quote="DO9: and the quest log reads 3367 complete (isComplete 1) at h + 2 or later; D4"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_SUN, "chat", after="es", before="ese", mn=1,
             quote="DO9: and the server holds 3367 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D4"),
           EYES("hs", "DO10: at point 33 Dorius lies as dead (stand DEAD, dynamic DEAD and TAPPED, not selectable, `sg:97-99`); read by eyes; D4"),
           E("go+ %d" % LETTER_E, "wire", after=S["End"], before="h4", mn=1,
             quote="DO11: at point 33 the Signed Letter 175704 is summoned 3.8 yd from him (`sg:100`); One has been a player since the Setup's `.gm off` (GM sees what a player does not, "
                   "`GameObject.cpp:1278-1284`): wire `go+ %d` from the step's start to 4 s after the completion; on C++ this needs the module fix (item 1: 120 s, visible); D4, D5" % LETTER_E)]
    s_end = Step("End", "At point 33 3367 completes for One, Dorius lies as dead and the Signed Letter appears (DO9, DO10, DO11)", acts, chk, timeout=420)

    # Gone: Dorius leaves after 30 s at point 33.
    acts = [until("return GetTime() - trtH >= 28 or not trtMoved", every=0.5, mx=100, mk="h28", c="One waits by point 33 to 28 s after the completion: Dorius waits 30 s there"),
            until("return GetTime() - trtH >= 43 or not trtMoved", every=0.5, mx=60, c="One waits to the end of the window (h + 42 s)")]
    chk = [E("sg moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Walk step (otherwise there is no point 33 to leave and the step cannot be judged; D1, rows)"),
           DORIUS_ALIVE(S["Gone"], "h28", "to h + 28, before the path's end"),
           E("gone %d" % DORIUS_E, "wire", after="h28", within=14, mn=1,
             quote="DO14: after 30 s at point 33 the path ends: his flags are restored and he is gone (`swp` 30000 at 33, `esc:252-283`, `DisappearAndDie`): wire `gone %d` from "
                   "h + 28 to h + 42 s (the tap writes `gone` when the client's 2 s fade ends); D4" % DORIUS_E)]
    s_gone = Step("Gone", "One waits by point 33: Dorius is gone after his 30 s (DO14)", acts, chk, timeout=180)

    # Letter: click, turn-in, accept of 3368.
    acts = lread("lq0", "return trtq('%s')" % QT_SUN, "the premise of the step: 3367 is complete in the quest log")
    acts += [lua("trtLF = trtq('%s') ~= 'sg q=complete' if trtLF then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') return 'sg letter hop=fallback' end "
                 "return 'sg letter hop=none'" % (QT_SUN, FB_LETTER),
                 "FALLBACK, named: 3367 is not complete (no escort ran: no letter), so a GM goes to the letter's spot by point 33; the click below would "
                 "otherwise stop the run and the steps after it would never run. Never on a world where 3367 completed"), w(3),
             lua("if trtLF then SendChatMessage('.gobject tmpadd %d 120', 'SAY') SendChatMessage('.gm off', 'SAY') SendChatMessage('.gm visible on', 'SAY') "
                 "return 'sg letter=fallback' end return 'sg letter=module'" % LETTER_E,
                 "FALLBACK, named: a temporary letter at the GM's spot (`.gobject tmpadd`, 120 s, never a database row), then the player again; the step stays "
                 "cannot-judge on its premise"), w(3),
             walk(LETTER_BY[0], LETTER_BY[1], "the player steps to the letter, 1.5 yd from it on point 33's side (One stopped following Dorius a few yards off)"), w(0.5),
             A({"click": {"object_entry": LETTER_E}}, "DO13: the player clicks the Signed Letter (the quest frame of its relations opens; a letter not streamed in 5 s stops the run)"), w(1.5)]
    acts += lread("dl", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % QT_SUN, every=2, mx=12, mk="r",
                   c="the player works the dialog of 3367 to the reward (3367 and 3368 carry one title: the quest log read after the turn-in tells them apart)"), w(2),
             A({"click": {"object_entry": LETTER_E}}, "the letter again: the dialog of 3368 if the first did not chain it"), w(1.5),
             until("return trtaccept('%s') == 'accepted'" % QT_SUN, every=1, mx=6, mk="a2", c="the player accepts 3368 (the same title)"), w(1)]
    acts += status_read("ts", Q_SUN, "DO13: 3367 as the server holds it after the turn-in (rewarded)")
    acts += status_read("t2", Q_SUN2, "a record, not judged: 3368 as the server holds it (INCOMPLETE or COMPLETE)")
    acts += lread("bc", "return 'sg item10443=' .. trtcount(10443)", "DO13: the bag scan: the Singed Letter 10443 (benilla's 1.12 API has no GetItemCount)")
    chk = [E("sg q=complete", "lua", after="lq0", before="lq0e", mn=1, premise=True,
             quote="3367 is complete in the quest log before the click (DO9); otherwise the step cannot be judged (D4, rows)"),
           E("go+ %d" % LETTER_E, "wire", after=S["End"], before="h4", mn=1, premise=True,
             quote="the letter was seen in the End step (DO11); otherwise there is nothing to click and the step cannot be judged (item 1 before the module fix, D4 on rows)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_SUN, "chat", after="ts", before="tse", mn=1,
             quote="DO13: the letter ends 3367 (`rel:12200`, `GameObject.cpp:1323-1358`): the server holds it as rewarded (`.quest status`)"),
           E("sg item10443=1", "lua", after="bc", before="bce", mn=1,
             quote="DO13: and gives 3368, which hands over the Singed Letter 10443 (`rel:12478`, `w0507:2852`): the bag scan counts one")]
    s_let = Step("Letter", "One clicks the Signed Letter, turns 3367 in and takes 3368 with the Singed Letter (DO13)", acts, chk, timeout=120)

    steps = finish(setup, [accept, s_walk, s_amb, s_end, s_gone, s_let])
    assert [s.name for s in steps[1:]] == list(S)
    console_policy(steps, {"Walk", "Ambush"}, {"End", "Letter", "Gone"})
    add("sg-suntara", "Suntara-Stones",
        "Searing Gorge: One escorts Dorius Stonetender: four steelshifters at point 20, 3367 completes at point 33, the Signed Letter and Dorius's departure (W2, DO2-DO4, DO8-DO11, DO13, DO14)",
        steps, 760, SETUP_WHY, TRASH_WHY_SUN, {}, {"quests_rewarded": [], "quests_absent": [Q_SUN, Q_SUN2]}, [
            "Measures W2, DO2, DO3, DO4, DO8, DO9, DO10, DO11, DO13, DO14 (SHEET 5: Setup, Accept, Walk, Ambush, End, Gone, Letter; Dorius 8284, the quest 3367). DO5 (the aggro line's "
            "console error) is a module defect, counted not judged: Walk and Ambush carry no console clause, End, Gone and Letter read only new texts (`new_only`). FALLBACKs: the hop, god "
            "mode, the camp's `.aoedamage`, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), and in Letter, only where 3367 did not complete (no escort ran), a `.go xyz` "
            "to the letter's spot and a temporary letter (`.gobject tmpadd`), so the click acts and the run ends instead of stopping. The accept, the follow and defence, the fights, "
            "the step to the letter, its click and the turn-in are a player's. Deviations from the SHEET text: the letter's `go+` (DO11) is judged in End, in a window from the step's "
            "start to h + 4 (a window must hang on marks of one step), and Letter takes it as its premise; Gone runs before Letter, so its window h + 28..42 is lived through before the "
            "click and the turn-in (the letter lasts 120 s with the module fix); Gone has no `.gps` probe (it has no chat forbid); the windows of Ambush and Gone come from the clocks "
            "(lab point 2). The Ambush's `.aoedamage` is a named FALLBACK for the lab character's damage (four steelshifters kill Dorius in about 14 s, i1-20261114-115455), "
            "sent after the window of their first moves. The same blow is the defence's FALLBACK on the way (Walk, the Ambush's wait, End): a foe of Dorius's that is no "
            "steelshifter and has been fought for 3 s gets it, at most once in 5 s, because the client refuses FollowUnit on a hostile and One never reaches a foe that keeps to "
            "Dorius (i2-20261114-142139: a spider killed him; w1-20261114-142136: two fights held the escort 145 s, the ambush came 310 s in). ROWS: the rows update (in `depends`) writes the escort as rows, so nothing is expect-failed on i3 / w1; of its "
            "divergences from the C++ (the package README) none meets this card solo and spaced: the lost check and the assist read the starter only, one letter at a time "
            "(a second escort within 120 s of the first gets none), and the steelshifters stand at fixed offsets (on the slope they may fall or step to the ground). "
            "C++ worlds: every judged step is expected green. Module defect 1 (high, SHEET item 1): the module summons the letter despawned (a 120000 s respawn timer, about 33 h), "
            "so a player never sees it and 3367 cannot be turned in; the fix (`120, false` at the summon) lands before the first C++ run, and this card judges the fixed behaviour "
            "with no expect_fail on a C++ world (unfixed, End's `go+` is red and Letter's click stops the run after Gone). Module defects (SHEET 8.2) are recorded, not "
            "expect-failed. About 9 min. RERUN: Dorius is gone after the end and back 500 s later (`cre`); the Setup's `.respawn` revives only a corpse it can select, never a unit that is "
            "gone, so on one world start a Dorius card at least 520 s after the last one ended (sg-suntara-lost, then this card, or each on its own world). "
            "Not covered: DO5-DO7, DO12, DO16-DO18."])


# ---------------------------------------------------------------------------------------------------------------------------------------- sg-suntara-lost
def card_suntara_lost():
    S = step_marks(["Accept", "Away", "Back"])
    setup = setup_dorius("Setup: god mode, one hop to Dorius, the camp's ring cleared, his flags and faction before the accept and his AI class read (W2)")
    accept = accept_dorius()

    # Away: One runs 150 yd off, the lost check fails 3367.
    acts = [w(9.0, "One watches Dorius walk off for 9 s before leaving, as a player does: a rows leg is one move packet of up to 7.7 s, so the next one "
                 "comes while One is still in sight (i3-20261114-134535: the only packets fell in the Accept step and the away teleport lost the next)"),
            mark("a0"), walk(MID_AT[0], MID_AT[1], "DO15: One runs north-east over open ground, first leg (a leg is at most 150 yd; on foot)"),
            walk(AWAY_AT[0], AWAY_AT[1], "the second leg, 150 yd from the camp: over the lost check's 100 yd from Dorius, who walks east")]
    acts += from_point("ad", DORIUS_AT[0], DORIUS_AT[1], "the premise that One is beyond the lost check's 100 yd from Dorius's spawn")
    acts += fallback_go(FB_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring One 110 yd off (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += from_point("ar", DORIUS_AT[0], DORIUS_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'sg ad away' or 'sg ad near'" % AWAY_MIN, "the distance from Dorius's spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'sg l clock'", "the clock of the arrival away"),
             until("return trtq('%s') == 'sg q=failed'" % QT_SUN, every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 3367 reads failed (it mostly has already, on the way), at most 15 s")]
    acts += lread("qf", "return trtq('%s')" % QT_SUN, "DO15: the quest log's 3367 after the lost check")
    acts += status_read("fs", Q_SUN, "DO15: the quest as the server holds it after the loss (FAILED)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E(MOVE_WALK, "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="Dorius is walking when One goes: a wire move of 8284 between the step's start and the arrival away; otherwise the step cannot be judged (D1: rows have no escort)"),
           E("sg ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="One stands farther than %d yd (2D) from Dorius's spawn after the run (150 yd; Dorius walks east, his path leaves the spawn at 0 to 20 degrees and One went north-east): "
                   "beyond the lost check's 100 yd (`esc:307-327`); otherwise cannot judge" % AWAY_MIN),
           E("sg q=failed", "lua", after="l", before="qfe", mn=1,
             quote="DO15: One is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 3367 (`esc:307-327`, `esc:168-178`, `Player.cpp:15994`): the "
                   "quest log reads it failed (isComplete -1) at most 15 s after One's arrival away (the fail mostly comes on the way); D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_SUN, "chat", after="fs", before="fse", mn=1,
             quote="DO15: and the server holds 3367 as FAILED (`.quest status`, `Commands.cpp:4276`)"),
           F("[COMPLETE]", "chat", after=S["Away"], before="pge",
             quote="DO15: 3367 is never complete while One is away (the escort never reaches point 33): no `.quest status` reply or other chat line says [COMPLETE] in the step; a `.gps` reply is inside the window")]
    s_away = Step("Away", "One runs 150 yd away from the escort: the lost check fails 3367 (DO15)", acts, chk, timeout=150)

    # Back: Dorius is gone.
    acts = lread("bq", "return trtq('%s')" % QT_SUN, "the premise: 3367 failed in the Away step")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back to the camp, first leg"),
             walk(CAMP[0], CAMP[1], "the second leg: the camp, 4 yd from Dorius's spawn")]
    acts += from_point("hm", CAMP[0], CAMP[1], "the place of the wait")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home", "the walk did not bring One to the camp (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [mark("b"), lua("trtB = GetTime() return 'sg b clock'", "the clock of the arrival at the camp"),
             until("return GetTime() - trtB >= 10", every=0.5, mx=40, mk="b10", c="One stands at the camp to 10 s after the arrival, GM off")]
    acts += [lua("ClearTarget() TargetByName('Dorius Stonetender', true) return 'sg pre'", "the pick of Dorius by name (a frame late): none expected"), w(0.5)]
    acts += lread("gu", "return trtunit('%s', false)" % DORIUS, "DO15: the selected unit after the pick (nobody expected: wrong nil)")
    acts += [lua("return trtabandon('%s')" % QT_SUN, "cleanup, not judged: the failed 3367 is abandoned, so a rerun starts clean"), w(2)]
    chk = [E("sg q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Dorius never left and the step cannot be judged"),
           F("seen %d " % DORIUS_E, "wire", after=S["Back"], before="b10",
             quote="DO15: after the fail Dorius goes home and is gone (`esc:316-318`, `esc:332-349`, `DisappearAndDie`; back only after 500 s, `cre`): no wire `seen %d ` from the step's start "
                   "(One walking back) to 10 s after One stands at his spawn, GM off; D7" % DORIUS_E),
           E("sg unit=wrong nil", "lua", after="gu", before="gue", mn=1,
             quote="DO15: and a pick of Dorius by name finds nobody at the camp (the forbid above needs a positive read: it alone is silent when the log is); D7")]
    s_back = Step("Back", "One walks back to the camp: Dorius is gone (DO15)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    console_policy(steps, set(), set())
    add("sg-suntara-lost", "Suntara-Stones",
        "Searing Gorge: One runs 150 yd away from Dorius's escort: the lost check fails 3367 and Dorius is gone (W2, DO2, DO3, DO15)",
        steps, 240, SETUP_WHY, TRASH_WHY_SUN, {}, {"quests_rewarded": [], "quests_absent": [Q_SUN, Q_SUN2]}, [
            "Measures W2, DO2, DO3, DO15 (SHEET 5: Setup, Accept, Away, Back; Dorius 8284, the quest 3367). FALLBACKs: the hop, god mode, the camp's `.aoedamage`, the reads (`.npc info`, "
            "`.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` to the away spot or home only if a walk is blocked. The accept, the run away and the walk back are a player's, on foot in "
            "two legs. The SHEET's candidate spot south of the camp (-7020 -1900) is a mountain at z 392 and unreachable: the away spot is 150 yd north-east of the spawn over open ground "
            "(the only walkable line out of the camp, 28 yd from a Glassweb Spider, outside its aggro), and Dorius's path runs east, so he is more than 100 yd from it when One arrives. Back's forbid starts at the step's start (One walking back sees the spawn first) and a pick by name "
            "gives the positive read. ROWS: the rows update (in `depends`) writes the escort and its lost check as rows, so nothing is expect-failed on i3 / w1; the rows' lost "
            "check reads the starter only (the C++ every group member), the same for One alone. C++ worlds: every judged step is expected green. About 4 min. RERUN: Dorius is "
            "gone after the loss and back 500 s later; `.respawn` cannot bring back a unit that is gone, so on one world start a Dorius card at least 520 s after the last one "
            "ended (this card first, then sg-suntara, or each on its own world). Not covered: DO16, DO18."])


# ---------------------------------------------------------------------------------------------------------------------------------------- the Obsidion cards
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
CLOSE_DLG = lua("CloseQuest() CloseGossip() return 'sg closed'", "the player closes the dialog")


def setup_obs(text):
    """The Setup of the Obsidion cards: god mode, the hop to the archaeologist, Obsidion's premises, the W2 read, GM off (2 s)."""
    acts = setup_acts(".go creature %d" % ARCH_G, "the Dying Archaeologist")
    acts += here("sp", ARCH_AT[0], ARCH_AT[1], ARCH_AT[2], 15, "the place read after the hop: One on the archaeologist's level, within reach")
    acts += respawn_fallback(OBS, "Obsidion is not there or dead (an earlier card's kill or death, back only after 500 s): `.respawn` brings him back")
    acts += [pick(OBS, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', false)" % OBS, "Obsidion: alive and out of combat")
    acts += npc_info("ni", "Obsidion's faction and flags before the accept")
    acts += aiinfo_read("ai", "the selected Obsidion")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on the archaeologist's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", OBS, "faction 14, immune to players and NPCs while he lies, `w0510:7828`"),
           E("Faction: 14.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="OB1: before the accept Obsidion has faction 14 (`w0510:7828`, `sg:181-193`); otherwise an earlier event is not over (he is back 500 s after his death) and the card cannot be judged"),
           E("Unit Flags:", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="OB1: his unit flags are in the `.npc info` reply, recorded in the chat log (768 expected: immune to players and to NPCs)")]
    chk += aiinfo_checks("ai", CLS_OBS, "Obsidion", "CreatureEventAI from his rows (EventAI 840001, spell list 84000)")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_arch(label="the first accept"):
    """OB2: the accept of 3566 by the archaeologist's own dialog: the hook summons Dorius 8421 by Obsidion."""
    acts = [lua("trtAcc = nil trtEv = nil trtQT = '%s' return trtwatch()" % QT_ROB,
                "the record is armed afresh at the accept (no earlier run's event flag is left); the quest log's event watches 3566"),
            pick(ARCH, every=0.5, mx=16), w(0.5),
            click(ARCH_G, "the player's click on the archaeologist opens his quest dialog (3566 is the one quest offered: 3372 is rewarded)"), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_ROB, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 3566 \"Rise, Obsidion!\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5)]
    acts += lread("ap", "return trtAcc and 'sg accept=pressed' or 'sg accept=none'", "the accept was pressed on the dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % QT_ROB, "the quest log's 3566 after the accept")
    acts += status_read("qs", Q_ROB, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [mark("ae")]
    chk = [E("sg accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="the dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played"),
           E("sg q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="3566 is in the quest log and neither complete nor failed after the accept (`w0507:2923`, `w0516:2603-2607`, 3372 rewarded by the setup); otherwise the accept did not happen"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_ROB, "chat", after="qs", before="qse", mn=1,
             quote="the server holds 3566 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           E("seen %d " % DOR2_E, "wire", after="acc", within=2, mn=1,
             quote="OB2: the accept with a living, idle Obsidion within reach summons Dorius 8421 by him for 180 s (`sg:311-327`, `sg:202-210`): wire `seen %d ` in the 2 s from the accept; "
                   "D10: rows have no start script (R1); this is the premise of every later step" % DOR2_E)]
    return chk, acts


def accept_obs_step():
    chk, acts = accept_arch()
    return Step("Accept", "One accepts 3566 through the archaeologist's dialog: Dorius 8421 is summoned by Obsidion (OB2)", acts, chk, timeout=90)


def start_step(texts, smark, hold=True):
    """OB6: 4391, both attack One; the evade-free part of the start. `texts` adds the 4391 clock and the 4392 / 4399 counts. `hold` walks One into
    Obsidion's reach at once (he and Lathoric stand where they are, and his spell timers wait for a victim in reach) and starts the swing only within
    9.9 yd; the evade card keeps One where he stands and swings from there, as in the run its evade was proven on."""
    acts = [until("return trtSay['4391'] ~= nil or GetTime() - trtAcc >= 46", every=0.2, mx=300, mk="f",
                  c="the clock until Lathoric's 4391 is heard, at most 46 s after the accept (FALLBACK clock: the line comes at acc + 41)"),
            lua("trtF = trtSay['4391'] or (trtAcc + 41) return 'sg f clock'", "the clock of the start: the line's hearing, else acc + 41"),
            pick(OBS, every=0.2, mx=10)]
    if hold:
        # a player walks in first and swings once in reach: a swing started 20 yd off is refused for range at once (w1-20261114-124752, i2-20261114-125231)
        acts += [A({"melee": True}, "One holds melee with Obsidion, as a player does: he walks into reach and turns to him (One stands 20 yd off by the archaeologist)"),
                 until("return CheckInteractDistance('target', 3) and true or false", every=0.2, mx=50,
                       c="the hold walks One in: until Obsidion is within 9.9 yd (CheckInteractDistance 3), at most 10 s"),
                 w(0.6), lua("AttackTarget() return 'sg swing'", "the player's swing at Obsidion, started once One is within 9.9 yd and the hold's last steps bring him into reach")]
    else:
        acts += [lua("AttackTarget() return 'sg swing'", "the player's swing at Obsidion, who attacks One at the same tick")]
    acts += [until("return GetTime() - trtF >= 2", every=0.2, mx=30, mk="f2", c="One fights to 2 s after the start")]
    acts += [mark("oi"), say(".npc info", "FALLBACK, a GM read: Obsidion's flags at f + 2 (GM mode stays off)"), w(1.0), mark("oie"),
             until("return GetTime() - trtF >= 3", every=0.2, mx=30, mk="f3", c="to 3 s after the start: the window of the first attacks closes")]
    chk = [E("attack start by %d on " % OBS_E, "wire", after=smark, before="f3", mn=1,
             quote="OB6: at the start Obsidion stands and attacks the first listed player (`sg:256-274`, `sg:195-200`): wire `attack start by %d on ` from the step's start to f + 3 s, "
                   "the target recorded in the wire log (One expected); D10: rows have no event (R1)" % OBS_E),
           E("attack start by %d on " % LATH_E, "wire", after=smark, before="f3", mn=1,
             quote="OB6: and Lathoric attacks him in the same tick: wire `attack start by %d on ` in the same window, the target recorded (One expected); D10" % LATH_E),
           E("Unit Flags:", "chat", after="oi", before="oie", mn=1, premise=True,
             quote="OB6: Obsidion's unit flags at f + 2 are in the `.npc info` reply, recorded in the chat log (no 768 bits expected: IMMUNE_TO_NPC dropped, IMMUNE_TO_PLAYER at his aggro)")]
    if texts:
        acts += lread("x1", "return trtsayat('4391', trtAcc, 40, 44) .. ' spk=' .. tostring(trtSpk['4391'])", "OB6: 4391 in the record within acc + 40..44 s, and its speaker")
        acts += lread("x2", "return trtn('4392') .. ' ' .. trtn('4399')", "a record, not judged (OB4): the counts of 4392 and 4399 (0 expected: neither is ever said, item 3)")
        chk += [E("sg say4391=ok", "lua", after="x1", before="x1e", mn=1,
                  quote="OB6: Lathoric says 4391, \"meet your doom\" (`sg:256-274`, `bt:49`; benilla's text and speaker unverified): the record holds it 40 to 44 s after the accept; D10")]
    return acts, chk


def seen_dor2_premise():
    return E("seen %d " % DOR2_E, "wire", after="acc", within=2, mn=1, premise=True,
             quote="the accept summoned Dorius 8421 (OB2); otherwise there is no event to judge (D10: rows have no start script)")


def card_obsidion():
    S = step_marks(["Accept", "Talk", "Start", "Fight", "Kill", "Loot"])
    setup = setup_obs("Setup: god mode, one hop to the archaeologist, Obsidion's flags and faction before the accept and his AI class read (W2)")
    accept = accept_obs_step()

    # Talk: the six lines and Lathoric's change.
    acts = [until("return GetTime() - trtAcc >= 36.3", every=0.2, mx=250, mk="t36",
                  c="One stands by the archaeologist to 36.3 s after the accept: 4398 came at acc + 35 and the summon is Lathoric from the next AI tick"),
            lua("trtpk('Lathoric the Black') return 'sg pre'", "OB5: a pick of the summon by its new name, and by its first name, which the client's by-name "
                "search still keys it by (a frame late); the read below judges the name the client shows"), w(0.4)]
    acts += lread("lt", "trtEv = UnitName('target') == 'Lathoric the Black' return trtEv and 'sg lath=found' or 'sg lath=none ' .. tostring(UnitName('target'))",
                  "OB5: the selected unit is Lathoric the Black (also the flag that the event runs, for the kill and the loot)", wait=0.4)
    acts += [mark("li"), say(".npc info", "FALLBACK, a GM read: the summon's entry and faction"), w(1.0), mark("lie"), clear_target()]
    acts += [until("return GetTime() - trtAcc >= 37.2", every=0.2, mx=30, mk="t37",
                   c="to 37.2 s after the accept, so the read below sees the whole window of 4398 (34-37 s); Talk then ends near acc + 38.5, 2.5 s before the start line")]
    acts += lread("sy", "return " + " .. ' ' .. ".join("trtsayat('%s', trtAcc, %d, %d)" % (k, a, b) for (k, a, b) in
                                                       [("4393", 4, 7), ("4394", 10, 13), ("4395", 16, 19), ("4396", 22, 25), ("4397", 28, 31), ("4398", 34, 37)])
                  + " .. ' spk=' .. tostring(trtSpk['4393']) .. ' ' .. trtn('4399')",
                  "OB3, OB4: each text in the monster-say record within its window, the speaker of the first, the count of 4399 (a record)", wait=0.6)
    chk = [seen_dor2_premise(),
           E("sg lath=found", "lua", after="lt", before="lte", mn=1,
             quote="OB5: after 4398 the summon becomes Lathoric the Black (`sg:232-237`, `Creature.cpp:634-760`): the client names it so (benilla, unverified; lab point 6); D10"),
           E("Entry: 8391.", "chat", after="li", before="lie", mn=1,
             quote="OB5: its entry is 8391 (`.npc info`); D10"),
           E("Faction: 54.", "chat", after="li", before="lie", mn=1,
             quote="OB5: and its faction 54 (`sg:232-237`); D10")]
    for (k, a, b) in [("4393", 4, 7), ("4394", 10, 13), ("4395", 16, 19), ("4396", 22, 25), ("4397", 28, 31), ("4398", 34, 37)]:
        chk.append(E("sg say%s=ok" % k, "lua", after="sy", before="sye", mn=1,
                     quote="OB3: Dorius says %s (`sg:239-254`, `bt:49`; benilla's text and speaker unverified): the monster-say record holds it %d to %d s after the accept (the first at +5 s, "
                           "then every 6 s, 1.5 s either side); D10: rows summon nobody (R1)" % (k, a, b)))
    s_talk = Step("Talk", "Dorius says his six lines and the summon becomes Lathoric the Black (OB3, OB5; OB4 recorded)", acts, chk, timeout=120)

    # Start.
    acts, chk = start_step(True, S["Start"])
    s_start = Step("Start", "Lathoric says 4391 and both attack One (OB6; OB4 recorded)", acts, [seen_dor2_premise()] + chk, timeout=120)

    # Fight: the two spells. Obsidion and Lathoric stand where they are (no wire move of either in i1-20261114-142139: neither can path to One),
    # 9.8 yd apart, and each evades 24 s after his victim went out of his reach (`Creature.cpp:1072-1101`): in i1-20261114-134106 One stayed on
    # Obsidion and Lathoric evaded at f + 24; in i1-20261114-142139 One walked to Lathoric, Obsidion's spells waited for a victim in reach
    # (no Knock Away, one Ground Smash) and he evaded 24 s later. So One holds Obsidion through his three casts (f + 8.7, 12.7, 16.7 when One is
    # in reach from the start) and turns on Lathoric before f + 24
    acts = [lua("trtGn = 0 trtG1 = nil trtGL = nil trtgs() TargetByName('%s', true) return 'sg fo'" % OBS, "the Ground Smash count starts clean; Obsidion by name (a frame late)"),
            w(0.5),
            A({"melee": True}, "One holds melee with Obsidion, as a player does: within his reach (Knock Away throws One back, the hold walks him in again); the swing "
                               "on him from the Start step goes on"),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                  "return (trtGn >= 2 and GetTime() - trtG1 >= 9.2) or GetTime() - trtF >= 19.5" % (OBS, OBS), every=0.5, mx=120, mk="fz",
                  c="One fights Obsidion until the combat log has named two Ground Smashes and 9.2 s have passed since the first (the windows below end 9 s after "
                    "the first cast), at most to f + 19.5, so One reaches Lathoric before his 24 s")]
    gs = "start 12734 by %d " % OBS_E
    chk = [seen_dor2_premise(),
           E(gs, "wire", after=S["Fight"], before="fz", mn=1,
             quote="OB8: Obsidion casts Ground Smash 12734 in the fight (`sg:277-297`; rows: spell list 84000, 8 s and 8 s): a wire `%s` from the step's start to f + 30 s. Its time "
                   "from the start is not judged: his timers count only while he holds a victim (`sg:273-290`, 8 s and 12 s), and in w2-20261114-115448 the first came 13.4 s "
                   "after the start, the timers' start 5.4 s after it (One reached him late); the two windows below hang on this cast" % gs),
           E("start 10101 by %d " % OBS_E, "wire", anchor=gs, after=S["Fight"], plus=3, within=2.5, mn=1,
             quote="OB8: and his first Knock Away 10101 4 s after the first Ground Smash (12 s against 8 s from one start, `sg:178-179`, `sg:277-297`; rows: Knock Away 840001 at "
                   "12 s in combat): a wire `start 10101 by %d ` 3 to 5.5 s after the first `%s` (w2-20261114-115448: 4.0 s)" % (OBS_E, gs)),
           E(gs, "wire", anchor=gs, after=S["Fight"], plus=7, within=2, mn=1,
             quote="OB8: and the second Ground Smash 8 s after the first (`sg:277-297`): a wire `%s` 7 to 9 s after the first (w2-20261114-115448: 8.03 s)" % gs)]
    s_fight = Step("Fight", "One fights Obsidion: Ground Smash, Knock Away 4 s after it, the second Ground Smash 8 s after it (OB8)", acts, chk, timeout=150)

    # Kill: Lathoric, then Obsidion.
    acts = [lua("trtEv = trtEv or trtSay['4391'] ~= nil or UnitAffectingCombat('player') trtNone = 0 trtNone1 = nil return 'sg kill armed ev=' .. tostring(trtEv)",
                "the fight tick starts clean; the event ran if Lathoric was found, 4391 was heard or One is fighting (no event: none, and the fight loop ends at once)"),
            lua("trtKs = GetTime() trtHL = nil trtSwT = nil trtSwL = nil trtfl() return 'sg ks clock'",
                "the clock of the player's fight with Lathoric, and Lathoric picked (by his first name if need be)"), w(0.5),
            A({"melee": True}, "One holds melee with Lathoric, as a player does: he walks into his reach and faces him"),
            until("trtfl() return GetTime() - trtKs >= 12 or not trtEv", every=0.5, mx=40, mk="k1",
                  c="One fights Lathoric for 12 s: the swing is started again until a blow of One's names him (One is still in combat with Obsidion, so "
                    "combat is no sign of the swing)"),
            lua("trtpk('%s') return 'sg pre'" % LATH, "Lathoric by name for the GM kill below (a frame late)"), w(0.5),
            lua("if trtEv and UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'sg lath=gm' end "
                "return 'sg lath=' .. tostring(UnitName('target'))" % LATH,
                "FALLBACK, named (the lab character's damage): One swings about 35 a second against 14652 + 20514 hp of elites, about 17 min, and Obsidion evades once "
                "One is out of his reach, which takes Lathoric with him; so `.die` kills Lathoric (GM.CreditOnDie: One is the looter, `Commands.cpp:2862`)"), w(1.5),
            lua("TargetByName('%s', true) return 'sg pre'" % OBS, "Obsidion by name (a frame late)"), w(0.5),
            lua("if trtEv and UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'sg obs=gm' end "
                "return 'sg obs=' .. tostring(UnitName('target'))" % OBS, "FALLBACK, named: `.die` on Obsidion, the same reason"), w(2),
            A({"melee": False}, "One lets the melee go"), clear_target(), w(0.5), mark("kz")]
    acts += lread("kt", "return 'sg killed L=' .. tostring(trtLK ~= nil) .. ' O=' .. tostring(trtOK ~= nil)",
                  "a record, not judged: the deaths as the client's chat names them (the summon's line may carry its first name)")
    lath_dead = "hp- %d 0/" % LATH_E
    obs_dead = "hp- %d 0/" % OBS_E
    chk = [seen_dor2_premise(),
           E("hp- %d " % LATH_E, "wire", after=S["Kill"], before="k1", mn=1,
             quote="the player's fight: One's swings land on Lathoric in the 12 s (a wire `hp- %d `); in w2-20261114-115448 none did, the swing never started on the new "
                   "target" % LATH_E),
           E(lath_dead, "wire", after=S["Kill"], before="kz", mn=1,
             quote="OB14: Lathoric the Black dies (14652 hp; the `.die` FALLBACK): wire `%s`; his corpse stays while the summon's 180 s run (TIMED_OR_DEAD_DESPAWN, "
                   "`TemporarySummon.cpp:124-131`); D10" % lath_dead),
           E(obs_dead, "wire", after=S["Kill"], before="kz", mn=1,
             quote="OB14: and Obsidion dies (20514 hp; the `.die` FALLBACK): wire `%s`; D10" % obs_dead)]
    s_kill = Step("Kill", "One fights Lathoric, then the GM kill ends both (OB14's premise)", acts, chk, timeout=120)

    # Loot.
    acts = [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5),
            lua("trtRF = not trtEv if trtRF then SendChatMessage('.npc summon %d', 'SAY') return 'sg corpses=fallback' end return 'sg corpses=fight'" % DOR2_E,
                "FALLBACK, named: no event ran (Obsidion lies immune and nobody came), so a temporary Dorius 8421, the event's own summon, is summoned at the player "
                "(`.npc summon`, never `.npc add`) for the loot clicks, which would otherwise stop the run; the step stays cannot-judge on its premise. Never where the event ran"), w(2),
            lua("if trtRF then TargetByName('%s', true) end return 'sg pre'" % LATH_AKA, "the summon by name (a frame late)"), w(0.5),
            lua("if trtRF and UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'sg lath=gm' end return 'sg lath=fight'" % LATH_AKA,
                "FALLBACK, named: `.die` on the summon (GM.CreditOnDie: One is its looter)"), w(1),
            lua("if trtRF then TargetByName('Obsidion', true) end return 'sg pre'", "Obsidion by name (a frame late)"), w(0.5),
            lua("if trtRF and UnitName('target') == 'Obsidion' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'sg obs=gm' end return 'sg obs=fight'",
                "FALLBACK, named: `.die` on the lying Obsidion, the same reason"), w(1), clear_target(), w(0.5)]
    acts += corpse_reach("rl", LATH, "Lathoric's corpse (Knock Away throws One about the fight)", aka=LATH_AKA)
    acts += [A({"click": LATH_AKA}, "One right-clicks Lathoric's corpse: the Head of Lathoric 10447 (a quest drop). The click goes by the summon's first name, the one the "
                                    "client's by-name search keys it by (UnitName reads Lathoric the Black)"), w(3),
             lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'sg loot1 rows=' .. n", "the pending row confirmed (benilla's LootSlot), the window closed"), w(2)]
    acts += corpse_reach("ro", OBS, "Obsidion's corpse")
    acts += [click(OBS_G, "One right-clicks Obsidion's corpse: the Heart of Obsidion 10446 (a quest drop)"), w(3),
            lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'sg loot2 rows=' .. n", "the pending row confirmed, the window closed"), w(2),
            lua(AUTO_LOOT % ("0", "off")), w(0.5)]
    acts += lread("lq", "return trtq('%s')" % QT_ROB, "OB14: the quest log's 3566 after the loot (complete)")
    acts += status_read("ls", Q_ROB, "OB14: the quest as the server holds it (COMPLETE, not rewarded)")
    acts += lread("li2", "return 'sg items=' .. trtcount(10446) .. '/' .. trtcount(10447)", "a record, not judged (OB14): the bag counts of the Heart 10446 and the Head 10447")
    chk = [E(lath_dead, "wire", after=S["Kill"], before="kz", mn=1, premise=True,
             quote="Lathoric died in the Kill step; otherwise there is nothing to loot and the step cannot be judged"),
           E(obs_dead, "wire", after=S["Kill"], before="kz", mn=1, premise=True,
             quote="and Obsidion died there; otherwise the step cannot be judged"),
           E("sg q=complete", "lua", after="lq", before="lqe", mn=1,
             quote="OB14: the two quest drops complete 3566 (`w0507:2923`, loot templates): the quest log reads it complete (isComplete 1) after the loot"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_ROB, "chat", after="ls", before="lse", mn=1,
             quote="OB14: and the server holds 3566 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`; Thorius ends it)")]
    s_loot = Step("Loot", "One loots both corpses: 3566 completes (OB14)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_talk, s_start, s_fight, s_kill, s_loot])
    assert [s.name for s in steps[1:]] == list(S)
    add("sg-obsidion", "Rise-Obsidion",
        "Searing Gorge: One starts Obsidion's event by 3566: Dorius's six lines, Lathoric, the two spells and the kill, the loot completes 3566 (W2, OB2, OB3, OB5, OB6, OB8, OB14)",
        steps, 520, SETUP_WHY, TRASH_WHY_OBS, {}, {"quests_rewarded": [3367, 3368, 3371, 3372], "quests_absent": [Q_ROB]}, [
            "Measures W2, OB2, OB3, OB5, OB6, OB8, OB14 and records OB4 (SHEET 5: Setup, Accept, Talk, Start, Fight, Kill, Loot; Obsidion 8400, the archaeologist 8417, the quest 3566). "
            "FALLBACKs: the hop, god mode, the `.respawn` if Obsidion is dead, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The accept, the fight, the kill and the loot are "
            "a player's. The windows of Talk and Start are clock windows from the accept's stamp (the lines are not waited for, lesson (e)); Talk picks Lathoric at acc + 36.3 and reads "
            "the says at acc + 37.2, so it ends near acc + 38.5 and Start's attack window opens about 2.5 s before the start line at acc + 41. The speaker of every line is the summon, "
            "20 yd from One by the archaeologist; the say range is the world's ListenRange.Say (40 yd in the shipped conf, 25 yd only as the code's default), so a say is heard "
            "(lab point 5). Kill takes Lathoric first, then Obsidion; Loot then reads each corpse's place by `.gps` and, only when it lies more than 3.5 yd off (Knock Away throws One "
            "about), puts One on it by a FALLBACK `.go xyz` before the click, so no click is out of reach. Kill gives the player 12 s on Lathoric, then a named FALLBACK `.die` ends Lathoric and Obsidion (the lab character's 35 a second cannot "
            "kill 35166 hp of elites before Obsidion evades, w2-20261114-115448); the deaths are judged on the wire. Lathoric is picked and clicked by his first name too: the client's "
            "by-name search keys the summon by its guid's entry (8421, Dorius), while UnitName reads Lathoric the Black. Obsidion and Lathoric cannot path to One and stand 9.8 yd "
            "apart, and each evades 24 s after his victim left his reach, so Fight holds One on Obsidion through his casts (to two Ground Smashes in the combat log, at most f + 19.5) "
            "and Kill turns him on Lathoric before f + 24; the swing on Lathoric is started again until a blow of One's names him. Fight judges the first Ground Smash anywhere in the step and "
            "hangs Knock Away (+3..5.5 s) and the second Ground Smash (+7..9 s) on it: the timers start when Obsidion holds a victim, not at the start line. On a world where the event "
            "never ran a named FALLBACK summons a temporary Dorius 8421 and kills him and the lying Obsidion by `.die`, so both loot clicks act and the run ends instead of stopping. "
            "ROWS: the rows update (in `depends`) writes the event as rows, so nothing is expect-failed on i3 / w1; its divergences (the package README: the fight goes to the "
            "starter only, the reset reaches the summon within 100 yd, the event lasts at most an hour) do not meet One alone. Module defects (SHEET 8.2) are recorded, not "
            "expect-failed. About 6 min. RERUN: Obsidion is a corpse after it and back 500 s after his death; the next Obsidion card's `.respawn` revives him only while the corpse "
            "can still be selected, so on one world run sg-archaeologist, sg-obsidion-reset, then this card, each started right after the last one ended, or space them 520 s (or "
            "each on its own world). Not covered: OB7, OB9, OB10, OB12, OB13, OB15, OB16."])


def card_obsidion_reset():
    S = step_marks(["Accept", "Start", "Evade", "Again", "Clean"])
    setup = setup_obs("Setup: god mode, one hop to the archaeologist, Obsidion's flags and faction before the accept and his AI class read (W2)")
    accept = accept_obs_step()
    acts, chk = start_step(False, S["Start"], hold=False)
    s_start = Step("Start", "Lathoric says 4391 and both attack One (OB6)", acts, [seen_dor2_premise()] + chk, timeout=120)

    # Evade: GM on, the event resets.
    acts = [until("return GetTime() - trtF >= 5", every=0.2, mx=60, mk="e0", c="One fights to 5 s after the start"),
            mark("e"), lua("trtE = GetTime() return 'sg e clock'", "the clock of the evade"),
            say(".gm on", "FALLBACK, the evade: One turns untargetable (a GM), Obsidion and Lathoric lose their target and reset"),
            until("return GetTime() - trtE >= 3", every=0.2, mx=30, mk="e3", c="to 3 s after the GM mode: the window of the despawn closes")]
    acts += [pick(OBS, every=0.5, mx=10), w(0.5)]
    acts += lread("eu", "return trtunit('%s', false)" % OBS, "OB11: Obsidion is alive and out of combat after the evade")
    acts += [mark("ei"), say(".npc info", "FALLBACK, a GM read: Obsidion's flags after the evade"), w(1.0), mark("eie"), clear_target(), w(0.5)] + list(GM_OFF)
    chk = [seen_dor2_premise(),
           E("gone %d" % LATH_E, "wire", after="e", before="e3", mn=1,
             quote="OB11: with no target Obsidion goes home and resets (`ScriptedAI.cpp:88-106`, `sg:181-193`): Lathoric is removed, wire `gone %d` in the 3 s from the GM mode; D12: rows have "
                   "no event (R1)" % LATH_E),
           E("sg unit=ok idle", "lua", after="eu", before="eue", mn=1,
             quote="OB11: after the reset Obsidion lies there again, alive and out of combat (stand state 7, read by his health, not UnitIsDead); D12"),
           E("Unit Flags:", "chat", after="ei", before="eie", mn=1, premise=True,
             quote="OB11: his unit flags after the reset are in the `.npc info` reply, recorded in the chat log (768 expected: lying and immune again)")]
    s_evade = Step("Evade", "One becomes a GM at f + 5: Obsidion resets and Lathoric is gone (OB11)", acts, chk, timeout=90)

    # Again: abandon, accept again.
    acts = [lua("return trtabandon('%s')" % QT_ROB, "One abandons 3566 (the quest log), so the dialog offers it again"), w(2),
            lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the second accept"),
            pick(ARCH, every=0.5, mx=16), w(0.5), click(ARCH_G, "the player's click on the archaeologist opens his dialog"), w(1),
            until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_ROB, every=2, mx=10, mk="acc2",
                  c="the player presses Accept on 3566 again (the clock trtAcc is the second accept)"), w(0.5)]
    acts += lread("a2q", "return trtq('%s')" % QT_ROB, "the quest log's 3566 after the second accept")
    acts += status_read("a2s", Q_ROB, "the quest as the server holds it after the second accept (INCOMPLETE)")
    acts += [mark("a2e")]
    chk = [seen_dor2_premise(),
           E("sg q=open", "lua", after="a2q", before="a2qe", mn=1, premise=True,
             quote="3566 is in the quest log after the second accept; otherwise it was not taken again and the step cannot be judged"),
           E("seen %d " % DOR2_E, "wire", after="acc2", within=2, mn=1,
             quote="OB11: after the reset a new accept starts the event again (`sg:311-327`): wire `seen %d ` in the 2 s from the second accept; D12" % DOR2_E)]
    s_again = Step("Again", "One abandons 3566 and accepts it again: Dorius 8421 is summoned again (OB11)", acts, chk, timeout=120)

    # Clean: second start, evade, abandon.
    acts = [until("return trtSay['4391'] ~= nil or GetTime() - trtAcc >= 46", every=0.5, mx=300, mk="c1", c="the second event runs to Lathoric's 4391, at most 46 s after the second accept"),
            w(2), say(".gm on", "FALLBACK, cleanup: the evade again, so Obsidion lies for the next card"), w(3)] + list(GM_OFF) + [
            lua("return trtabandon('%s')" % QT_ROB, "cleanup, not judged: 3566 is abandoned, so a rerun starts clean"), w(2)]
    s_clean = Step("Clean", "Cleanup, not judged: the second event ends in the evade and 3566 is abandoned", acts, [], timeout=150)

    steps = finish(setup, [accept, s_start, s_evade, s_again, s_clean])
    assert [s.name for s in steps[1:]] == list(S)
    add("sg-obsidion-reset", "Rise-Obsidion",
        "Searing Gorge: One evades Obsidion's event by GM mode at f + 5: Obsidion resets, Lathoric is gone and the accept starts it again (W2, OB2, OB6, OB11)",
        steps, 240, SETUP_WHY, TRASH_WHY_OBS, {}, {"quests_rewarded": [3367, 3368, 3371, 3372], "quests_absent": [Q_ROB]}, [
            "Measures W2, OB2, OB6, OB11 (SHEET 5: Setup, Accept, Start, Evade, Again, Clean; Obsidion 8400, the archaeologist 8417, the quest 3566). FALLBACKs: the hop, god mode, the "
            "`.respawn` if Obsidion is dead, the reads, and the GM mode of Evade (the evade by the player turning untargetable). The accepts are a player's. Clean is not judged. ROWS: the "
            "rows update (in `depends`) writes the event and its evade as rows (the evade ends the event, its failure script resets), so nothing is expect-failed on i3 / w1. C++ "
            "worlds: every judged step is expected green. About 3 min. RERUN: Obsidion lies alive after it; run sg-archaeologist right before it (its corpse is revived by this "
            "card's `.respawn` only while it can be selected) and sg-obsidion after it, or space the Obsidion cards 520 s. Not covered: OB7, OB12."])


def card_archaeologist():
    S = step_marks(["Alive", "Dead"])
    setup = setup_obs("Setup: god mode, one hop to the archaeologist, Obsidion's flags and faction and his AI class read (W2)")

    acts = [pick(ARCH, every=0.5, mx=16), w(0.5), click(ARCH_G, "the player's click on the archaeologist opens his dialog"), w(1.5)]
    acts += lread("vl", "return trtlisted('%s')" % QT_ROB, "AR1: 3566 in the dialog's lists (the frame's form is benilla's, recorded in the line)")
    acts += [CLOSE_DLG, w(1)]
    acts += lread("cl", "return 'sg ' .. trtlist()", "a record, not judged: the dialog is closed (frame=none expected)")
    chk = [E("sg listed=yes", "lua", after="vl", before="vle", mn=1,
             quote="AR1: with a living Obsidion within 166 yd his dialog is the default and offers 3566 (`sg:301-304`, `QuestHandler.cpp:100-113`; the frame and its text are benilla's, recorded in the line)")]
    s_alive = Step("Alive", "One opens the archaeologist's dialog with Obsidion alive: 3566 is offered (AR1)", acts, chk, timeout=60)

    acts = [say(".gm on", "FALLBACK, the death: a GM selects and kills Obsidion"), w(1),
            lua("TargetByName('Obsidion', true) return 'sg pre'", "the pick of Obsidion by name (a frame late)"), w(0.5),
            lua("if UnitName('target') == 'Obsidion' then SendChatMessage('.die', 'SAY') return 'sg died=gm' end return 'sg died=none'", "FALLBACK, the death: `.die` on Obsidion; recorded"), w(2)]
    acts += [lua("TargetByName('Obsidion', true) return 'sg pre'", "Obsidion's corpse by name again: the client drops the selection of a unit that dies (a frame late)"), w(0.5)]
    acts += lread("dd", "if UnitName('target') ~= 'Obsidion' then return 'sg obs=none ' .. tostring(UnitName('target')) end "
                        "return UnitHealth('target') <= 0 and 'sg obs=dead' or 'sg obs=alive'", "the premise: Obsidion is dead (his health, the selection checked)")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(1)]
    # no click: with nothing to offer the archaeologist (a quest giver only, npc flags 2) shows the plain cursor, and a right-click does nothing in the
    # 1.12 client, so the runner's click stops the run (w1-20261114-124328, i2-20261114-124331); the player sees no quest mark over him
    acts += [pick(ARCH, every=0.5, mx=16), w(0.5), FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"),
             w(2), mark("vd"), A({"shot": "vd"}, "AR2: the archaeologist with Obsidion dead: no quest mark over him (by eyes)"), w(0.5), mark("vde")]
    chk = [E("sg died=gm", "lua", after=S["Dead"], before="dde", mn=1, premise=True,
             quote="Obsidion was selected and `.die` sent (recorded died=gm); otherwise he is not there and the step cannot be judged"),
           E("sg obs=dead", "lua", after="dd", before="dde", mn=1, premise=True,
             quote="Obsidion is dead before the dialog opens; otherwise the gate has nothing to read and the step cannot be judged"),
           EYES("vd", "AR2: with no living Obsidion within 166 yd 3566 is not offered (`sg:306-308`, `Player.cpp:14452-14521`; rows: the quest's RequiredCondition, on both modes): "
                      "the archaeologist, a quest giver only, has nothing to offer, so no quest mark stands over him and the player's right-click opens no dialog (the 1.12 client "
                      "gates a quest giver's cursor on its quest status, benilla `cursor_mode.rs:612-623`); read by eyes against the Alive step, where his mark stood")]
    s_dead = Step("Dead", "Obsidion dies by GM: the archaeologist no longer offers 3566, no quest mark over him (AR2)", acts, chk, timeout=90)

    steps = finish(setup, [s_alive, s_dead])
    assert [s.name for s in steps[1:]] == list(S)
    add("sg-archaeologist", "Rise-Obsidion",
        "Searing Gorge: the archaeologist's dialog offers 3566 with Obsidion alive and not after his death (W2, AR1, AR2)",
        steps, 100, SETUP_WHY, TRASH_WHY_OBS, {}, {"quests_rewarded": [3367, 3368, 3371, 3372], "quests_absent": [Q_ROB]}, [
            "Measures W2, AR1, AR2 (SHEET 5: Setup, Alive, Dead; the archaeologist 8417, Obsidion 8400, the quest 3566). FALLBACKs: the hop, god mode, the `.respawn` if Obsidion is dead, "
            "the reads, and the GM kill of Obsidion (recorded died=gm). The dialog is a player's. With Obsidion dead the archaeologist has nothing to offer, so the 1.12 client "
            "draws no quest mark over him and makes no right-click on him (the plain cursor); a click would stop the run, so Dead is a shot read by eyes. ROWS: the rows update (in `depends`) gates 3566 on a living Obsidion "
            "(RequiredCondition), so nothing is expect-failed on i3 / w1; the gate refuses the quest without him on both modes (the C++ alone would let it be taken with no event, "
            "the package README). C++ worlds: every step is expected green. About 1 min. RERUN: Obsidion is a corpse after it (back 500 s after his death); run this card first, "
            "then sg-obsidion-reset right after it (its `.respawn` revives the corpse while it can be selected), then sg-obsidion, or space the Obsidion cards 520 s."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Searing-Gorge/sg_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Searing-Gorge/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: One (Alliance): both quests are Alliance only; Dorius is an Ironforge dwarf on the Escortee faction, the archaeologist neutral.")
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the click on the letter, the loot and the turn-ins where the flow can be played; GM only for the setup "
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
    L.append('module = "mod-zone-searing-gorge"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sg"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Searing Gorge"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-searing-gorge/",')
    L.append("]")
    L.append('dungeon = "Searing Gorge"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-searing-gorge/", "rows:%s" % ROWS_UPDATE, "trt:crates/trt/"]:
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
    L.append("quests_rewarded = %s" % tv(c.setup["quests_rewarded"]))
    L.append("quests_absent = %s" % tv(c.setup["quests_absent"]))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "clear" if cid.startswith("sg-suntara") else "n/a"
        self.setup = setup
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout))


def main():
    card_suntara()
    card_suntara_lost()
    card_obsidion()
    card_obsidion_reset()
    card_archaeologist()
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
