import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Ashenvale/av_cards.py"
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
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'av <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'av %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'av %s ok ' .. t end return 'av %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("av %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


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
    return E("av unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'av %s=fallback' end return 'av %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'av %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'av %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)



# ==== Ashenvale pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "av_floor.tsv"), "test-cases/Ashenvale/av_cards.py", check=CHECK_ONLY)

FEERO, FEERO_E, FEERO_G, DELGREN_G = "Feero Ironhand", 4484, 32783, 32431
MUG, MUG_E, MUG_G, KARANG_G = "Muglash", 12717, 33115, 34184
RUUL, RUUL_E, RUUL_G, CAGE_G = "Ruul Snowhoof", 12818, 32333, 48166
TOREK, TOREK_E, TOREK_G, RAIDER_G, RAIDER_E = "Torek", 12858, 32373, 32378, 12859
BRAZ_G, BRAZ_E = 47873, 178247
Q_FE, QT_FE = 976, "Supplies to Auberdine"
Q_MU, QT_MU = 6641, "Vorsha the Lasher"
Q_RU, QT_RU = 6482, "Freedom to Ruul"
Q_TO, QT_TO = 6544, "Torek's Assault"
Q_FW, QT_FW = 6621, "King of the Foulweald"
# the escort's guard: 30 % of his health (the wire's `seen <entry> hp N/N` of r1), the hits on him that fire the lab's FALLBACK blow
GUARD = {FEERO: (FEERO_E, 532, 160), MUG: (MUG_E, 847, 254), RUUL: (RUUL_E, 1238, 371), TOREK: (TOREK_E, 1432, 430)}
FEERO_AT = (3176.71, 188.245, 3.62)  # Feero's spawn 32783 (`cre`)
MUG_AT = (3341.65, 1004.38, 3.898)  # Muglash's spawn 33115
RUUL_AT = (3347.35, -694.70, 159.93)  # Ruul's cage spawn 32333
TOREK_AT = (1778.68, -2241.09, 107.94)  # Torek's spawn 32373
AWAY_AT = (3070.65, 82.17)  # 150.0 yd south-west of Feero's spawn, open ground, no spawn within 45 yd
MID_AT = (3123.68, 135.2)  # 75 yd from the spawn on the same line (a leg is at most 150 yd)
AWAY_MIN = 110  # yd: a walk that left One nearer than this to Feero's spawn is finished by the fallback
FB_AWAY = FLOOR.go(1, AWAY_AT[0], AWAY_AT[1], 47.6, "away: 150 yd south-west of Feero's spawn, open ground")
FB_DELGREN = ".go creature %d" % DELGREN_G
for (a, b, lo, hi) in [(MID_AT, FEERO_AT, 74, 76), (AWAY_AT, FEERO_AT, 149.5, 150.5)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)

CLS = {  # the escorts' AI class: the module's class on a C++ world, the table's today / the rows package's on a rows world
    "feero": ("npc_feero_ironhandAI", ["AggressorAI", "CreatureEventAI"]),
    "mug": ("npc_muglashAI", ["AggressorAI", "CreatureEventAI"]),
    "ruul": ("npc_ruul_snowhoofAI", ["AggressorAI", "CreatureEventAI"]),
    "torek": ("npc_torekAI", ["AggressorAI", "CreatureEventAI"]),
    "fw": ("npc_enraged_foulwealdAI", ["AggressorAI", "CreatureEventAI"]),
}

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per broadcast text (benilla, unverified)
    "1292": "move quickly", "1372": "looks like we", "1294": "Assassins from that cult", "1373": "evil presence", "1309": "A paladin",
    "1310": "woodwork", "1374": "These three again", "1313": "without the Purifier", "1499": "finish you off", "1315": "Well done! I should be fine",
    "8566": "group of your allies", "8555": "tough fight", "8556": "Put it out", "8410": "Now we must wait", "8412": "Be on your guard",
    "8569": "We have done it", "8558": "deepest gratitude", "8564": "patrol the area", "8565": "return to Zoram", "8265": "Thank you for freeing me",
    "8284": "Everyone ready", "8278": "move out", "8282": "Prepare yourselves", "8280": "Silverwing is ours", "8281": "report that the outpost",
    "8398": "attacks Karang", "8350": "little gnat", "8351": "cannot be stronger", "-1780221": "douse the flame", "-1780222": "tested my patience",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_AV = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtQT = nil trtDW = {} trtDT = 0 trtDB = 0 trtLD = nil trtQF = nil "
    # the record: monster says / emotes (first hearing, count, speaker), the `.gps` parse, the quest log's failed event, the hostile deaths of trtDW's names
    # (the combat log's "<name> dies." only: a kill of the lead's also prints "You have slain <name>!", and in r1 i1-20261114-180453 the two lines of each kill
    # counted twice, so the assassins' fight ended after two of four), and the hits on the escort trtEN (the creature-vs-creature melee and spell lines)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if not trtQF and trtQT and trtqx(trtQT) == -1 then trtQF = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local s = tostring(arg1) if string.find(s, ' dies', 1, true) then "
    "for _, n in ipairs(trtDW) do if string.find(s, n, 1, true) then trtDT = trtDT + 1 trtLD = GetTime() break end end end "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS' or event == 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE' then local s = tostring(arg1) "
    "if trtEN and string.find(s, trtEN .. ' for ', 1, true) then local _, _, d = string.find(s, trtEN .. ' for (%d+)') trtEH = (trtEH or 0) + (tonumber(d) or 0) end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtQF = nil trtDT = 0 trtDB = 0 trtLD = nil return 'watch' end "
    # a text heard inside [b + lo, b + hi] on the Lua clock; the forbid form: not earlier than b - 1
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'av say' .. k .. '=none' end if not b then return 'av say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'av say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'av say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtnosay(k, b) local t = trtSay[k] if not t or t >= b - 1 then return 'av nosay' .. k .. '=ok' end "
    "return 'av nosay' .. k .. '=early dt=' .. string.format('%.1f', t - b) end "
    "function trtspk(k, n) local s = trtSpk[k] if s and string.find(s, n, 1, true) then return 'av spk' .. k .. '=ok' end return 'av spk' .. k .. '=off ' .. tostring(s) end "
    "function trtn(k) return 'av n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    "function trtqx(t) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) if ti == t then return d end end return nil end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'av q=complete' elseif d == -1 then return 'av q=failed' end return 'av q=open' end end return 'av q=absent' end "
    # a unit as the lead sees it (alive is read by the health: a unit in stand state 7 is UnitIsDead to the 1.12 client)
    "function trtunit(n, near) if UnitName('target') ~= n then return 'av unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'av unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'av unit=far' end "
    "return 'av unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end return 'av dlg=' .. tostring(t) end "
    # the accept by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'av abandon=yes' end end return 'av abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the use of an item by its bag slot (a player's right click); true once used
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return true end end end return false end "
    # the loot of the open window: every slot
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return false end for i = n, 1, -1 do LootSlot(i) end return true end "
    # the player's auto-attack state (trtSwing, set by PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT): AttackTarget() toggles the swing, so trtswing() starts
    # it only when it is off; trtreach() starts it only once the target has stood within 9.9 yd (CheckInteractDistance 3) for a second, the follow or the
    # melee hold walking the lead the last yards in, so no swing is started out of reach
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtreach() if CheckInteractDistance('target', 3) then trtIR = trtIR or GetTime() if GetTime() - trtIR >= 1 then trtswing() end else trtIR = nil end end "
    # the escort n as the lead's follow: selected, alive, followed (a tick; false = go on). With df the tick also defends him as the escort's
    # player does: when n fights, the lead takes his target (AssistUnit on the unit token), follows it and swings once in reach, until it is dead (the
    # health, never UnitIsDead), then follows n again. With fb, a defence that lasts fb seconds ends by one named FALLBACK `.aoedamage` (the lab
    # character's damage; the escort's fights are not the step's subject where fb is given). With ns the defence starts no swing: the client refuses
    # FollowUnit on a hostile, so a lead whose escort fights away from him never closes in, and trtreach's 9.9 yd swing is refused out of melee reach
    # (r2 i1-20261114-222415: five `swing refused: range` while Torek's outpost defenders fought him 10-25 yd off the lead).
    # The escort's guard (trtguard, every follow and fight tick): the hits on the escort trtEN are summed from the combat log, and at trtEG (30 % of his
    # health) the lab's FALLBACK blow (`.aoedamage 20000 40`, the player's valid targets only: the escort is friendly) ends the fight around him, at most
    # once in 5 s, because the lab character cannot hold an ambush off him (r1 i1-20261114-180453: the assassins killed Feero, `hp- 4484 0/532`)
    "function trtguard() if trtEN and (trtEH or 0) >= (trtEG or 99999) and GetTime() - (trtGA or 0) >= 5 then trtEH = 0 trtGA = GetTime() trtGN = (trtGN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 40', 'SAY') end end "
    "function trtkm(n, df, fb, ns) trtguard() if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "if fb and not trtKA and GetTime() - trtDS > fb then trtKA = true SendChatMessage('.aoedamage 5000 30', 'SAY') end "
    "if not ns then trtreach() end FollowUnit('target') return false end trtDf = nil end "
    "if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 then "
    "trtDf = true trtIR = nil trtDS = GetTime() trtKA = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName(n, true) end "
    "FollowUnit('target') return false end "
    # one tick of a fight: a hostile of the names as the target (picked by name, else the nearest enemy), within the client's range rng when given (4: 28 yd;
    # r1 i1-20261114-183329 picked a static Thistlefur Totemic far off the ambush), the swing started once in reach (trtreach); true when
    # `need` deaths of trtDW's names were counted since trtDB, or when none has been left for 4 ticks. After `aoe` seconds of the fight (nil: never) a
    # named FALLBACK `.aoedamage` ends it once (the lab character's damage is about 35 a second)
    "function trtft(names, need, aoe, rng) trtguard() local function ok() local n = UnitName('target') if not (UnitExists('target') and n and UnitCanAttack('player', 'target') "
    "and (not rng or CheckInteractDistance('target', rng)) "
    "and UnitHealth('target') > 0) then return false end for _, m in ipairs(names) do if n == m then return true end end return false end "
    "if not trtFS then trtFS = GetTime() end "
    "if aoe and not trtAoe and GetTime() - trtFS > aoe then trtAoe = true SendChatMessage('.aoedamage 5000 30', 'SAY') end "
    "if not ok() then trtIR = nil for _, n in ipairs(names) do TargetByName(n, true) if ok() then break end end end if not ok() then TargetNearestEnemy() end "
    "if ok() then trtNone = 0 trtNone1 = nil trtreach() return trtDT - trtDB >= need end "
    "ClearTarget() trtNone = (trtNone or 0) + 1 if trtNone == 1 then trtNone1 = GetTime() end return trtNone >= 4 or (trtDT - trtDB >= need and trtNone >= 1) end "
    # a unit by name found: selected and alive (a pick that finds nothing keeps the selection)
    "function trtfind(n) TargetByName(n, true) return UnitName('target') == n and UnitHealth('target') > 0 end "
    "trtNone = 0 trtNone1 = nil trtIR = nil trtFS = nil trtAoe = nil return 'av helpers'")


def sayread(tag, base, specs, spk=None, what="", wait=0.6):
    """The monster-say record: each (key, lo, hi) heard inside base + lo - 1 .. base + hi + 0.5 (the Lua clock against the runner's marks, which are
    up to 0.5 s late), the speakers of `spk` (key, name)."""
    parts = ["trtsayat('%s', %s, %g, %g)" % (k, base, lo - 1, hi + 0.5) for (k, lo, hi) in specs]
    parts += ["trtspk('%s', '%s')" % (k, esc(n)) for (k, n) in (spk or [])]
    return lread(tag, "return " + " .. ' ' .. ".join(parts), what, wait=wait)


def sayE(tag, key, quote):
    return E("av say%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def spkE(tag, key, quote):
    return E("av spk%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def nosayE(tag, key, quote):
    return E("av nosay%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def setup_esc(lead, name, gid, at, clears, cls, flags, text, sw, extra=None):
    """The Setup: god mode, the clears (each a `.go xyz` and an `.aoedamage`), the hop to the giver, his premises and the AI class, the player again."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_AV, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    for (x, y, z, r, why) in clears:
        acts += [say(FLOOR.go(1, x, y, z, why), "FALLBACK, setup: %s" % why), w(1.5),
                 say(".aoedamage 5000 %d" % r, "FALLBACK, the trash: every hostile within %d yd dies (the player's valid targets only; the wire deaths are recorded)" % r), w(2)]
    acts += [say(".go creature %d" % gid, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % sw), w(8)]
    acts += here("sp", at[0], at[1], at[2], 15, "the place read after the hop: on %s's level, within reach" % name)
    acts += [pick(name, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(name), "%s: alive, within 11 yd of %s, out of combat" % (name, lead))
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected %s" % name)
    if extra:
        acts += extra[0]
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put %s on %s's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge" % (lead, name)),
           unit_premise("v0", name, "%s's escort is not running" % name, near=True),
           E("npcFlags: %s." % flags[1], "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest %s is a quest giver (npc flags %s, `w0510`); otherwise an earlier run's escort is not over (he is back after its respawn) and the card cannot be judged" % (name, flags[1])),
           E("Faction: %s." % flags[0], "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest %s has faction %s (`w0510`); otherwise cannot judge" % (name, flags[0]))]
    chk += aiinfo_checks("ai", cls, name, "AggressorAI from his template today (ai_name ''), CreatureEventAI from the rows package")
    if extra:
        chk += extra[1]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_esc(lead, name, gid, qid, qt, row, fac, mv, hold, says=(), spk=(), extra_acts=(), more=()):
    """The accept by the giver's own dialog (`.quest add` passes no giver, so no hook), then his flags and faction at acc+1, his first move, the say record.
    says: (key, lo, hi, quote); spk: (key, speaker, quote); mv: (entry, mark window start, width)."""
    acts = [lua("trtAcc = nil trtQT = '%s' return trtwatch()" % esc(qt),
                "the record is armed afresh at the accept (no earlier run's clock is left); the quest log's event watches %d" % qid),
            pick(name, every=0.5, mx=16), w(0.5),
            click(gid, "the player's click on %s opens his quest dialog" % name), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(qt), every=2, mx=10, mk="acc",
                   c="the player presses Accept on %d \"%s\" (the clock trtAcc is the accept: the module's hook runs at it)" % (qid, qt)), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += lread("ap", "return trtAcc and 'av accept=pressed' or 'av accept=none'", "the accept was pressed on the dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % esc(qt), "the quest log's %d after the accept" % qid)
    acts += status_read("qs", qid, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += list(extra_acts)
    acts += [hold_until("trtAcc", hold)]
    if says or spk:
        acts += sayread("sy", "trtAcc", [(k, lo, hi) for (k, lo, hi, q) in says], [(k, n) for (k, n, q) in spk],
                        "%s: the texts in the monster-say record inside their windows (benilla, unverified)" % row)
    acts += [mark("ae")]
    chk = [E("av accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="the dialog opened on the click and its Accept was pressed (the flow's own read; the title is benilla's and only recorded); otherwise the accept was not "
                   "played and the step cannot be judged"),
           E("av q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="%d is in the quest log and neither complete nor failed after the accept; otherwise the accept did not happen" % qid),
           E("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after="qs", before="qse", mn=1,
             quote="the server holds %d as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)" % qid),
           E("Faction: %s." % fac, "chat", after="f1", before="f1e", mn=1,
             quote="%s: at the accept he takes faction %s until his respawn (`av`, `SetFactionTemporary`): `.npc info` at the accept + 1 s says \"Faction: %s.\"; D1: rows have no "
                   "accept hook, he keeps his own faction (R1)" % (row, fac, fac)),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="%s: and his npc flags go to 0, so there is no second accept while he walks (`esc:513`, `Start`): \"npcFlags: 0.\"; D1" % row),
           E("move %d " % mv[0], "wire", after=mv[1], within=mv[2], mn=1,
             quote="%s: after the accept he moves along `script_waypoint` %d (`esc:468-527`, `swp`): his first wire `move %d ` in the window from %s; D1: rows have no path, "
                   "he stands (R1); this is the premise of every later step" % (row, mv[0], mv[0], mv[1]))]
    chk += [sayE("sy", k, q) for (k, lo, hi, q) in says]
    chk += [spkE("sy", k, q) for (k, n, q) in spk]
    chk += list(more)
    return Step("Accept", "%s accepts %d through %s's dialog: faction, npc flags, his first move (%s)" % (lead, qid, name, row), acts, chk, timeout=90)


def moved_block(name, secs, dist, at):
    """The premise of every later step: the escort moves (the lead, who follows him, stands > dist yd from his spawn `secs` s after the accept)."""
    e, hp, g = GUARD[name]
    acts = [lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            lua("trtEN = '%s' trtEG = %d trtEH = 0 trtGA = nil trtGN = 0 return 'av guard armed'" % (esc(name), g),
                "the escort's guard: the hits on %s are summed, and at %d (30 %% of his %d) a FALLBACK `.aoedamage 20000 40` ends the fight around him, "
                "at most once in 5 s (the lab character cannot hold an ambush off him)" % (name, g, hp)),
            until("trtkm('%s', false) return GetTime() - trtAcc >= %d" % (esc(name), secs), every=1, mx=secs + 40, mk="p0",
                  c="the lead follows %s (FollowUnit, a player's) to %d s after the accept" % (name, secs))]
    acts += from_point("pm", at[0], at[1], "the escort has left his spawn: the lead, following, stands away from it")
    acts += [lua("trtMoved = trtD ~= nil and trtD > %d return 'av moved=' .. tostring(trtMoved)" % dist,
                 "the escort moved if the lead, who follows him, is more than %d yd from the spawn" % dist)]
    acts += lread("mv", "return 'av moved=' .. tostring(trtMoved)", "the premise of the step and of every later one: %s walks the path" % name)
    return acts


def moved_premise(name):
    return E("av moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort moves: the lead, who follows %s, stands away from his spawn after the accept; otherwise he stands (D1, rows, R1) and the step cannot be judged" % name)


def fight_acts(tag, names, need, aoe, why, rng=4):
    """A fight as a player plays it: melee hold, the swing started once per target, `need` deaths (cumulative since the card's baseline) or none left;
    the tag's mark is the last death (the chat event's clock, else the first empty tick). A target is picked within the client's range rng (4: 28 yd),
    and the lead turns to it on every tick (the facing rule)."""
    nm = "{" + ", ".join("'%s'" % esc(n) for n in names) + "}"
    return [lua("trtFS = nil trtAoe = nil trtNone = 0 trtNone1 = nil trtIR = nil return 'av fight armed'", "the fight tick starts clean"),
            A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach"),
            until("return trtft(%s, %d, %s, %s)" % (nm, need, aoe if aoe else "nil", rng if rng else "nil"), every=0.5, mx=720, mk=tag, face=True,
                  c="%s; a FALLBACK `.aoedamage` ends it once if it lasts %s s (the lab character's damage), at most 360 s" % (why, aoe or "never")),
            lua("trt%s = trtLD or trtNone1 or GetTime() return 'av %s clock'" % (tag.upper(), tag), "the clock of the last death: the chat line's event, else the first empty tick"),
            A({"melee": False}, "the lead lets the melee go and stops swinging before he follows again")]


def deaths_arm(names):
    """The hostile deaths counted from here: the names, a fresh baseline."""
    return lua("trtDW = { %s } trtDB = trtDT return 'av deaths armed'" % ", ".join("'%s'" % esc(n) for n in names),
               "the death count starts here: the names of this step's hostiles, a fresh baseline")


def follow_until(name, cond, tag, why, df=False, mx=200, fb=None, ns=False):
    """The follow tick until cond; a defending follow (df) turns to the target on every tick (the facing rule: r1 i3-20261114-183202 had a swing refused
    "facing" in a defence); ns: the defence selects and faces but starts no swing (see trtkm)."""
    return until("trtkm('%s', %s, %s, %s) return %s" % (esc(name), "true" if df else "false", fb if fb else "nil", "true" if ns else "nil", cond),
                 every=0.5, mx=mx, mk=tag, c=why, face=df)


def esc_read(tag, name):
    """The premise read of a step after a fight: the escort's quest has not failed (the quest log's event) and he is not dead (the guard's own count is
    recorded with it)."""
    return lread(tag, "return 'av esc=' .. (trtQF and 'failed' or 'on') .. ' guard=' .. tostring(trtGN or 0)",
                 "the premise: %s's escort is on (the quest log has not failed it); the guard's FALLBACK blows so far are recorded" % name)


def esc_premise(tag, name):
    return E("av esc=on", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s's escort is still on at the step's start (the quest log has not read it failed); otherwise he died or was lost in a step before "
                   "and this step cannot be judged" % name)


def esc_alive(step_mark, name, before):
    e = GUARD[name][0]
    return F("hp- %d 0/" % e, "wire", after=step_mark, before=before,
             quote="%s survives the step's fight: no wire `hp- %d 0/` from the step's start to its last read (the lead defends him, the guard's FALLBACK blow at "
                   "30 %% of his health)" % (name, e))


ROWS_FAIL = ("none. The rows updates 20261114200000 (SHEET 8.2 R1: the AI class, the accept hook and the path as rows), 20261115090000 (Muglash's wave and impatience "
             "timers set at the evade, as the C++ Reset) and 20261117030000 (the module fixes as rows: Torek's raiders follow him, Feero's ambushers attack Feero, "
             "Balizar's attack makes Feero say 1499, a summon's live despawn counts down, the banner ends the Foulweald event within 5 yd, the escort state) are in "
             "`depends`, so no step is expect-failed and every judged step is expected green on the rows world too.")


def hdr_world(lead_line, covers_line):
    return (
        "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-ashenvale loaded: the escorts' and the event's scripted AI, the accept hooks, the brazier "
        "and the mound hooks) and on a rows world (rows run: i3 / w1, the module not loaded: the rows update 20261114200000, in `depends`, writes the escorts, the event, "
        "the accept hooks, the brazier and the mound as rows, and 20261117030000 brings them to the fixed C++ (8bb8a7b11); the D-notes in the quotes describe the world before it). The world picks the mode; the card neither cleans nor switches it, and the Setup records the unit's AI class as the world proof (W2). "
        + lead_line + " God mode keeps the lead alive. Quote keys: av = modules/mod-zone-ashenvale/src/ashenvale.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, "
        "w0510 = sql/database_updates/world/20260510092659_world.sql, cre = sql/base/tw_world_creature.sql, swp = sql/base/tw_world_script_waypoint.sql; the rows of "
        "SHEET 1 (FE, MU, RU, TO, FW, W, Q) are cited in the quotes. " + covers_line + " Setup is the shortest legal way to the subject: god mode, the clears where "
        "the SHEET lists hostiles by the path, one hop, the premises and the AI read; the accept, the follow, the fights, the click, the item use and the loot are a "
        "player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise), the client's quest log beside it; the dialog frames, "
        "the monster texts and their speakers, the wire forms and the GO reads are unverified until a first run. A spawn or a despawn is read after `.gm off` and at "
        "least 2 s (a GM is sent what a player is not). The monster-say record keeps the Lua clock: a say window is read against the clock of its mark, one second early "
        "to cover the runner's late marks; a forbid on a monster text is that record's lower bound, and a chat forbid has a `.gps` reply inside its window. Every window "
        "hangs on a mark set inside its own step, or on a clock of the step's own `until` where a mark of an earlier step is offset (a mark reference takes only `name` "
        "or `name+N`, so a window that opens before its mark opens at the step's start). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")


H_ONE = "Lead faction: One (Alliance): 976 is Alliance only, Feero and Delgren are Maestra's Post's."
H_ORKO = "Lead faction: Orko (Horde): %s is Horde only, the giver stands in %s."
SETUP_WHY = "the fixed cost of a run: the clears the path needs, one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"


# The static spawns (`cre`) of the entries the escorts' events summon, within 160 yd of each escort's path: a static streamed in, respawned or wandering
# into view gives the same `seen <entry> ` and `attack start by <entry> on ` as a summon, so those checks bar the statics' wire guids
# (0xF130 << 48 | entry << 24 | the spawn's guid, the low part being the database guid: a lab point) and the corpses (" hp 0/").
STATICS = {
    12896: [32581, 32582, 32586, 32587, 32588, 32589, 32590, 32591],  # Silverwing Sentinel, Silverwing Outpost
    12897: [32592, 32593, 32595, 32596, 32597, 32598],  # Silverwing Warrior
    3921: [32440, 32441, 32442, 32443, 32444, 32445, 32446, 32447, 32448, 32449, 32450],  # Thistlefur Ursa, Thistlefur Village
    3922: [32452, 32453, 32454, 32455, 32456, 32457, 32458, 32459, 32460, 32461, 32462, 32463, 32464, 32465, 32466, 32467],  # Thistlefur Totemic
    3926: [32524, 32525, 32526, 32527, 32528],  # Thistlefur Pathfinder
    3711: [32735],  # Wrathtail Myrmidon, by Muglash's path
    3712: [32736, 32737, 32738, 32739, 32740, 32741, 32742, 32743, 32745, 32746, 32747, 32748],  # Wrathtail Razortail
    3713: [32751, 32758, 32791, 32795, 32803, 32805],  # Wrathtail Wave Rider
    3715: [32761, 32763, 32764, 32765, 32766, 32767, 32768, 32769, 32770, 32771, 32772, 32773],  # Wrathtail Sea Witch
}


def nostatic(entry):
    """The `without` of a summon's wire check: the corpses and every static spawn of the entry by the path."""
    return [" hp 0/"] + ["0x%x" % ((0xF130 << 48) | (entry << 24) | g) for g in STATICS.get(entry, [])]


# ---------------------------------------------------------------------------------------------------------------------------------------- Feero
def feero_setup():
    return setup_esc("One", FEERO, FEERO_G, FEERO_AT, [], CLS["feero"], ("123", "2"),
                     "Setup: god mode, one hop to Feero, his flags and faction before the accept and his AI class read (W2)", "Feero at Maestra's Post")


def feero_accept():
    return accept_esc("One", FEERO, FEERO_G, Q_FE, QT_FE, "FE1-FE3", "10", (FEERO_E, "acc+1", 5), 7,
                      says=[("1292", 0, 3, "FE1: at the accept he says 1292 (`av:732`; benilla's text and speaker unverified): the record holds it in acc..acc+3; D1: rows have no accept hook (R1)")])


def card_feero_lost():
    S = step_marks(["Accept", "Away", "Back"])
    setup, accept = feero_setup(), feero_accept()

    acts = [walk(MID_AT[0], MID_AT[1], "FE13: the lead runs south-west away from his path, first leg (a leg is at most 150 yd; on foot)"),
            walk(AWAY_AT[0], AWAY_AT[1], "the second leg, 150 yd from his spawn: over the lost check's 100 yd from Feero, who runs east")]
    acts += from_point("ad", FEERO_AT[0], FEERO_AT[1], "the premise that the lead is beyond the lost check's 100 yd from Feero's spawn")
    acts += fallback_go(FB_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring the lead 110 yd off (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += from_point("ar", FEERO_AT[0], FEERO_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'av ad away' or 'av ad near'" % AWAY_MIN, "the distance from Feero's spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'av l clock'", "the clock of the arrival away"),
             until("return trtq('%s') == 'av q=failed'" % esc(QT_FE), every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 976 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = GetTime() return 'av f clock'", "the clock of the fail: the Back step's windows hang on it")]
    acts += lread("qf", "return trtq('%s')" % esc(QT_FE), "FE13: the quest log's 976 after the lost check")
    acts += status_read("fs", Q_FE, "FE13: the quest as the server holds it after the loss (FAILED)")
    acts += lread("n13", "return trtn('1372')", "FE4 forbid: Feero's 1372 (said at point 14) is not in the record in this step (0 expected)")
    acts += gps_probe("pg") + [mark("pge")]
    acts += [hold_until("(trtQF or trtF)", 20, mk="f20")]
    chk = [E("move %d " % FEERO_E, "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="Feero runs when the lead goes: a wire move of 4484 between the step's start and the arrival away; otherwise the step cannot be judged (D1: rows have no escort)"),
           E("av ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="the lead stands farther than %d yd (2D) from Feero's spawn after the run (150 yd; Feero runs east, his path leaves the spawn at about 0 to 20 degrees and the lead went "
                   "south-west): beyond the lost check's 100 yd (`esc:307-327`); otherwise cannot judge" % AWAY_MIN),
           E("av q=failed", "lua", after="l", before="qfe", mn=1,
             quote="FE13: the lead is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 976 (`esc:307-327`, `esc:168-178`, `Player.cpp:15994`): "
                   "the quest log reads it failed (isComplete -1) at most 15 s after the arrival away (the fail mostly comes on the way); D6: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_FE, "chat", after="fs", before="fse", mn=1,
             quote="FE13: and the server holds 976 as FAILED (`.quest status`, `Commands.cpp:4276`)"),
           E("av n1372=0", "lua", after="n13", before="n13e", mn=1,
             quote="FE4: Feero's 1372 (point 14, after the lost lead's step is over) is never in the monster-say record in this step: the escort is over before he gets there"),
           F("Quest ID: %d - [COMPLETE]" % Q_FE, "chat", after=S["Away"], before="pge",
             quote="976 is never complete while the lead is away (the escort never reaches point 30): no `.quest status` reply in the step says 976 is [COMPLETE] (the reply's "
                   "own \"[Prevent] Quest ID: 973 - [COMPLETE]\" line is another quest's, r1 i1-20261114-175454); a `.gps` reply is inside the window"),
           E("gone %d " % FEERO_E, "wire", after=S["Away"], before="f20", mn=1,
             quote="FE13: after the fail Feero goes home and is gone (`esc:316-318`, `esc:332-349`): a wire `gone %d ` in the step, to 20 s after the fail (r1: 2 s after it, "
                   "while the lead was still on his way); D6" % FEERO_E),
           E("seen %d hp 532/532 at 3176.7 188.2" % FEERO_E, "wire", anchor="gone %d " % FEERO_E, after=S["Away"], plus=4, within=12, mn=1,
             quote="FE13: and he is back after his respawn at his spawn (`esc:180-195`): a wire `seen %d ` at his spawn point in gone + 4..16 s (r1: gone + 7.4 and 7.9 s, "
                   "seen from the away spot); D6" % FEERO_E)]
    s_away = Step("Away", "The lead runs 150 yd away from the escort: the lost check fails 976, Feero is gone and back at his spawn (FE13)", acts, chk, timeout=170)

    acts = lread("bq", "return trtq('%s')" % esc(QT_FE), "the premise: 976 failed in the step before")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back toward Maestra's Post, first leg"),
             walk(FEERO_AT[0] - 4, FEERO_AT[1] - 4, "the second leg: 4 yd from Feero's spawn")]
    acts += from_point("hm", FEERO_AT[0] - 4, FEERO_AT[1] - 4, "the place of the wait")
    acts += fallback_go(FB_DELGREN, "not trtD or trtD > 15", "home", "the walk did not bring the lead to Feero's spawn (a blocked leg): Delgren's spot by `.go creature`, then the player again")
    acts += [hold_until("trtF", 41, mk="b41"), pick(FEERO, every=0.5, mx=16), w(0.5)]
    acts += npc_info("ni2", "FE13: Feero, back at his spawn, flags and faction")
    acts += [lua("return trtabandon('%s')" % esc(QT_FE), "cleanup, not judged: the failed 976 is abandoned, so av-feero can take it"), w(2)]
    chk = [E("av q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Feero never left and the step cannot be judged"),
           E("Faction: 123.", "chat", after="ni2", before="ni2e", mn=1,
             quote="FE13: back at his spawn he has faction 123 (`esc:180-195`, `w0510`); D6"),
           E("npcFlags: 2.", "chat", after="ni2", before="ni2e", mn=1,
             quote="FE13: and the quest giver flag (npc flags 2); D6")]
    s_back = Step("Back", "The lead walks back to Maestra's Post: Feero stands at his spawn with faction 123 and the quest giver flag (FE13)", acts, chk, timeout=180)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-feero-lost", "Supplies-to-Auberdine",
        "Ashenvale: One runs 150 yd away from Feero's escort: the lost check fails 976 and Feero is back after 10 s (W2, FE1-FE3, FE13)",
        steps, 150, SETUP_WHY, "none", "no hostile stands by Feero's path or the away spot: the only spawns within 20 yd of his path are friendly or a GM-only trigger NPC",
        {}, {"quests_rewarded": [973], "quests_absent": [Q_FE]}, "One", H_ONE, [
            "Measures W2, FE1, FE2, FE3, FE13 (SHEET 5: Setup, Accept, Away, Back; Feero 4484, the quest 976). FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, "
            "`.quest status`), and a `.go xyz` to the away spot or Delgren's spot only if a walk is blocked. The accept, the run away and the walk back are a player's, on foot in two legs. "
            "SHEET point not followed: the candidate away spot (3060, 90) has two floors (61.0 and 46.2) over terrain 39, so the away spot is 150 yd south-west of the spawn at "
            "(3070.65, 82.17), one floor, no creature within 45 yd. Deviations: the windows that open before their mark open at the step's start (no negative mark offsets), and "
            "1372 is forbidden as a count of zero in the monster-say record. KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is expected green. About 3 min. "
            "RERUN: Feero is back 10 s after the fail and the failed 976 is abandoned at the end. Not covered: FE4-FE12, FE14-FE17 (av-feero). Not yet carded: a group card with one member beyond 100 yd and one near, to read the escort's group test (Ashenvale's quests are Horde, and trt has only one Horde character)."])


# An ambusher's attack on Feero is read as its target: `Unit::Attack` sets the target guid on every attack (`Unit.cpp:5160` at 8bb8a7b11), but sends the
# melee attack start only for a melee attack (`Unit.cpp:5189-5190`); an EventAI creature whose AttackStart is not a melee one (`CreatureEventAI.cpp:1395`,
# `m_bMeleeAttack` false) sends none: the scouts and Balizar sent none on both modes (w1-20261115-041326, i1-20261115-041331), the assassins, Aligar and
# Caedakar did.
ATTACK_READ = "the target guid, set on every `Unit::Attack` (`Unit.cpp:5160`); the melee attack start is sent only for a melee attack (`Unit.cpp:5189`), not by a scout or Balizar"


def card_feero():
    S = step_marks(["Accept", "Ambush1", "Ambush2", "Final", "End"])
    setup, accept = feero_setup(), feero_accept()

    # Ambush 1: point 14, four Dark Strand Assassins.
    A1 = ["Dark Strand Assassin"]
    acts = [deaths_arm(A1)] + moved_block(FEERO, 30, 60, FEERO_AT)
    acts += [follow_until(FEERO, "trtSay['1372'] ~= nil or GetTime() - trtAcc >= 95 or not trtMoved", "a1",
                          "the lead follows Feero (he runs as fast as the lead) to point 14, until 1372 is heard, at most 95 s after the accept (FALLBACK window, the run is 340 yd, about 50 s)", mx=360),
             lua("trtA1 = GetTime() return 'av a1 clock'", "the clock of the ambush: the first tick that holds 1372")]
    acts += lread("y0am", "return trtsayat('1372', trtAcc, 44, 90.5)", "FE4: 1372 in the record within acc + 45..90 s")
    acts += [follow_until(FEERO, "GetTime() - trtA1 >= 7", "a17", "the lead stands to 7 s after the ambush, the window of the assassins' first attacks", mx=40)]
    acts += fight_acts("k1", A1, 4, 25, "the lead selects an assassin and swings, until all four are dead (the fourth death's event, else 4 empty ticks)")
    acts += [hold_until("trtK1", 4, mk="k14")]
    acts += sayread("y1am", "trtK1", [("1294", 0, 3)], None, "FE5: 1294 in the record within k1..k1+3")
    acts += lread("ns1", "return trtnosay('1294', trtK1)", "FE5 forbid: 1294 was not heard before the last assassin died")
    chk = [moved_premise(FEERO), E("move %d " % FEERO_E, "wire", after="acc+1", within=5, mn=1, premise=True, quote="Feero moved after the accept (FE3); otherwise the step cannot be judged"),
           sayE("y0am", "1372", "FE4: at point 14 Feero says 1372 (`av:625-631`; benilla's text unverified): the record holds it 45..90 s after the accept (FALLBACK window); D1 (R1)"),
           E("seen 3879 ", "wire", after=S["Ambush1"], before="a1+3", mn=4, per_unit=True,
             quote="FE4: four Dark Strand Assassins 3879 appear 30 yd off (`av:674-680`): four wire `seen 3879 ` from the step's start to 3 s after 1372; D1"),
           E("target 3879 -> %d" % FEERO_E, "wire", after=S["Ambush1"], before="a1+6", mn=4, per_caster=True,
             quote="FE4: and each attacks Feero (`av:754` at 8bb8a7b11, `AttackStart(m_creature)` in his `JustSummoned`; rows 3310016, target the summoner): four wire "
                   "`target 3879 -> 4484`, one per assassin (the line's first guid; " + ATTACK_READ + "); D1"),
           esc_alive(S["Ambush1"], FEERO, "ns1e"),
           sayE("y1am", "1294", "FE5: when the four are dead Feero says 1294 (`av:682-692`): the record holds it in k1..k1+3; D1"),
           nosayE("ns1", "1294", "FE5: and 1294 was not said before the last assassin died (the Lua record's lower bound; no chat line is needed)")]
    s_a1 = Step("Ambush1", "At point 14 Feero says 1372 and four Dark Strand Assassins attack him: One kills them, Feero says 1294 (FE4, FE5)", acts, chk, timeout=300)

    # Ambush 2: point 20, three Forsaken Scouts.
    A2 = ["Forsaken Scout"]
    acts = esc_read("eo2", FEERO) + [deaths_arm(A2),
            follow_until(FEERO, "trtSay['1373'] ~= nil or GetTime() - trtK1 >= 76 or not trtMoved", "a2",
                         "the lead follows Feero to point 20, until 1373 is heard, at most 76 s after the assassins' last death (FALLBACK window)", mx=300),
            lua("trtA2 = GetTime() return 'av a2 clock'", "the clock of the second ambush")]
    # The delete comes at once, before any follow or fight tick: the three scouts' first swings sum to about 165 (rows) or 250 (C++) on Feero within 2 s
    # of the summon, past the guard's 160, and the guard's blow on its next tick killed all three before a later delete (w1-20261115-041326, i1-20261115-041331).
    acts += [lua("TargetByName('Forsaken Scout', true) return 'pre'", "FE16: a Forsaken Scout by name (a frame late)"), w(0.5), mark("u2"),
             lua("if UnitName('target') == 'Forsaken Scout' and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then SendChatMessage('.npc delete', 'SAY') "
                 "return 'av del=sent' end return 'av del=none'",
                 "FALLBACK, FE16: the scout leaves alive by `.npc delete`, the stand-in for its 20 s out-of-combat despawn (the same `UnSummon`), at once after 1373"), w(2), mark("u2e"),
             clear_target(), w(0.5)]
    # The stand's follow ticks run the guard again about 3 s after the summon (the two scouts left hit Feero for about 170 a volley on C++); the 1373 read after it.
    acts += [follow_until(FEERO, "GetTime() - trtA2 >= 4", "a24", "the lead stands to 4 s after the ambush, the window of the scouts' appearance and the second one's line", mx=30)]
    acts += lread("y0a2", "return trtsayat('1373', trtK1, 19, 75.5)", "FE6: 1373 in the record within k1 + 20..75 s")
    acts += sayread("y1a2", "trtA2", [("1309", 0, 3)], [("1309", "Forsaken Scout")], "FE6: 1309 in the record within a2..a2+3, and its speaker")
    # FE16: a summon gone alive counts down as a death does (`av:733-738` at 8bb8a7b11, `SummonedCreatureDespawn` -> `CountOff`; rows 3310101-3310105
    # under 3310100). The summons fight Feero, so their own 20 s out-of-combat despawn never comes in a played fight: `.npc delete` on a selected
    # scout takes the same way out (`TemporarySummon::UnSummon`, then the summoner's `SummonedCreatureDespawn` / `SUMMONED_JUST_DESPAWN`). The Lua sends it
    # only for a selected, living, hostile Forsaken Scout (no static 3893 stands by the path, STATICS), never for Feero (a database spawn).
    acts += fight_acts("k2", A2, 2, 25, "the lead selects a scout and swings, until the two left are dead")
    acts += [hold_until("trtK2", 4, mk="k24")]
    acts += sayread("y2a2", "trtK2", [("1310", 0, 3)], None, "FE7, FE16: 1310 in the record within k2..k2+3")
    acts += lread("ns2", "return trtnosay('1310', trtK2)", "FE16 forbid: 1310 was not heard before the last of the two deaths")
    chk = [moved_premise(FEERO), esc_premise("eo2", FEERO), esc_alive(S["Ambush2"], FEERO, "y2a2e"),
           sayE("y0a2", "1373", "FE6: at point 20 Feero says 1373 (`av:633-639`): the record holds it k1 + 20..75 s; D1"),
           E("seen 3893 ", "wire", after=S["Ambush2"], before="a2+3", mn=3, per_unit=True,
             quote="FE6: three Forsaken Scouts 3893 appear 15 yd off (`av:704-712`): three wire `seen 3893 ` from the step's start to 3 s after 1373; D1"),
           sayE("y1a2", "1309", "FE6: the second scout summoned says 1309, \"A paladin ...\" (`av:704-712`; the count is 1 at its `JustSummoned`, so it holds only if 1294 came, item 3): "
                              "the record holds it in a2..a2+3; D1"),
           spkE("y1a2", "1309", "FE6: and its speaker is a Forsaken Scout (benilla, unverified)"),
           E("target 3893 -> %d" % FEERO_E, "wire", after=S["Ambush2"], before="a2+4", mn=3, per_caster=True,
             quote="FE6: and each attacks Feero (`av:754` at 8bb8a7b11; rows 3310017, target the summoner): three wire `target 3893 -> 4484`, one per scout (" + ATTACK_READ + "); D1"),
           E("av del=sent", "lua", after="u2", before="u2e", mn=1, premise=True,
             quote="for FE16: a living Forsaken Scout was selected and `.npc delete` sent on it; otherwise no summon left alive and FE16 cannot be judged"),
           E("gone 3893 ", "wire", after="u2", within=3, mn=1, premise=True,
             quote="for FE16: the scout is gone within 3 s of the delete (a wire `gone 3893 `)"),
           sayE("y2a2", "1310", "FE7, FE16: when the two left are dead Feero says 1310 (`av:693-695`): the scout gone alive was counted off (`av:733-738` at 8bb8a7b11, "
                                "`SummonedCreatureDespawn`; rows 3310102 under 3310100), so the count is 0 at the second death; the record holds it in k2..k2+3; D1"),
           nosayE("ns2", "1310", "FE16: and 1310 was not said before the second death: the despawn counted once and a death after it once (rows: 3310100's alive test; "
                                 "the record's lower bound)")]
    s_a2 = Step("Ambush2", "At point 20 Feero says 1373 and three Forsaken Scouts attack him: the second says 1309, one leaves alive, One kills the two left, "
                           "Feero says 1310 (FE6, FE7, FE16)", acts, chk, timeout=300)

    # Final: point 29, Balizar, Aligar and Caedakar.
    # Balizar last: the lead's swings on him first could turn him onto the lead before his first blow on Feero, which says 1499 (FE9).
    A3 = ["Aligar the Tormentor", "Caedakar the Vicious", "Balizar the Umbrage"]
    acts = esc_read("eo3", FEERO) + [deaths_arm(A3),
            follow_until(FEERO, "trtSay['1374'] ~= nil or GetTime() - trtK2 >= 161 or not trtMoved", "a3",
                         "the lead follows Feero to point 29, until 1374 is heard, at most 161 s after the scouts' last death (FALLBACK window: the run from point 21 is 551 yd, about 80 s, and the waits at points 20 and 21 may pass during the scouts' fight)", mx=500),
            lua("trtA3 = GetTime() return 'av a3 clock'", "the clock of the final ambush")]
    acts += lread("y0fi", "return trtsayat('1374', trtK2, 44, 160.5)", "FE8: 1374 in the record within k2 + 45..160 s")
    acts += [follow_until(FEERO, "GetTime() - trtA3 >= 4", "a34", "the lead stands to 4 s after the ambush, the window of the three's appearance and Balizar's line", mx=30)]
    acts += sayread("y1fi", "trtA3", [("1313", 0, 3)], [("1313", "Balizar")], "FE8: 1313 in the record within a3..a3+3, and its speaker")
    acts += fight_acts("k3", A3, 3, 30, "the lead selects Aligar, Caedakar and Balizar in that order and swings, until all three are dead")
    acts += [hold_until("trtK3", 4, mk="k34")]
    acts += lread("y9fi", "return trtsayat('1499', trtA3, -2, trtK3 - trtA3 + 3)", "FE9: 1499 in the record within a3 - 2 s..k3 + 3")
    acts += lread("n99", "return trtn('1499')", "FE9: the count of 1499 in the record (once per escort)")
    acts += sayread("y2fi", "trtK3", [("1315", 0, 3)], None, "FE11: 1315 in the record within k3..k3+3")
    acts += [until("return trtq('%s') == 'av q=complete'" % esc(QT_FE), every=1, mx=15, mk="c", c="FE10: until the quest log reads 976 complete, at most 15 s after the last death"),
             lua("trtC = GetTime() return 'av c clock'", "the clock of the completion")]
    acts += lread("qc", "return trtq('%s')" % esc(QT_FE), "FE10: the quest log's 976 after the last death")
    acts += status_read("cs", Q_FE, "FE10: the quest as the server holds it (COMPLETE, not rewarded)")
    chk = [moved_premise(FEERO), esc_premise("eo3", FEERO), esc_alive(S["Final"], FEERO, "cse"),
           sayE("y0fi", "1374", "FE8: at point 29 Feero says 1374 (`av:641-649`): the record holds it k2 + 45..160 s (the run from point 21 is about 80 s; the waits at points 20 and 21 may pass during the scouts' fight); D1"),
           E("seen 3899 ", "wire", after=S["Final"], before="a3+3", mn=1, quote="FE8: Balizar the Umbrage 3899 appears at a fixed spot (`av:641-649`): wire `seen 3899 ` from the step's start to 3 s after 1374; D1"),
           E("seen 3898 ", "wire", after=S["Final"], before="a3+3", mn=1, quote="FE8: Aligar the Tormentor 3898 appears with him: wire `seen 3898 ` in the same window; D1"),
           E("seen 3900 ", "wire", after=S["Final"], before="a3+3", mn=1, quote="FE8: and Caedakar the Vicious 3900: wire `seen 3900 ` in the same window; D1"),
           E("target 3899 -> %d" % FEERO_E, "wire", after=S["Final"], before="a3+4", mn=1,
             quote="FE8: Balizar attacks Feero (`av:754` at 8bb8a7b11; rows 3310018, target the summoner): wire `target 3899 -> 4484` to a3 + 4 (" + ATTACK_READ + "); D1"),
           E("target 3898 -> %d" % FEERO_E, "wire", after=S["Final"], before="a3+4", mn=1, quote="FE8: so does Aligar: wire `target 3898 -> 4484`; D1"),
           E("target 3900 -> %d" % FEERO_E, "wire", after=S["Final"], before="a3+4", mn=1, quote="FE8: and Caedakar: wire `target 3900 -> 4484`; D1"),
           sayE("y1fi", "1313", "FE8: Balizar says 1313 at his summon (`av:660-671`; benilla's text unverified): the record holds it in a3..a3+3; D1"),
           spkE("y1fi", "1313", "FE8: and its speaker is Balizar (benilla, unverified)"),
           sayE("y9fi", "1499", "FE9: at Balizar's first attack on him Feero says 1499 (`av:679-690` at 8bb8a7b11, `AttackedBy`; rows: 3310018 step 2 says it at Balizar's "
                                "summon, a few seconds earlier, the rows' open item 1): the record holds it from a3 - 2 s to k3 + 3; D1"),
           E("av n1499=1", "lua", after="n99", before="n99e", mn=1, quote="FE9: and once per escort (`m_bIsAttacked`): the record counts one 1499"),
           sayE("y2fi", "1315", "FE11: when the three are dead Feero says 1315 (`av:696-700`): the record holds it in k3..k3+3; D1"),
           E("av q=complete", "lua", after="qc", before="qce", mn=1,
             quote="FE10: at point 30 the escort's player has 976 complete (`av:650-655`): the quest log reads it complete by k3 + 15 s; D1: nothing on rows completes the event quest (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_FE, "chat", after="cs", before="cse", mn=1,
             quote="FE10: and the server holds 976 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D1")]
    s_fin = Step("Final", "At point 29 Feero says 1374 and Balizar, Aligar and Caedakar attack him: Balizar says 1313, Feero says 1499, One kills them, Feero says 1315, "
                         "976 completes (FE8-FE11)", acts, chk, timeout=420)

    # End: the path's end.
    acts = esc_read("eo4", FEERO) + [lua("CameraZoomOut(10) return 'zoom'", "out again right before the shot"), w(0.5), mark("es"), A({"shot": "es"}, "FE12: Feero at point 30, by eyes, at c + 1"),
            until("return GetTime() - trtC >= 61", every=0.5, mx=180, mk="c61", c="the lead stands to 61 s after the completion, the window of Feero's last 52 yd and the 10 s wait")]
    chk = [moved_premise(FEERO), esc_premise("eo4", FEERO),
           E("gone %d " % FEERO_E, "wire", after=S["End"], before="c61", mn=1,
             quote="FE12: at the path's end (point 32) his quest giver flag is back and he is gone (`esc:252-283`, `swp`): a wire `gone %d ` from the step's start (about c+3) to c+61; D1 (R1)" % FEERO_E),
           EYES("es", "FE12: Feero stands at point 30 after the completion (a shot; not read as a check)")]
    s_end = Step("End", "The lead stands: Feero finishes the path and is gone (FE12)", acts, chk, timeout=180)

    steps = finish(setup, [accept, s_a1, s_a2, s_fin, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-feero", "Supplies-to-Auberdine",
        "Ashenvale: One escorts Feero Ironhand: three ambushes on Feero, 976 completes at point 30 and Feero is gone at the path's end (W2, FE1-FE12, FE16)",
        steps, 300, SETUP_WHY, "none", "no hostile stands by Feero's path: the only spawns within 20 yd of it are friendly or a GM-only trigger NPC",
        {}, {"quests_rewarded": [973], "quests_absent": [Q_FE]}, "One", H_ONE, [
            "Measures W2, FE1-FE12, FE16 (SHEET 5: Setup, Accept, Ambush1, Ambush2, Final, End; Feero 4484, the quest 976). Since the module fixes (8bb8a7b11; rows 20261117030000) the "
            "ambushers attack Feero, not the lead: FE4, FE6 and FE8 read the ambusher's target `target <entry> -> 4484` (a scout or Balizar sends no melee attack start); FE9 (1499 at Balizar's first attack) is judged and the lead fights "
            "Balizar last; FE16 is judged in Ambush2: one scout leaves alive right after 1373, before the guard's blow can end the wave, and the two deaths after it end the wave with 1310. FE14 (an assist of Feero) is recorded in the wire log: any "
            "`attack start by 4484 on ` in the ambush windows. FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), "
            "the clock windows of the ambush texts, a named `.aoedamage` after 25-30 s of a fight (the lab character's damage), one `.npc delete` on a selected living Forsaken Scout "
            "(FE16: the stand-in for a summon's 20 s out-of-combat despawn, which a fought summon never reaches; the same `UnSummon` and the same count-off), and the escort's guard "
            "(a FALLBACK `.aoedamage 20000 40` once his hits taken reach 30 % of his health, at most once in 5 s; the ambushers now hit him, so it may fire). The accept, the follow and the fights are a player's. "
            "Deviations from the SHEET text: a window that opens before its mark (a1-1, a2-1, a3-1) opens at the step's start; a forbid on a monster text is the record's lower bound "
            "(`trtnosay`), not a chat forbid; the death count is by names and reads the combat log's \"dies\" line only (a kill of the lead's also prints \"You have slain\"), so a summon that is not in the names does not end a fight; a step after a fight takes the escort's quest not failed as its premise and forbids his death. KNOWN FAILS: " + ROWS_FAIL + " "
            "C++ worlds: every judged step is expected green. About 5 min. RERUN: Feero is back 10 s after the end; run av-feero-lost first on one world. Not covered: FE15, FE17."])


# ---------------------------------------------------------------------------------------------------------------------------------------- Muglash
MUG_CLEARS = [(3435.0, 1025.0, 2.5, 25, "the path's point 5 area: a Sea Witch, two crawlers"), (3475.0, 1045.0, -0.1, 25, "point 7: a Myrmidon and a crawler"),
              (3500.0, 1075.0, 3.9, 25, "a crawler by the leg to point 14"), (3540.0, 1075.0, 0.9, 36, "points 14-15: two Razortails and a Sea Witch (wander 12) 34 yd off below the bank"),
              (3540.0, 1115.0, -0.25, 25, "the last leg: a crawler and a Razortail")]
BRAZ_AT = (3611.72, 1144.30)
BRAZ_NEAR = (3608.6, 1144.2)  # 3.1 yd from the brazier, 6 yd from Muglash's standing place by point 24
W1 = ["Wrathtail Wave Rider", "Wrathtail Sorceress", "Wrathtail Razortail"]
W2 = ["Wrathtail Priestess", "Wrathtail Myrmidon", "Wrathtail Sea Witch"]
VORSHA = ["Vorsha the Lasher"]
H_MUG = H_ORKO % ("6641", "Zoram'gar")


def mug_setup():
    gi = ([mark("gi"), say(".gobject info %d" % BRAZ_G, "FALLBACK, a GM read: the brazier's state before the accept"), wait_for("chat", "GO State:", 20, after="gi"), w(0.5), mark("gie")],
          [E("GO State: 1", "chat", after="gi", before="gie", mn=1, premise=True,
             quote="MU1: the brazier is lit (GO State 1, ready); otherwise an earlier run's brazier is not reset and the card cannot be judged")])
    return setup_esc("Orko", MUG, MUG_G, MUG_AT, MUG_CLEARS, CLS["mug"], ("29", "2"),
                     "Setup: god mode, the clears by Muglash's path, one hop to Muglash, his flags and faction before the accept, his AI class read (W2) and the brazier's state", "Muglash in Zoram'gar", extra=gi)


def mug_accept():
    return accept_esc("Orko", MUG, MUG_G, Q_MU, QT_MU, "MU1, MU2", "33", (MUG_E, "acc+1", 5), 9,
                      says=[("8566", 0, 3, "MU1: at the accept he says 8566 (`av:284-306`; benilla's text unverified): the record holds it in acc..acc+3; D2: rows have no accept hook (R1)"),
                            ("8555", 1, 8, "MU2: at point 0 he says 8555 (`av:139-142`): the record holds it in acc+1..acc+8; D2")])


def mug_brazier_acts():
    """The follow to point 24, the 8556 line (mark b) and the brazier's flags at b+1..b+3 (MU3)."""
    acts = moved_block(MUG, 35, 30, MUG_AT)
    acts += [follow_until(MUG, "trtSay['8556'] ~= nil or GetTime() - trtAcc >= 175 or not trtMoved", "b",
                          "the lead follows Muglash (2.5 yd/s) to point 24, until 8556 is heard, at most 175 s after the accept (FALLBACK window, point 24 is at about acc + 134 s)", mx=500),
             lua("trtB = GetTime() return 'av b clock'", "the clock of the pause at the brazier")]
    acts += sayread("y0", "trtAcc", [("8556", 110, 170)], None, "MU3: 8556 in the record within acc + 110..170 s")
    acts += [hold_until("trtB", 1.2), mark("bi"), say(".gobject info %d" % BRAZ_G, "FALLBACK, a GM read: the brazier's flags at b + 1 (GM mode stays off: the command asks the account's level)"),
             wait_for("chat", "GO State:", 20, after="bi"), w(0.5), mark("bie")]
    acts += lread("qf0", "return 'av qfail=' .. (trtQF and 'yes' or 'no')", "forbid: the quest log has not read 6641 as failed on the way")
    return acts


def mug_brazier_checks(S):
    return [moved_premise(MUG), E("move %d " % MUG_E, "wire", after="acc+1", within=5, mn=1, premise=True, quote="Muglash moved after the accept (MU1); otherwise the step cannot be judged"),
            sayE("y0", "8556", "MU3: at point 24 Muglash says 8556 (`av:143-154`; benilla's text unverified): the record holds it acc + 110..170 s (FALLBACK window); D2 (R1)"),
            E("GO State:", "chat", after="bi", before="bie", mn=1, premise=True, quote="MU3: the `.gobject info` reply is in the chat log (the brazier's state and flags)"),
            F("No Interact", "chat", after="bi", before="bie",
              quote="MU3: at point 24 the brazier within 10 yd loses NO_INTERACT (`av:143-154`, `got` flags 16): the `.gobject info` reply at b + 1 lists no \"No Interact\" flag "
                    "(the reply's form is a lab point); D2: rows leave the flag on for ever (R1)"),
            E("av qfail=no", "lua", after="qf0", before="qf0e", mn=1,
              quote="MU3: 6641 has not failed on the way (the quest log's event; the lead follows within the lost check's 100 yd)")]


def card_vorsha():
    S = step_marks(["Accept", "Brazier", "Waves", "End"])
    setup, accept = mug_setup(), mug_accept()

    acts = mug_brazier_acts()
    acts += [walk(BRAZ_NEAR[0], BRAZ_NEAR[1], "the player steps to the brazier, 3 yd from it and within 10 yd of Muglash"), w(0.5), mark("u"),
             click({"object_entry": BRAZ_E}, "MU4: the player clicks the Naga Brazier (the default use goes on: the brazier is put out)"),
             wait_for("wire", "spell 6477 by player hit on %d" % BRAZ_E, 12, after="u",
                      c="the use is a cast of 6477 (about 4.6 s in r1 i1-20261114-182612 and i3-20261114-182451): until the wire's hit on the brazier, at most 12 s"),
             lua("trtU = GetTime() return 'av u clock'", "the clock of the use: the cast's hit, when the module's use hook runs"), mark("uh"), hold_until("trtU", 1.2), mark("ug"),
             say(".gobject info %d" % BRAZ_G, "FALLBACK, a GM read: the brazier's state at u + 1.2"), wait_for("chat", "GO State:", 20, after="ug"), w(0.5), mark("uge"),
             hold_until("trtU", 3.5, mk="u35")]
    acts += sayread("y1br", "trtU", [("8410", 0, 3)], None, "MU4: 8410 in the record within u..u+3 (u the cast's hit)")
    chk = mug_brazier_checks(S) + [
        E("spell 6477 by player hit on %d" % BRAZ_E, "wire", after="u", before="uh", mn=1, premise=True,
          quote="the player's use of the brazier landed: the cast's hit on 178247 in the wire after the click; otherwise the use was not played and the step cannot be judged"),
        E("GO State: 0", "chat", after="ug", before="uge", mn=1,
          quote="MU4: the brazier used with Muglash within 10 yd is put out (GO State 0, active; the expected state is set by a lab point; `av:313-327`); D2"),
        sayE("y1br", "8410", "MU4: Muglash says 8410 at the use (`av:313-327`): the record holds it in u..u+3; D2")]
    s_braz = Step("Brazier", "Muglash pauses at the brazier and says 8556, the brazier takes no NO_INTERACT; the lead puts it out and Muglash says 8410 (MU3, MU4)", acts, chk, timeout=330)

    acts = [deaths_arm(W1 + W2 + VORSHA), hold_until("trtU", 5, mk="ub"), lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean"),
            follow_until(MUG, "(trtDN or 0) >= 1 or GetTime() - trtU >= 17 or not trtMoved", "w1",
                         "the lead stays by Muglash and takes the first wave rider that attacks him, at most 17 s after the use", df=True, mx=100),
            lua("trtW1 = GetTime() return 'av w1 clock'", "the clock of the first wave"),
            follow_until(MUG, "GetTime() - trtW1 >= 5", "w15", "the lead defends Muglash to 5 s after the wave, the window of the first attacks", df=True, mx=60)]
    acts += fight_acts("k1", W1, 3, 20, "the lead selects a wave 1 unit and swings, until the three are dead")
    acts += [follow_until(MUG, "GetTime() - trtU >= 17.5", "u17", "the lead defends Muglash to 17.5 s after the use, the end of wave 1's window", df=True, mx=60),
             follow_until(MUG, "GetTime() - trtK1 >= 14.5", "k114", "the lead defends Muglash to 14.5 s after wave 1's last death: wave 2 comes at k1 + 9", df=True, mx=100)]
    acts += fight_acts("k2", W2, 6, 20, "the lead selects a wave 2 unit and swings, until the six wave deaths are counted (or none is left)")
    # r2 (i1-20261114-220806, i3-20261114-220706): Vorsha does not come at once. The end of each fight is the escort's evade, which calls Reset at once
    # (`esc:197-211`), and Reset sets the wave timer to 10 s (`av:107`) over the 9 s / 0 s / 2 s that UpdateEscortAI set; the timer runs only while he has
    # no victim. So wave 2, Vorsha and 8569 each come 10 s after the fight before them: i1 `seen 12940` 22:14:34.710, 10.0 s after wave 2's last
    # `hp- 3944 0/563` (22:14:24.717); 8569 22:14:55.268, 10.0 s after `hp- 12940 0/1338` (22:14:45.297). The old Vorsha fight started at k2, found no
    # target for 4 ticks and ended 1.5 s later. Now the lead defends Muglash until Vorsha attacks him (at most k2 + 18), then fights.
    acts += [lua("trtDf = nil trtDN = 0 return 'av dn'", "the defence count starts clean: Vorsha's attack on Muglash is the next"),
             follow_until(MUG, "(trtDN or 0) >= 1 or GetTime() - trtK2 >= 18 or not trtMoved", "vs",
                          "the lead stays by Muglash until Vorsha attacks him (10 s after wave 2's end), at most 18 s after wave 2's last death", df=True, mx=60)]
    acts += fight_acts("kv", VORSHA, 7, 30, "the lead selects Vorsha and swings until he is dead")
    acts += [follow_until(MUG, "trtSay['8569'] ~= nil or GetTime() - trtKV >= 16", "y8",
                          "the lead follows Muglash until 8569 is heard (10 s after Vorsha's death), at most 16 s after it", mx=60)]
    acts += sayread("y2wa", "trtKV", [("8569", 8, 15)], None, "MU9: 8569 in the record within kv + 8..15")
    acts += lread("ns", "return trtnosay('8569', trtKV)", "MU9 forbid: 8569 was not heard before Vorsha died")
    acts += lread("n12", "return trtn('8412')", "MU15, a record, not judged: the count of 8412 (a random half of the fights while paused)")
    chk = [moved_premise(MUG), esc_alive(S["Waves"], MUG, "n12e"),
           E("seen 3713 ", "wire", after="ub", within=11, mn=1, without=nostatic(3713), quote="MU6: wave 1, a Wrathtail Wave Rider 3713, appears about 10 s after the use (`av:175-181`, `av:210-213`): wire `seen 3713 ` of no static spawn (STATICS) in u+5..u+16; D2 (R1)"),
           E("seen 3717 ", "wire", after="ub", within=11, mn=1, without=nostatic(3717), quote="MU6: a Wrathtail Sorceress 3717 with it: wire `seen 3717 ` in the same window; D2"),
           E("seen 3712 ", "wire", after="ub", within=11, mn=1, without=nostatic(3712), quote="MU6: and a Wrathtail Razortail 3712: wire `seen 3712 ` of no static spawn in the same window; D2"),
           E("attack start by 3713 on 12717", "wire", after=S["Waves"], before="w1+4", mn=1, without=nostatic(3713), quote="MU6: each attacks Muglash (`av:212`, `AttackStart(m_creature)`, `av:221-238`): wire `attack start by 3713 on 12717`; D2"),
           E("attack start by 3717 on 12717", "wire", after=S["Waves"], before="w1+4", mn=1, without=nostatic(3717), quote="MU6: it attacks Muglash (`av:212`, `AttackStart(m_creature)`, `av:221-238`): wire `attack start by 3717 on 12717`; D2"),
           E("attack start by 3712 on 12717", "wire", after=S["Waves"], before="w1+4", mn=1, without=nostatic(3712), quote="MU6: it attacks Muglash (`av:212`, `AttackStart(m_creature)`, `av:221-238`): wire `attack start by 3712 on 12717`; D2"),
           E("seen 3944 ", "wire", after="k1+7", within=7, mn=1, without=nostatic(3944), quote="MU7: wave 2, 10 s after wave 1's fight ends (the evade's Reset sets the wave timer to 10 s, `av:107`, `esc:197-211`; `av:182-188`): a Wrathtail Priestess 3944: wire `seen 3944 ` in k1+7..k1+14; D2"),
           E("seen 3711 ", "wire", after="k1+7", within=7, mn=1, without=nostatic(3711), quote="MU7: a Wrathtail Myrmidon 3711 with it: wire `seen 3711 ` of no static spawn in the same window; D2"),
           E("seen 3715 ", "wire", after="k1+7", within=7, mn=1, without=nostatic(3715), quote="MU7: and a Wrathtail Sea Witch 3715: wire `seen 3715 ` of no static spawn in the same window; D2"),
           E("seen 12940 ", "wire", after="k2+6", within=8, mn=1,
             quote="MU8: Vorsha the Lasher 12940 appears 10 s after wave 2's fight ends (the evade's Reset, `av:107`; `av:189-193`): wire `seen 12940 ` in k2+6..k2+14 (nothing else of that entry stands); D2"),
           E("attack start by 12940 on 12717", "wire", after="k2+6", within=10, mn=1, quote="MU8: and attacks Muglash (`av:212`, `av:230-232`): wire `attack start by 12940 on 12717` in k2+6..k2+16; D2"),
           sayE("y2wa", "8569", "MU9: 10 s after Vorsha's fight ends (the evade's Reset again), Muglash says 8569 (`av:194-207`): the record holds it in kv+8..kv+15; D2"),
           nosayE("ns", "8569", "MU9: and 8569 was not said before Vorsha died (the record's lower bound; no chat forbid)"),
           E("move %d " % MUG_E, "wire", after="y8+1", within=5, mn=1, quote="MU9: 2 s after the cheer the walk goes on (`av:233-235`): his wire move again in y8+1..y8+6 (y8: 8569 heard; his evade's walk back is before it); D2")]
    s_waves = Step("Waves", "Two naga waves and Vorsha attack Muglash: the lead kills them, Muglash says 8569 and walks on (MU6-MU9)", acts, chk, timeout=420)

    acts = esc_read("eo3", MUG) + [follow_until(MUG, "trtSay['8558'] ~= nil or GetTime() - (trtSay['8569'] or trtKV + 10) >= 12 or not trtMoved", "h",
                         "the lead follows Muglash to point 25 (2 s after 8569, then 8 yd at a walk), until 8558 is heard, at most 12 s after 8569", mx=60),
            lua("trtH = GetTime() return 'av h clock'", "the clock of the completion")]
    acts += sayread("y0en", "trtSay['8569']", [("8558", 3, 9)], None, "MU10: 8558 in the record within 3..9 s after 8569")
    acts += [follow_until(MUG, "GetTime() - trtH >= 3.5", "h35", "the lead follows Muglash to 3.5 s after the line", mx=30)]
    acts += lread("qc", "return trtq('%s')" % esc(QT_MU), "MU10: the quest log's 6641 at h + 3")
    acts += status_read("cs", Q_MU, "MU10: the quest as the server holds it (COMPLETE, not rewarded)")
    acts += [follow_until(MUG, "GetTime() - trtH >= 6.5", "h65", "the lead follows Muglash to 6.5 s after the line", mx=30)]
    acts += sayread("y1en", "trtSay['8558']", [("8564", 0, 4)], None, "MU11: 8564 in the record within 0..4 s after 8558")
    acts += [follow_until(MUG, "GetTime() - trtH >= 12.5", "h125", "the lead follows Muglash to 12.5 s after the line", mx=40)]
    acts += sayread("y2en", "trtH", [("8565", 4, 12)], None, "MU11: 8565 in the record within h+4..h+12")
    acts += [follow_until(MUG, "GetTime() - trtH >= 21", "h21", "the lead follows Muglash to 21 s after the line, the end of the gone window", mx=60)]
    chk = [moved_premise(MUG), esc_premise("eo3", MUG),
           sayE("y0en", "8558", "MU10: at point 25 Muglash says 8558 (`av:155-160`; 2 s after 8569 he walks the 8 yd from point 24): the record holds it 3..9 s after 8569; D2 (R1)"),
           E("av q=complete", "lua", after="qc", before="qce", mn=1, quote="MU10: the escort's player has 6641 complete at point 25 (`av:155-160`): the quest log reads it complete by h + 3; D2: nothing on rows completes it (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_MU, "chat", after="cs", before="cse", mn=1, quote="MU10: and the server holds 6641 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D2"),
           sayE("y1en", "8564", "MU11: at point 26 Muglash says 8564 (`av:162-163`; point 26 is under a second's walk past point 25): the record holds it 0..4 s after 8558; D2"),
           sayE("y2en", "8565", "MU11: at point 27 he says 8565: the record holds it in h+4..h+12; D2"),
           E("gone %d " % MUG_E, "wire", after="h+6", within=14, mn=1, quote="MU11: the path's end (point 29): he is gone (`esc:252-283`): wire `gone %d ` in h+6..h+20; D2" % MUG_E)]
    s_end = Step("End", "Muglash says 8558, 6641 completes, he says 8564 and 8565 and is gone at the path's end (MU10, MU11)", acts, chk, timeout=150)

    steps = finish(setup, [accept, s_braz, s_waves, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-vorsha", "Vorsha-the-Lasher",
        "Ashenvale: Orko escorts Muglash: the brazier, two naga waves and Vorsha the Lasher, 6641 completes at point 25 (W2, MU1-MU4, MU6-MU11)",
        steps, 240, SETUP_WHY, "cleared in Setup",
        "the hostiles by Muglash's path (a Sea Witch, a Myrmidon, two Razortails and two crawlers within 20 yd of it, a wandering Sea Witch 34 yd off) pull him into a fight and stall the escort, so five `.aoedamage 5000` (radius 25, 36 at (3540, 1075) for a Sea Witch 34 yd off) from the path's "
        "spots clear them in Setup (spots: (3435, 1025), (3475, 1045), (3500, 1075), (3540, 1075), (3540, 1115)); the waves and Vorsha are the content",
        {}, {"quests_rewarded": [], "quests_absent": [Q_MU]}, "Orko", H_MUG, [
            "Measures W2, MU1-MU4, MU6-MU11 (SHEET 5: Setup, Accept, Brazier, Waves, End; Muglash 12717, the brazier 47873, the quest 6641). MU15 (8412, random) is a count in the record. MU16 (each fight's end is an evade whose Reset sets the wave timer to 10 s) is read through the 10 s gaps of MU7-MU9. "
            "FALLBACKs: god mode, the clears, the hop, the reads (`.npc info`, `.npc aiinfo`, `.gobject info`, `.gps`, `.quest status`), the clock windows of the texts, and a named `.aoedamage` "
            "after 20-30 s of a fight (the lab character's damage), and the escort's guard (a FALLBACK `.aoedamage 20000 40` once his hits taken reach 30 % of his health, at most once in 5 s). The accept, the follow, the click on the brazier and the fights are a player's. The brazier's use is a 6477 cast: its clock is the wire's hit on the brazier. Deviations from the SHEET text: a window "
            "that opens before its mark (u+5 is not before u) is read from a mark of an earlier step only for a premise; the attack-start and seen windows that open at a mark taken after the "
            "event open at the step's start; 8569 is forbidden by the record's lower bound, not a chat forbid. KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is expected green. "
            "About 6 min. RERUN: Muglash is back 300 s after the end; run av-vorsha-lost first on one world, and not while a Karang accept (av-foulweald) runs. Not covered: MU5, MU17-MU20."])


def card_vorsha_lost():
    S = step_marks(["Accept", "Brazier", "Wait", "Fail", "Back"])
    setup, accept = mug_setup(), mug_accept()

    acts = mug_brazier_acts()
    chk = mug_brazier_checks(S)
    s_braz = Step("Brazier", "Muglash pauses at the brazier and says 8556, the brazier takes no NO_INTERACT; the lead does not touch it (MU3)", acts, chk, timeout=330)

    acts = [hold_until("trtB", 37, mk="w37")]
    acts += sayread("y0wa", "trtB", [("-1780221", 27, 36)], None, "MU12: -1780221 in the record within b + 27..36 s")
    chk = [moved_premise(MUG),
           sayE("y0wa", "-1780221", "MU12: paused at the brazier and not used, Muglash says -1780221 after 30 s (`av:244-253`; benilla's text unverified): the record holds it b + 27..36 s; D2 (R1)"),
           F("seen 3713 ", "wire", after=S["Wait"], before="w37", without=nostatic(3713), quote="no wave without the brazier: no wire `seen 3713 ` of a non-static Wave Rider from the step's start to b + 37 s (the lead does nothing); D2")]
    s_wait = Step("Wait", "The lead stands by the brazier and does nothing: Muglash says -1780221 (MU12)", acts, chk, timeout=120)

    acts = [until("trtSay['-1780222'] ~= nil or GetTime() - trtB >= 68", every=0.5, mx=100, mk="i", c="to Muglash's second line, at most 68 s after the pause (MU13: b + 57..66)"),
            lua("trtI = GetTime() return 'av i clock'", "the clock of the second line")]
    acts += sayread("y1fa", "trtB", [("-1780222", 57, 66)], None, "MU13: -1780222 in the record within b + 57..66 s")
    acts += [hold_until("trtI", 1.2), mark("ig"), say(".gobject info %d" % BRAZ_G, "FALLBACK, a GM read: the brazier's flags at i + 1"),
             wait_for("chat", "GO State:", 20, after="ig"), w(0.5), mark("ige")]
    acts += [until("return trtq('%s') == 'av q=failed'" % esc(QT_MU), every=0.5, mx=24, mk="f", c="MU14: until the quest log reads 6641 failed (JustDied, 3 s after the line), at most 12 s"),
             lua("trtF = GetTime() return 'av f clock'", "the clock of the fail")]
    acts += lread("qf", "return trtq('%s')" % esc(QT_MU), "MU14: the quest log's 6641 after the fail")
    acts += status_read("fs", Q_MU, "MU14: the quest as the server holds it (FAILED)")
    acts += [hold_until("trtI", 8.5, mk="i85")]
    chk = [moved_premise(MUG),
           sayE("y1fa", "-1780222", "MU13: 30 s later Muglash says -1780222 (`av:254-261`): the record holds it b + 57..66 s; D2"),
           E("GO State:", "chat", after="ig", before="ige", mn=1, premise=True, quote="MU13: the `.gobject info` reply is in the chat log"),
           E("No Interact", "chat", after="ig", before="ige", mn=1, quote="MU13: and the brazier has NO_INTERACT again (`av:254-261`): the reply at i + 1 lists the flag (its form is a lab point); D2"),
           E("av q=failed", "lua", after="qf", before="qfe", mn=1, quote="MU14: 3 s later 6641 fails (`JustDied`, `av:263-269`, `esc:168-178`): the quest log reads it failed by i + 8; D2 (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_MU, "chat", after="fs", before="fse", mn=1, quote="MU14: and the server holds 6641 as FAILED (`.quest status`, `Commands.cpp:4276`); D2"),
           E("gone %d " % MUG_E, "wire", after=S["Fail"], before="i85", mn=1, quote="MU14: and Muglash is put home and is gone (`ResetEscort`, `esc:332-349`): wire `gone %d ` from the step's start (about i + 1) to i + 8.5; D2" % MUG_E)]
    s_fail = Step("Fail", "Muglash says -1780222, the brazier takes NO_INTERACT again, 6641 fails and he is gone (MU13, MU14)", acts, chk, timeout=150)

    acts = [say(".gm on", "FALLBACK, the hop to Karang (10 yd from Muglash's spawn): a GM again for the hop"), w(1), say(".go creature %d" % KARANG_G, "FALLBACK: the one hop"), w(8)] + list(GM_OFF)
    acts += [hold_until("trtF", 331, mk="b331", mx_extra=60), pick(MUG, every=0.5, mx=16), w(0.5)]
    acts += npc_info("ni2", "MU14: Muglash, back at his spawn, flags and faction")
    acts += [lua("return trtabandon('%s')" % esc(QT_MU), "cleanup, not judged: the failed 6641 is abandoned"), w(2)]
    chk = [E("av q=failed", "lua", after="qf", before="qfe", mn=1, premise=True, quote="the quest failed in the step before; otherwise Muglash never left and the step cannot be judged"),
           E("seen %d " % MUG_E, "wire", after=S["Back"], before="b331", mn=1,
             quote="MU14: 300 s after the fail Muglash is back at Zoram'gar (`av:129-133`, `cre`): wire `seen %d ` from the step's start (nothing of that entry stands while he is gone) to f + 331 s; D2" % MUG_E),
           E("Faction: 29.", "chat", after="ni2", before="ni2e", mn=1, quote="MU14: back at his spawn he has faction 29 again (`av:129-133`); D2"),
           E("npcFlags: 2.", "chat", after="ni2", before="ni2e", mn=1, quote="MU14: and the quest giver flag (npc flags 2); D2")]
    s_back = Step("Back", "The lead is at Zoram'gar when Muglash comes back after 300 s with faction 29 and the quest giver flag (MU14)", acts, chk, timeout=450)

    steps = finish(setup, [accept, s_braz, s_wait, s_fail, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-vorsha-lost", "Vorsha-the-Lasher",
        "Ashenvale: Orko lets Muglash's patience run out at the brazier: 6641 fails and Muglash is back after 300 s (W2, MU1-MU3, MU12-MU14)",
        steps, 540, SETUP_WHY, "cleared in Setup",
        "the hostiles by Muglash's path (a Sea Witch, a Myrmidon, two Razortails and two crawlers within 20 yd of it, a wandering Sea Witch 34 yd off) pull him into a fight and stall the escort, so five `.aoedamage 5000` (radius 25, 36 at (3540, 1075) for a Sea Witch 34 yd off) from the path's "
        "spots clear them in Setup (spots: (3435, 1025), (3475, 1045), (3500, 1075), (3540, 1075), (3540, 1115))",
        {}, {"quests_rewarded": [], "quests_absent": [Q_MU]}, "Orko", H_MUG, [
            "Measures W2, MU1-MU3, MU12-MU14 (SHEET 5: Setup, Accept, Brazier, Wait, Fail, Back; Muglash 12717, the brazier 47873, the quest 6641). FALLBACKs: god mode, the clears, the hops, "
            "the reads (`.npc info`, `.npc aiinfo`, `.gobject info`, `.gps`, `.quest status`) and the clock windows of the texts. The accept and the follow are a player's; the lead then does "
            "nothing. Deviations from the SHEET text: the second line's mark i is taken in Fail (its windows then hang on a mark of their own step), so Wait ends at b + 37 s and the "
            "brazier's NO_INTERACT read and the fail are Fail's; the `seen 3713` forbid reads the Wait step only (a wire forbid, no `.gps` probe); the `seen 12717` window opens at Back's "
            "start (about f + 10). KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is expected green. About 9 min (5 of them Muglash's respawn). "
            "RERUN: run this card before av-vorsha on one world. Not covered: MU4-MU11 (av-vorsha)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- Ruul
# in the order of the path, the late legs last: a clear respawns 300 s after it, and Ruul reaches points 21-25 about 180-280 s after the accept
RUUL_CLEARS = [(3331.0, -673.0, 163.5, 25, "by point 2: a totemic, 28 yd from Ruul's cage"), (3370.3, -669.4, 160.75, 30, "the village's south: furbolgs by points 4-5"),
               (3395.0, -650.0, 167.5, 30, "the village's east: furbolgs by points 7-9"), (3430.0, -625.0, 169.0, 35, "the village's middle: furbolgs by points 10-12"),
               (3455.0, -592.0, 174.5, 35, "the first ambush spot: a totemic and an ursa"), (3495.0, -540.0, 186.9, 30, "the leg of points 17-19: a furbolg"),
               (3497.0, -497.0, 185.5, 30, "the second ambush spot: two furbolgs and a pathfinder"), (3450.9, -471.0, 169.0, 25, "the leg of points 21-22: a Wildthorn Stalker 4 yd off"),
               (3340.0, -449.0, 151.6, 30, "the leg of points 22-23: a Thistlefur Avenger and Dal Bloodclaw"), (3304.0, -490.0, 153.1, 35, "the leg of points 23-24: three Thistlefur Shamans"),
               (3250.0, -520.0, 150.1, 25, "the path's end: the Ashenvale Bear 3809")]
RUUL_T = ["Thistlefur Totemic", "Thistlefur Ursa", "Thistlefur Pathfinder"]


def card_ruul():
    S = step_marks(["Accept", "Ambush1", "Ambush2", "End"])
    setup = setup_esc("Orko", RUUL, RUUL_G, RUUL_AT, RUUL_CLEARS, CLS["ruul"], ("714", "2"),
                      "Setup: god mode, the clears through the village by Ruul's path, one hop to Ruul, his flags and faction before the accept and his AI class read (W2)", "Ruul in his cage")
    extra = [mark("cg"), say(".gobject info %d" % CAGE_G, "FALLBACK, a GM read (RU2, recorded): the cage's state at acc + 1"), w(2), mark("cge"),
             lua("CameraZoomOut(10) return 'zoom'", "out again right before the shot"), w(0.5), mark("cs"), A({"shot": "cs"}, "RU2: the cage, by eyes, at about acc + 4")]
    accept = accept_esc("Orko", RUUL, RUUL_G, Q_RU, QT_RU, "RU1", "33", (RUUL_E, "acc+3", 7), 11, extra_acts=extra,
                        more=[E("GO State:", "chat", after="cg", before="cge", mn=1, premise=True, quote="RU2, recorded: the `.gobject info` reply for the cage is in the chat log (the cage opens for 30 s at the accept on both worlds, `qss`; D12)"),
                              EYES("cs", "RU2, RU3: the cage is open and Ruul walks in bear form (a shot, recorded, not read as a check)")])

    acts = [deaths_arm(RUUL_T)] + moved_block(RUUL, 40, 30, RUUL_AT)
    acts += [lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean"),
             follow_until(RUUL, "(trtDN or 0) >= 1 or GetTime() - trtAcc >= 100 or not trtMoved", "a1",
                          "the lead follows Ruul (3 yd/s) to point 13 and takes the first furbolg that attacks him, at most 100 s after the accept (FALLBACK window)", df=True, mx=400),
             lua("trtA1 = GetTime() return 'av a1 clock'", "the clock of the first ambush"),
             follow_until(RUUL, "GetTime() - trtA1 >= 7", "a17", "the lead defends Ruul to 7 s after the first defence, the window of the attacks", df=True, mx=60)]
    acts += fight_acts("k1", RUUL_T, 3, 25, "the lead selects a furbolg of the ambush and swings, until the three are dead")
    acts += [follow_until(RUUL, "GetTime() - trtAcc >= 96", "x95",
                          "the lead follows and defends Ruul to acc + 96 s, the end of the ambush's window (r1: a lead who stood here lost Ruul, who walked on)", df=True, mx=400)]
    chk = [moved_premise(RUUL), esc_alive(S["Ambush1"], RUUL, "x95")] + [E("seen %d " % e, "wire", after=S["Ambush1"], before="x95", mn=1, without=nostatic(e),
                                      quote="RU4: ambush 1 at point 13: a %s %d appears at (3449, -588) (`av:360-366`, `av:387`): wire `seen %d ` of no static spawn (STATICS: the village's furbolgs stream in on the walk) from the step's start to acc + 95 s (FALLBACK window); D3 (R1)" % (n, e, e))
                                    for (e, n) in [(3922, "Thistlefur Totemic"), (3921, "Thistlefur Ursa"), (3926, "Thistlefur Pathfinder")]]
    chk += [E("attack start by %d on 12818" % e, "wire", after=S["Ambush1"], before="a1+6", mn=1, without=nostatic(e),
              quote="RU4: and it attacks Ruul (`av:387`, `AttackStart`): wire `attack start by %d on 12818` of no static spawn; D3" % e) for e in (3922, 3921, 3926)]
    s_a1 = Step("Ambush1", "At point 13 three Thistlefur furbolgs attack Ruul: the lead kills them (RU4)", acts, chk, timeout=330)

    acts = esc_read("eo2", RUUL) + [deaths_arm(RUUL_T), lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean"),
            follow_until(RUUL, "(trtDN or 0) >= 1 or GetTime() - trtK1 >= 70 or not trtMoved", "a2",
                         "the lead follows Ruul to point 19 and takes the first furbolg that attacks him, at most 70 s after the first ambush's last death (FALLBACK window)", df=True, mx=300),
            lua("trtA2 = GetTime() return 'av a2 clock'", "the clock of the second ambush"),
            follow_until(RUUL, "GetTime() - trtA2 >= 7", "a27", "the lead defends Ruul to 7 s after the first defence, the window of the attacks", df=True, mx=60)]
    acts += fight_acts("k2", RUUL_T, 3, 25, "the lead selects a furbolg of the ambush and swings, until the three are dead")
    acts += [follow_until(RUUL, "GetTime() - trtK1 >= 71", "x71",
                          "the lead follows and defends Ruul to k1 + 71 s, the end of the ambush's window (r1 i1-20261114-183329: a lead who stood here lost Ruul, "
                          "\"Freedom to Ruul failed.\")", df=True, mx=400)]
    chk = [moved_premise(RUUL), esc_premise("eo2", RUUL), esc_alive(S["Ambush2"], RUUL, "x71")] + [E("seen %d " % e, "wire", after=S["Ambush2"], before="x71", mn=1, without=nostatic(e),
                                      quote="RU5: ambush 2 at point 19: a %s %d appears at (3506, -491) (`av:367-372`): wire `seen %d ` of no static spawn from the step's start to k1 + 71 s (FALLBACK window); D3 (R1)" % (n, e, e))
                                    for (e, n) in [(3922, "Thistlefur Totemic"), (3921, "Thistlefur Ursa"), (3926, "Thistlefur Pathfinder")]]
    chk += [E("attack start by %d on 12818" % e, "wire", after=S["Ambush2"], before="a2+6", mn=1, without=nostatic(e),
              quote="RU5: and it attacks Ruul: wire `attack start by %d on 12818` of no static spawn; D3" % e) for e in (3922, 3921, 3926)]
    s_a2 = Step("Ambush2", "At point 19 three more furbolgs attack Ruul: the lead kills them (RU5)", acts, chk, timeout=330)

    acts = esc_read("eo3", RUUL) + [lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean"),
            follow_until(RUUL, "trtSay['8265'] ~= nil or GetTime() - trtK2 >= 165 or not trtMoved", "h",
                         "the lead follows Ruul to point 25 and defends him (a respawned clear or a wanderer on the late legs is no subject: a FALLBACK `.aoedamage` ends a "
                         "defence after 20 s), until 8265 is heard, at most 165 s after the second ambush's last death (FALLBACK window)", df=True, fb=20, mx=500),
            lua("trtH = GetTime() return 'av h clock'", "the clock of the completion")]
    acts += sayread("y0en", "trtK2", [("8265", 100, 160)], None, "RU6: 8265 in the record within k2 + 100..160 s")
    acts += [follow_until(RUUL, "GetTime() - trtH >= 3.5", "h35", "the lead follows Ruul to 3.5 s after the line", mx=30)]
    acts += lread("qc", "return trtq('%s')" % esc(QT_RU), "RU6: the quest log's 6482 at h + 3")
    acts += status_read("cs2", Q_RU, "RU6: the quest as the server holds it (COMPLETE, not rewarded)")
    acts += [follow_until(RUUL, "GetTime() - trtH >= 21", "h21", "the lead follows Ruul to 21 s after the line, the end of the gone window", mx=60)]
    chk = [moved_premise(RUUL), esc_premise("eo3", RUUL),
           sayE("y0en", "8265", "RU6: at point 25 Ruul says 8265 (`av:374-380`; benilla's text unverified): the record holds it k2 + 100..160 s (FALLBACK window); D3 (R1)"),
           E("av q=complete", "lua", after="qc", before="qce", mn=1, quote="RU6: the escort's player has 6482 complete at point 25: the quest log reads it complete by h + 3; D3: nothing on rows completes it (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_RU, "chat", after="cs2", before="cs2e", mn=1, quote="RU6: and the server holds 6482 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D3"),
           E("gone %d " % RUUL_E, "wire", after="h+8", within=12, mn=1, quote="RU7: the path's end: he waits 10 s and is gone (`swp`, `esc:252-283`): wire `gone %d ` in h+8..h+20; D3 (R1)" % RUUL_E)]
    s_end = Step("End", "Ruul says 8265, 6482 completes and he is gone at the path's end (RU6, RU7)", acts, chk, timeout=330)

    steps = finish(setup, [accept, s_a1, s_a2, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-ruul", "Freedom-to-Ruul",
        "Ashenvale: Orko escorts Ruul Snowhoof through Thistlefur Village: two furbolg ambushes, 6482 completes at point 25 (W2, RU1, RU4-RU7)",
        steps, 300, SETUP_WHY, "cleared in Setup",
        "twelve static furbolgs stand within 20 yd of Ruul's path through the village, a Wildthorn Stalker, a Thistlefur Avenger, Dal Bloodclaw and three Thistlefur Shamans by the late legs "
        "(points 21-24) and an Ashenvale Bear 3809 2.8 yd from its last point, and the escort's base pulls a hostile in range onto him, so eleven `.aoedamage` (radius 25 to 35) from spots on the "
        "path clear them in Setup, in the path's order with the late legs last, none within 28 yd of the cage: (3331, -673), (3370.3, -669.4), (3395, -650), (3430, -625), (3455, -592), "
        "(3495, -540), (3497, -497), (3450.9, -471), (3340, -449), (3304, -490), (3250, -520); the clears respawn after 300 s and Ruul reaches points 21-25 about 180-280 s after the accept, "
        "so End defends him with a FALLBACK `.aoedamage` after 20 s of a defence",
        {}, {"quests_rewarded": [], "quests_absent": [Q_RU]}, "Orko", H_ORKO % ("6482", "Thistlefur Village"), [
            "Measures W2, RU1, RU4-RU7 (SHEET 5: Setup, Accept, Ambush1, Ambush2, End; Ruul 12818, the cage 48166, the quest 6482). RU2 (the cage, `.gobject info`) and RU3 (the bear form, a shot) are "
            "recorded. FALLBACKs: god mode, the clears, the hop, the reads (`.npc info`, `.npc aiinfo`, `.gobject info`, `.gps`, `.quest status`), the clock windows, and a named `.aoedamage` after "
            "25 s of a fight, and the escort's guard (a FALLBACK `.aoedamage 20000 40` once his hits taken reach 30 % of his health, at most once in 5 s). The accept, the follow (defending, to the ambush windows' ends) and the fights are a player's. SHEET point not followed: the clear spot (3360, -680) is 19 yd from the cage, so the village's south is cleared "
            "from (3331, -673) and (3370.3, -669.4) with radius 25 and 30, 28 and 33 yd from Ruul; the village is on several floors, each spot's z is a floor of the table. Deviations: windows that "
            "open before their mark (acc+45, k1+30) open at the step's start. KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is expected green. About 5 min. "
            "RERUN: Ruul is back 300 s after the end. Not covered: RU8-RU10."])


# ---------------------------------------------------------------------------------------------------------------------------------------- Torek
def card_torek():
    S = step_marks(["Accept", "Path", "Gate", "End"])
    setup = setup_esc("Orko", TOREK, TOREK_G, TOREK_AT, [], CLS["torek"], ("83", "2"),
                      "Setup: god mode, one hop to Torek, his flags and faction before the accept and his AI class read (W2)", "Torek south of Silverwing Outpost")
    extra = [hold_until("trtAcc", 1.8), pick("Splintertree Raider", every=0.5, mx=16), w(0.5)] + npc_info("f2", "TO2: the nearest raider at the accept + 2 s: faction") + [
        lua("TargetByName('Torek', true) return 'pre'", "the lead picks Torek again for the follow (a frame late)"), w(0.5)]
    # r2 (i1-20261114-222415, i3-20261114-222235): the Accept held the lead at the spawn to acc + 13.9 while Torek left point 0 at acc + 8.1 (he runs
    # 7.8 yd/s, the lead 7), so at point 8 (acc + 21) the lead stood 48 yd behind him, beyond the say's 25 yd, and 8282 was never heard. The step now
    # ends at acc + 9 (its reads end about acc + 8.7) and the move window is acc + 2..9 (his moves at acc + 2.5 and acc + 8.1 on both worlds).
    accept = accept_esc("Orko", TOREK, TOREK_G, Q_TO, QT_TO, "TO1, TO2", "1174", (TOREK_E, "acc+2", 7), 9, extra_acts=extra,
                        says=[("8284", 0, 3, "TO1: at the accept he says 8284 (`av:530-549`; benilla's text unverified): the record holds it in acc..acc+3; D4: rows have no accept hook (R1)")],
                        more=[E("Faction: 1174.", "chat", after="f2", before="f2e", mn=1,
                               quote="TO2: every raider within 40 yd of Torek takes faction 1174 until its respawn (`av:539-542`): `.npc info` on the nearest Splintertree Raider at about acc + 2 s says \"Faction: 1174.\"; D4 (R1)"),
                              E("move %d " % RAIDER_E, "wire", after="acc", before="ae", mn=3, per_unit=True,
                                quote="TO8: the raiders follow Torek (`av:560` at 8bb8a7b11, `MoveFollow` 2-4 yd off, at his side or behind; rows 3310053 step 1, then one of "
                                      "the follows 3310132-3310179 of this Torek, `FOLLOW` on Torek): the three raiders 32378-32380 stand within 4 yd of him and have no path of their own (`cre`: "
                                      "movement 0), so a wire `move 12859 ` of each from the accept to the step's end (about acc + 9) is the follow; D4 (R1)")])

    acts = [deaths_arm(["Silverwing Sentinel", "Silverwing Warrior", "Duriel Moonfire"])] + moved_block(TOREK, 20, 30, TOREK_AT)
    acts += [lua("trtDf = nil trtDN = 0 return 'av defence armed'", "the follow tick's defence starts clean"),
             follow_until(TOREK, "GetTime() - trtAcc >= 36 or not trtMoved", "p36",
                          "the lead follows Torek (he runs 8 yd/s, the lead 7) and defends him with no swing, to 36 s after the accept: the defenders of the outpost fight him "
                          "and the lead (TO9, recorded); a defence that lasts 8 s ends by a FALLBACK `.aoedamage 5000 30`", df=True, mx=200, fb=8, ns=True)]
    acts += sayread("y0pa", "trtAcc", [("8278", 5, 15), ("8282", 15, 35)], None, "TO3: 8278 within acc + 5..15 s and 8282 within acc + 15..35 s")
    chk = [moved_premise(TOREK),
           sayE("y0pa", "8278", "TO3: at point 1 Torek says 8278 (`av:472-477`; benilla's text unverified): the record holds it acc + 5..15 s; D4 (R1)"),
           sayE("y0pa", "8282", "TO3: at point 8 he says 8282: the record holds it acc + 15..35 s; D4")]
    s_path = Step("Path", "The lead follows Torek into the outpost: he says 8278 and 8282 (TO3; TO4 and TO9 are in the wire log)", acts, chk, timeout=150)

    # r2: the defending follow's swings were refused out of range (i1 five, i3 four `swing refused: range`, all before the gate): the outpost's defenders
    # are not the subject (TO9 is recorded), so the defence to the gate starts no swing and a defence of 8 s ends by the FALLBACK blow; the gate came at
    # acc + 134 (i1) and acc + 144 (i3), so its FALLBACK clock is acc + 200.
    acts = esc_read("eo2", TOREK) + [follow_until(TOREK, "trtfind('Duriel Moonfire') or GetTime() - trtAcc >= 200 or not trtMoved", "g",
                         "the lead follows Torek and defends him with no swing to point 19, until Duriel Moonfire is selected, at most 200 s after the accept (FALLBACK window); "
                         "a defence that lasts 8 s ends by a FALLBACK `.aoedamage 5000 30`", df=True, mx=500, fb=8, ns=True),
            lua("trtG = GetTime() return 'av g clock'", "the clock of the gate")]
    acts += [deaths_arm(["Silverwing Sentinel", "Silverwing Warrior", "Duriel Moonfire"]),
             follow_until(TOREK, "GetTime() - trtG >= 7", "g7", "the lead defends Torek with no swing to 7 s after the gate, the window of the first attacks (the fight's melee hold follows)",
                          df=True, mx=40, ns=True)]
    acts += fight_acts("k", ["Duriel Moonfire", "Silverwing Sentinel", "Silverwing Warrior"], 3, 25, "the lead selects Duriel and his two defenders in turn and swings, until three deaths are counted")
    acts += [until("trtkm('%s', false) return trtSay['8280'] ~= nil or GetTime() - trtK >= 20 or not trtMoved" % esc(TOREK), every=0.5, mx=60, mk="h", c="TO6: until 8280 is heard, at most 20 s after the last death"),
             lua("trtH = GetTime() return 'av h clock'", "the clock of the completion")]
    acts += sayread("y0ga", "trtK", [("8280", 0, 15)], None, "TO6: 8280 in the record within k..k+15")
    acts += [follow_until(TOREK, "GetTime() - trtH >= 3.5", "h35", "the lead stands by Torek to 3.5 s after the line", mx=30)]
    acts += lread("qc", "return trtq('%s')" % esc(QT_TO), "TO6: the quest log's 6544 at h + 3")
    acts += status_read("cs2", Q_TO, "TO6: the quest as the server holds it (COMPLETE, not rewarded)")
    chk = [moved_premise(TOREK), esc_premise("eo2", TOREK), esc_alive(S["Gate"], TOREK, "cs2e"),
           E("seen 12860 ", "wire", after=S["Gate"], before="g+3", mn=1, quote="TO5: at point 19 Duriel Moonfire 12860 appears at the gate (`av:478-483`): wire `seen 12860 ` from the step's start to 3 s after he is selected (FALLBACK clock); D4 (R1)"),
           E("seen 12896 ", "wire", after=S["Gate"], before="g+3", mn=1, without=nostatic(12896), quote="TO5: a Silverwing Sentinel 12896 with him (`av:478-483`): wire `seen 12896 ` of no static spawn of the outpost (STATICS) in the same window; D4"),
           E("seen 12897 ", "wire", after=S["Gate"], before="g+3", mn=1, without=nostatic(12897), quote="TO5: and a Silverwing Warrior 12897: wire `seen 12897 ` of no static spawn in the same window; D4"),
           E("attack start by 12860 on 12858", "wire", after=S["Gate"], before="g+6", mn=1, quote="TO5: Duriel attacks Torek (`av:502`, `AttackStart(m_creature)`): wire `attack start by 12860 on 12858`; D4"),
           sayE("y0ga", "8280", "TO6: after the three are dead Torek says 8280 (`av:484-487`): the record holds it in k..k+15; D4 (R1)"),
           E("av q=complete", "lua", after="qc", before="qce", mn=1, quote="TO6: the escort's player has 6544 complete at point 20: the quest log reads it complete by h + 3; D4: nothing on rows completes it (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_TO, "chat", after="cs2", before="cs2e", mn=1, quote="TO6: and the server holds 6544 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D4")]
    s_gate = Step("Gate", "At point 19 Duriel Moonfire and two defenders attack Torek: the lead kills them, Torek says 8280 and 6544 completes (TO5, TO6)", acts, chk, timeout=500)

    # TO8 at the path's end: a raider that fought on the way evades to its spawn and leaves the follow (the review's residual, the same on rows), so the
    # despawn at point 22 is judged only when a raider still stands by the lead after the gate.
    acts = [lua("TargetByName('Splintertree Raider', true) return 'pre'", "TO8: the nearest raider by name (a frame late)"), w(0.5)]
    acts += lread("rn", "local n = UnitName('target') == 'Splintertree Raider' and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) "
                        "ClearTarget() return n and 'av raider=near' or 'av raider=none'", "for TO8: a raider still follows, within 28 yd of the lead")
    # 8281 is read against 8280's own record time, not the h tick: point 21 is about 4 yd past point 20, so 8281 comes about 0.5 s after 8280 on both
    # modes, and when the gate's deaths come inside the g7 stand (the guard's blow) both texts are said before the h tick (i1-20261115-042206: 8281 at h - 2.2).
    acts += sayread("y0en", "trtSay['8280']", [("8281", 0, 6)], None, "TO7: 8281 in the record within 0..6 s after 8280's")
    acts += [hold_until("trtH", 76, mk="h76", mx_extra=60)]
    chk = [moved_premise(TOREK),
           sayE("y0en", "8281", "TO7: at point 21, about 4 yd past point 20, Torek says 8281 (`av:488-497`): the record holds it 0..6 s after 8280's (`av:484-487`); D4 (R1)"),
           E("gone %d " % TOREK_E, "wire", after=S["End"], before="h76", mn=1, quote="TO7: after his 60 s at point 21 the path ends and he is gone (`swp`, `esc:252-283`): wire `gone %d ` from the step's start (about h + 5) to h + 76 s; D4 (R1)" % TOREK_E),
           E("av raider=near", "lua", after="rn", before="rne", mn=1, premise=True,
             quote="for TO8: a Splintertree Raider still follows Torek after the gate, within 28 yd of the lead; otherwise every raider fought, evaded to its spawn "
                   "and left the follow, and the despawn at point 22 cannot be judged"),
           E("gone %d " % RAIDER_E, "wire", after=S["End"], before="h76", mn=1,
             quote="TO8: at point 22 every raider within 40 yd of Torek is despawned (`av:499-503` at 8bb8a7b11, `DisappearAndDie`; they follow him there, `av:560`; rows the "
                   "same at the path's last point): a wire `gone 12859 ` from the step's start to h + 76 s; D4 (R1)")]
    s_end = Step("End", "The lead stands by Torek: he says 8281, and after 60 s the raiders with him and Torek are gone (TO7, TO8)", acts, chk, timeout=200)

    steps = finish(setup, [accept, s_path, s_gate, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-torek", "Toreks-Assault",
        "Ashenvale: Orko follows Torek and his raiders into Silverwing Outpost: Duriel Moonfire and two defenders at the gate, 6544 completes at point 20 (W2, TO1-TO3, TO5-TO8)",
        steps, 200, SETUP_WHY, "none: the defenders are the content", "the seven Sentinels and three Warriors by points 13-20 and Duriel's gate are the assault: nothing is cleared",
        {}, {"quests_rewarded": [], "quests_absent": [Q_TO]}, "Orko", H_ORKO % ("6544", "the Splintertree camp"), [
            "Measures W2, TO1-TO3, TO5-TO8 (SHEET 5: Setup, Accept, Path, Gate, End; Torek 12858, the raiders 32378-32380, the quest 6544). Since the module fixes (8bb8a7b11; rows "
            "20261117030000) the raiders follow Torek: TO8 is judged twice, their follow moves in the Accept and their despawn at point 22 in the End (a premise: a raider still "
            "by the lead after the gate; one that fought evades to its spawn and stays there on 1174 until its respawn, on both worlds). TO4 (Rend, Thunderclap) and TO9 (the defenders' attacks) are in "
            "the wire log, not judged. FALLBACKs: god mode, the hop, the reads, the clock windows, a named `.aoedamage` after 25 s of the gate fight, a named `.aoedamage 5000 30` after 8 s of a defence on the way to the gate (the lead starts no swing there: the client refuses a follow of a hostile, so a swing would be out of reach), and the escort's guard (a FALLBACK `.aoedamage 20000 40` once his hits taken reach 30 % of his health, at most once in 5 s). The accept, "
            "the follow and the fights are a player's. Deviations: the Gate's `seen 12896` and `seen 12897` bar the wire guids of the outpost's static Sentinels and Warriors (STATICS; the guid's low part as the "
            "database guid is a lab point), Duriel's own `seen` and attack on Torek are sharp; a window that opens before its mark opens at the step's start; the gate's death count starts when Duriel is "
            "selected and is by names (Duriel, Sentinel, Warrior), so a static killed in the gate fight counts too and the last death can come before the summons' (8280's window may then read late). KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is "
            "expected green. About 5 min. RERUN: Torek is back 300 s after the end, a despawned raider 900 s after its despawn (`cre`): wait 15 min between runs on one world. "
            "Not covered: TO10-TO12."])


# ---------------------------------------------------------------------------------------------------------------------------------------- Foulweald
MOUND_AT = (2232.68, -1550.47, 90.0)
BASKET_E, BANNER_E, AURA_E, BANNER_ITEM, TOTEM_ITEM = 178227, 178205, 178207, 16972, 16976
MOUND_E, MURGUT_E = 178206, 12918
FW = ["Enraged Foulweald"]
KARANG_AT = (3345.5, 1013.9, 3.9)
BANNER_SPOT = (2238.0, -1548.0)  # the use's place, 1.4 yd from where the banner stands (2239.4, -1548.0)
# 20 yd south-east of the banner, 15 yd and more off the Foulwealds' walks from their four spots to the mound and the banner: they attack a player
# within a few yards of their walk (r1: at 3.5-3.8 yd), and one in combat never reaches the banner (r1 i1-20261114-184818, i3-20261114-184553)
STAND_AT = (2250.0, -1565.0)


def fw_setup():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_AV, "the card's Lua helpers"), lua("trtQT = nil return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % KARANG_G, "FALLBACK, setup: the one hop to Karang in Zoram'gar (no game_tele names the place)"), w(8)]
    acts += here("sp", KARANG_AT[0], KARANG_AT[1], KARANG_AT[2], 15, "the place read after the hop: on Karang's level, within reach")
    acts += list(GM_OFF) + [w(2), lua("trtAcc = nil trtQT = '%s' return trtwatch()" % esc(QT_FW), "the quest log's event watches 6621"),
                            pick("Karang Amakkar", every=0.5, mx=16), w(0.5), click(KARANG_G, "the player's click on Karang opens his quest dialog")]
    acts += [w(1), until("return trtaccept('%s') == 'accepted'" % esc(QT_FW), every=2, mx=10, mk="acc", c="the player presses Accept on 6621 \"King of the Foulweald\" (Karang's Banner comes with it)"), w(2)]
    acts += lread("qa", "return trtq('%s')" % esc(QT_FW), "6621 is in the quest log after the accept")
    acts += lread("bg", "return 'av item%d=' .. trtcount(%d)" % (BANNER_ITEM, BANNER_ITEM), "Karang's Banner 16972 is in the bags after the accept")
    acts += [say(".gm on", "FALLBACK, setup: a GM again for the clear and the hop to the mound"), w(1)]
    acts += [say(FLOOR.go(1, 2250.0, -1530.0, 89.4, "the mound's clear: Oakpaw and a Foulweald Warrior within 45 yd"), "FALLBACK, setup: the clear's spot"), w(1.5),
             say(".aoedamage 5000 25", "FALLBACK, the trash: Oakpaw and the Foulweald Warrior die (the wire deaths are recorded)"), w(2),
             say(FLOOR.go(1, 2238.0, -1548.0, 90.5, "the mound's spot: 5.9 yd from the mound 99996, within the focus's 7 yd"), "FALLBACK, setup: the standing place by the mound"), w(8)]
    acts += list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put the lead on Karang's level (|dz| < 3 yd) within 15 yd (2D) of his spawn; otherwise cannot judge"),
           E("av q=open", "lua", after="qa", before="qae", mn=1, premise=True, quote="6621 is in the quest log after the accept; otherwise the accept did not happen and the card cannot be judged"),
           E("av item%d=1" % BANNER_ITEM, "lua", after="bg", before="bge", mn=1, premise=True, quote="the accept gave Karang's Banner (the bags hold one); otherwise the use cannot be played"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, one hop to Karang, the accept of 6621, the mound's clear and the hop to the mound", acts, chk, control=True, timeout=240)


def fw_use(stand_off):
    """The use of the banner; stand_off: the lead then steps 20 yd off the Foulwealds' walks (they channel at the banner), else he stays by the banner
    (they come to him and fight him, so none channels)."""
    acts = [lua("trtAcc = nil trtQT = nil return trtwatch()", "the record is armed afresh at the use"),
            until("local ok = trtuse(%d) if ok then trtU = GetTime() end return ok" % BANNER_ITEM, every=2, mx=6, mk="u", c="FW1: the player uses Karang's Banner by the mound (a right click on the item)"),
            hold_until("trtU", 1), mark("gnus"), say(".gobject near 15", "FALLBACK, a GM read: the objects within 15 yd at u + 1"), w(2), mark("gneus")]
    if stand_off:
        acts += [walk(STAND_AT[0], STAND_AT[1], "FW4's place: the player steps 20 yd south-east of the banner, off the Foulwealds' walks to it (they attack a player by their way)")]
    acts += [hold_until("trtU", 3.5, mk="u35"), lua("TargetByName('Enraged Foulweald', true) return 'pre'", "FW2: the first Enraged Foulweald by name (a frame late)"), w(0.5),
             mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the first Enraged Foulweald (a rows world has none: the reply then names no creature)"), w(2), mark("aie"), clear_target(), w(0.5)]
    chk = [E("Entry %d" % BANNER_E, "chat", after="gnus", before="gneus", mn=1, quote="FW1: the banner 178205 is planted at the mound (`spl:16393`, `se:1586-1600`; the reply's form is a lab point): `.gobject near 15` at u + 1 lists it; the spell is the same on both worlds"),
           E("seen 12921 ", "wire", after="u", within=4, mn=2, per_unit=True,
             quote="FW2: two Enraged Foulwealds 12921 come at spots 0 and 1 (`av:795-823`): two wire `seen 12921 ` in u..u+3; D5: rows send a Foulweald Warrior 3743 and an Ursa 3749 instead (R2)")]
    chk += aiinfo_checks("ai", CLS["fw"], "the first Enraged Foulweald", "no 12921 comes on rows: the reply names no creature (recorded as the absence)")
    text = ("The lead uses Karang's Banner by the mound and steps off: the banner is planted, two Enraged Foulwealds come (FW1, FW2, W2)" if stand_off else
            "The lead uses Karang's Banner by the mound and stays by it: the banner is planted, two Enraged Foulwealds come (FW1, FW2, W2)")
    return Step("Use", text, acts, chk, timeout=60)


FW_SPLIT = ("TWO CARDS, ONE EVENT: since the module fixes (`av:1056-1072` at 8bb8a7b11; rows 20261117030000, 3310096: the banner 178205 within 5 yd) the first "
            "Destroy Karang's Banner tick 20783 on a Foulweald channelling at the banner ends the event: the banner goes, no Murgut. The channel 20786 ticks after 10 s "
            "(`spl:16442`), and the lab character cannot kill a Foulweald (786-846 hp) in 10 s, so one card cannot both watch a channel and reach Murgut. "
            "av-foulweald-banner stands off, lets the first channel tick and judges the end (FW4, FW6); av-foulweald stands by the banner, where the Foulwealds come "
            "to the lead and fight him (a Foulweald in combat never channels, `av:1025-1053` at 8bb8a7b11), and judges the Murgut path (FW5, FW7-FW11). A split keeps every clause "
            "on a played path; a reorder cannot, because the end at the first tick closes the Murgut path for the rest of the event.")


def card_foulweald_banner():
    S = step_marks(["Use", "Banner", "Quiet"])
    setup, s_use = fw_setup(), fw_use(True)

    acts = [until("trtSay['8398'] ~= nil or GetTime() - trtU >= 41", every=0.5, mx=100, mk="e",
                  c="the lead stands 20 yd off the banner with no swing, until the first 8398 is heard, at most 41 s after the use (FALLBACK window)"),
            lua("trtE = GetTime() return 'av e clock'", "the clock of the first channel")]
    acts += sayread("y0ba", "trtU", [("8398", 5, 40)], None, "FW4: 8398 in the record within u + 5..40 s")
    acts += [hold_until("trtE", 13, mk="e13"), mark("gnb"), say(".gobject near 25", "FALLBACK, a GM read: the objects within 25 yd at e + 13 (the banner stands 20 yd off)"), w(2)]
    acts += gps_probe("pgb") + [mark("gnbe")]
    chk = [E("av say8398=ok", "lua", after="y0ba", before="y0bae", mn=1, quote="FW4: out of combat each Enraged Foulweald walks to the banner and channels at it with the emote 8398 (`av:1006-1022` at 8bb8a7b11; benilla's emote text unverified): the record holds it in u+5..u+40; D5 (R2)"),
           E("start 20786 by 12921", "wire", after=S["Banner"], before="e+2", mn=1, quote="FW4: and channels 20786 at the banner (the cast line's form is a lab point): wire `start 20786 by 12921` from the step's start to e + 2; D5"),
           E("Entry %d" % MOUND_E, "chat", after="gnb", before="gnbe", mn=1, premise=True,
             quote="for FW6: the `.gobject near 25` reply came and reaches the mound 178206 (23 yd off); otherwise the banner's absence cannot be read"),
           F("Entry %d" % BANNER_E, "chat", after="gnb", before="gnbe",
             quote="FW6: the channel's first tick 20783 on a Foulweald with the banner within 5 yd ends the event and the banner is removed (`av:1056-1072` at 8bb8a7b11, "
                   "`EventEnded`; rows 3310066 under 3310193, the banner within 5 yd): no `.gobject near 25` reply at e + 13 lists 178205; a `.gps` reply is inside the window")]
    s_banner = Step("Banner", "An Enraged Foulweald channels at the banner with 8398; the channel's first tick ends the event and the banner is gone (FW4, FW6)", acts, chk, timeout=120)

    acts = [hold_until("trtU", 192, mk="q192", mx_extra=60)]
    chk = [F("seen %d " % MURGUT_E, "wire", after=S["Quiet"], before="q192",
             quote="FW6: and with the event ended no Chief Murgut 12918 comes at 180 s (`av:859-869` at 8bb8a7b11, `EventEnded` resets the mound; rows: the ended event is the map event 3310090 ended in failure, no Murgut): no wire `seen 12918 ` "
                   "from the step's start to u + 192 s")]
    s_quiet = Step("Quiet", "The lead stands off to u + 192 s: no Chief Murgut comes (FW6)", acts, chk, timeout=240)

    steps = finish(setup, [s_use, s_banner, s_quiet])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-foulweald-banner", "King-of-the-Foulweald",
        "Ashenvale: Orko plants Karang's Banner and stands off: an Enraged Foulweald channels at it, the first tick ends the event, no Murgut (W2, FW1, FW2, FW4, FW6)",
        steps, 330, SETUP_WHY, "cleared in Setup",
        "Oakpaw 10640 (a rare, 35 yd) and a Foulweald Warrior 3743 (44 yd) stand within 45 yd of the mound and would pull into the event, so one `.aoedamage 5000 25` from (2250, -1530) clears them in Setup",
        {}, {"quests_rewarded": [216], "quests_absent": [Q_FW]}, "Orko", H_ORKO % ("6621", "Zoram'gar"), [
            FW_SPLIT,
            "Measures W2, FW1, FW2, FW4, FW6 (SHEET 5: Setup, Use, Banner, Quiet; Karang 34184, the mound 99996, the quest 6621). After the use the lead stands 20 yd "
            "south-east of the banner (2250, -1565), off the Foulwealds' walks, with no swing to the end. FALLBACKs: god mode, the hops, the clear, the reads (`.gobject near`, "
            "`.npc aiinfo`, `.gps`), the clock windows. The accept and the use of the banner are a player's. The Setup includes the accept (a control step). Deviations: a "
            "window that opens before its mark (e-1) opens at the step's start. KNOWN FAILS: " + ROWS_FAIL + " C++ worlds: every judged step is expected green. About 6 min. "
            "RERUN: both modes reset the mound at the end; the rows still meet the ended run's queued 170 s and 180 s steps, so wait 200 s (just over 180 s, with a margin) between two runs of this card on one world; "
            "after or before av-foulweald wait 10 min. Not covered: FW3, FW12, FW14. Not yet carded: a restart right after the early end (the rows still meet the old run's queued steps, a known rows defect to be fixed first)."])


def card_foulweald():
    S = step_marks(["Use", "Banner", "Murgut", "Loot", "End"])
    setup, s_use = fw_setup(), fw_use(False)

    # Banner: the lead stays by the banner. A Foulweald walking to it meets him there and fights him (r1: they attack a player within 3.5-3.8 yd of their
    # walk); one in combat never channels (`av:1025-1053` at 8bb8a7b11). A channel that starts anyway would end the event at its first tick, 10 s on: the
    # guard below answers each new 8398 at once with one FALLBACK blow, so the channeller dies before its tick (the lab character's damage).
    acts = [lua("function trtfwg() local n = trtCnt['8398'] or 0 if n > (trtFWG or 0) then trtFWG = n trtFWN = (trtFWN or 0) + 1 "
                "SendChatMessage('.aoedamage 5000 25', 'SAY') end end trtFWG = trtCnt['8398'] or 0 trtFWN = 0 "
                "local g = trtguard trtguard = function() g() trtfwg() end return 'av banner guard armed'",
                "FALLBACK, the banner's guard: each new 8398 (a channel at the banner) gets one `.aoedamage 5000 25` on the fight's next tick, inside the channel's 10 s"),
            deaths_arm(FW)]
    acts += fight_acts("d", FW, 1, 40, "FW5: the lead, by the banner, selects an Enraged Foulweald that comes to him and swings until one is dead")
    acts += [hold_until("trtD", 4, mk="d4"),
             # r2 (i1 22:35:19.283, i3 22:33:02.946): `swing refused: facing` 43 ms after d4. Fight d ended with a second Foulweald still selected and
             # trtIR (the in-reach clock) still set, so the first tick below swung at once, before the melee hold had turned the lead: the clock restarts.
             lua("trtDW = trtDW trtDB = trtDT trtIR = nil return 'av kills'", "the kill count restarts, and the in-reach clock with it (the first swing waits a second in reach)"),
             A({"melee": True}, "the lead holds melee"),
             until("local d = GetTime() - trtU >= 171 if not d then trtft({'Enraged Foulweald'}, 99999, nil, 4) end return d", every=0.5, mx=400, mk="k171", face=True,
                   c="FW5: the lead kills every Enraged Foulweald that comes (each a recorded replacement) until u + 171 s"),
             A({"melee": False}, "the lead stops fighting by u + 172 s"),
             hold_until("trtU", 173, mk="k173")]
    chk = [E("seen 12921 ", "wire", after=S["Banner"], before="d+3", mn=1, quote="FW5: a Foulweald killed in the first 170 s is replaced at a random spot of four (`av:837-862`): a new wire `seen 12921 ` from the step's start (the first two stood before it) to d + 3; D5 (R2)")]
    s_banner = Step("Banner", "The lead stands by the banner and kills the Enraged Foulwealds that come to him; a replacement comes (FW5)", acts, chk, timeout=300)

    # Murgut. The step starts at u + 173, before Murgut's 180 s: the walk back below took 6 s on w1-20261115-043323 (3 s on i1-20261115-043820), so with
    # it in the Banner step the Murgut step started at u + 180.5, 0.6 s after his `seen` at u + 179.9, and FW7's window missed him.
    acts = [walk(BANNER_SPOT[0], BANNER_SPOT[1], "the player walks back to the use's place by the banner, for Murgut and the reads by the banner"),
            say(".aoedamage 5000 45", "FALLBACK, the Foulwealds left after the replacements' end (170 s, `av:837-862`) are no subject: one blow from the banner "
                                      "(the four spots stand within 37 yd of it) clears them, so none is on the lead when he opens the basket (r1: their hits broke "
                                      "the Opening cast 22810 on both worlds)"), w(2)]
    acts += lread("fg", "return 'av guard=' .. tostring(trtFWN or 0)", "a record, not judged: the banner guard's FALLBACK blows (0 when every Foulweald fought the lead)")
    acts += [until("return trtfind('Chief Murgut') or GetTime() - trtU >= 190", every=0.5, mx=120, mk="m", c="the lead stands by the banner until Chief Murgut can be selected, at most 190 s after the use (FALLBACK window)"),
            lua("trtM = GetTime() return 'av m clock'", "the clock of Murgut's coming"), clear_target(), w(1), mark("gnmu"), say(".gobject near 15", "FALLBACK, a GM read: the objects within 15 yd at m + 1"), w(2), mark("gnemu"),
            hold_until("trtU", 190.5, mk="m190", mx_extra=60)]
    acts += lread("n83", "return trtn('8350')", "FW13, a record, not judged: the count of 8350, Murgut's aggro line")
    acts += [deaths_arm(["Chief Murgut"])] + fight_acts("km", ["Chief Murgut"], 1, 60, "FW9: the lead selects Chief Murgut and swings until he is dead")
    acts += [hold_until("trtKM", 1, mk="km1"), mark("gn2mu"), say(".gobject near 10", "FALLBACK, a GM read: the objects within 10 yd at km + 1"), w(2), mark("gn2emu"), hold_until("trtKM", 3.5, mk="km35")]
    acts += sayread("y0mu", "trtKM", [("8351", 0, 3)], None, "FW9: 8351 in the record within km..km+3")
    chk = [E("Entry %d" % BANNER_E, "chat", after="gnmu", before="gnemu", mn=1, premise=True,
             quote="the banner still stands at m + 1: no channel tick ended the event in the Banner step (`av:1056-1072` at 8bb8a7b11); otherwise there is no Murgut "
                   "path and the step cannot be judged (av-foulweald-banner judges that end)"),
           E("seen %d " % MURGUT_E, "wire", after=S["Murgut"], before="m190", mn=1, quote="FW7: at 180 s Chief Murgut 12918 comes at spot 3 (2260.9, -1547.91) (`av:880-897`; the rows the same since the module fixes, the old `evs` spot was (2208.93, -1567.59)): wire `seen 12918 ` from the step's start (u + 173) to u + 190.5 s (the spot is recorded); on both worlds"),
           E("Entry %d" % AURA_E, "chat", after="gnmu", before="gnemu", mn=1, quote="FW8: with him the banner aura 178207 stands at the banner for 120 s (`av:890-895`; the reply's form is a lab point): `.gobject near 15` at m + 1 lists it; D5 (R2)"),
           sayE("y0mu", "8351", "FW9: Murgut's death says 8351 (`aie` 1291802, both modes): the record holds it in km..km+3"),
           E("Entry %d" % BASKET_E, "chat", after="gn2mu", before="gn2emu", mn=1, quote="FW9: and drops the basket 178227 (20818): `.gobject near 10` at km + 1 lists it; on both worlds")]
    s_murgut = Step("Murgut", "Chief Murgut comes at 180 s with the banner aura: the lead kills him, he says 8351 and the basket stands (FW7-FW9, FW13)", acts, chk, timeout=600)

    # Loot
    acts = lread("md", "return (trtDT - trtDB >= 1) and 'av murgut=dead' or 'av murgut=alive'", "the premise: Chief Murgut's death was counted in the step before")
    # r2 (i1-20261114-223138, i3-20261114-222939): the Opening cast hit the basket (`spell 22810 by player hit on 178227`, `go~ 178227 state 1 -> 0`)
    # and the loot window had a row (trtloot true), but the bags stayed empty (`av item16976=0`) and 6621 INCOMPLETE: benilla's LootSlot only confirms a
    # pending bind-on-pickup row; a row is taken by 1.12's shift-click auto-loot, the client's switch `autoLootDefault` (the Deadmines, Searing Gorge
    # and Thousand Needles cards' way). So the switch is on from before the click until the totem is in the bags.
    acts += [lua("CloseLoot() SetCVar('autoLootDefault', '1') return 'autoloot on'", "the player's shift-click loot (each row is taken as the window opens)"),
             click({"object_entry": BASKET_E}, "FW10: the player opens the basket (a click on the object, within reach)"), w(1.5),
             until("trtloot() if trtcount(%d) > 0 then trtLT = GetTime() return true end return false" % TOTEM_ITEM, every=1, mx=14, mk="lt",
                   c="FW10: the player takes what the basket holds (the totem 16976, 100 %), at most 15 s after the click (the Opening is a 5 s cast); a pending "
                     "bind-on-pickup row is confirmed (LootSlot)"),
             lua("trtLT = trtLT or GetTime() CloseLoot() SetCVar('autoLootDefault', '0') return 'autoloot off'", "the window closed and the switch off again"), w(2),
             hold_until("trtLT", 3.2, mk="lt3")]
    acts += status_read("ls", Q_FW, "FW10: the quest as the server holds it three seconds after the loot (COMPLETE, not rewarded)")
    acts += lread("bt", "return 'av item%d=' .. trtcount(%d)" % (TOTEM_ITEM, TOTEM_ITEM), "FW10: the bag scan: Murgut's Totem 16976")
    chk = [E("av murgut=dead", "lua", after="md", before="mde", mn=1, premise=True,
             quote="Chief Murgut died in the Murgut step (the death count by name); otherwise there is no basket and the step cannot be judged (Loot is not expect-failed on rows, where Murgut comes too)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_FW, "chat", after="ls", before="lse", mn=1, quote="FW10: the totem completes 6621 (`gl`, `w0507:3820`; the same rows on both worlds): the server holds it as COMPLETE, not rewarded"),
           E("av item%d=1" % TOTEM_ITEM, "lua", after="bt", before="bte", mn=1, quote="FW10: and the bag scan counts one Murgut's Totem 16976")]
    s_loot = Step("Loot", "The lead opens the basket and takes Murgut's Totem: 6621 completes (FW10)", acts, chk, timeout=120)

    # End
    acts = [walk(2238.0, -1548.0, "the player walks back to the banner spot, 6 yd from the mound"), hold_until("trtU", 478, mk="e478", mx_extra=300),
            mark("gn3"), say(".gobject near 15", "FALLBACK, a GM read: the objects within 15 yd at u + 478"), w(2)] + gps_probe("pg") + [hold_until("trtU", 491, mk="e491"), mark("pge")]
    chk = [F("Entry %d" % BANNER_E, "chat", after="gn3", before="pge", quote="FW11: at 480 s the event ends and the banner is removed (`av:908-911`, `av:825-835`): no `.gobject near 15` reply in u+478..u+491 lists 178205; a `.gps` reply is inside the window; D5: rows have no end, the banner lasts its own duration (R2)"),
           F("seen 12921 ", "wire", after=S["End"], before="pge", quote="FW2: the phase-1 replacements end at 180 s: no wire `seen 12921 ` in the step (recorded on rows, where none comes)")]
    s_end = Step("End", "The lead waits by the banner spot: at 480 s the event ends and the banner is removed (FW11)", acts, chk, timeout=420)

    steps = finish(setup, [s_use, s_banner, s_murgut, s_loot, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("av-foulweald", "King-of-the-Foulweald",
        "Ashenvale: Orko plants Karang's Banner and holds it: Enraged Foulwealds fight him, Chief Murgut and his totem, the event's end at 480 s (W2, FW1, FW2, FW5, FW7-FW11)",
        steps, 540, SETUP_WHY, "cleared in Setup",
        "Oakpaw 10640 (a rare, 35 yd) and a Foulweald Warrior 3743 (44 yd) stand within 45 yd of the mound and would pull into the event, so one `.aoedamage 5000 25` from (2250, -1530) clears them in Setup",
        {}, {"quests_rewarded": [216], "quests_absent": [Q_FW]}, "Orko", H_ORKO % ("6621", "Zoram'gar"), [
            FW_SPLIT,
            "Measures W2, FW1, FW2, FW5, FW7-FW11 (SHEET 5: Setup, Use, Banner, Murgut, Loot, End; Karang 34184, the mound 99996, the quest 6621). FW13 (8350) is a count in the record. W2 reads "
            "the first Enraged Foulweald after the use; on a rows world none comes and the read is recorded as the absence. FALLBACKs: god mode, the hops, the clear, the reads (`.gobject near`, "
            "`.npc aiinfo`, `.gps`, `.quest status`), the clock windows, a named `.aoedamage` after 40-60 s of a fight, the banner's guard (one `.aoedamage 5000 25` at each "
            "new 8398, inside the channel's 10 s: a channel the lead's stand did not prevent would end the event; its count is recorded), and one `.aoedamage 5000 45` from the "
            "banner at u + 173 s for the Foulwealds left after the replacements' end (none may be on the lead at the basket's Opening cast). After the use the lead stays by the "
            "banner (2238, -1548), where the Foulwealds' walks end, and fights each that comes to him to u + 171 s. The accept, the use of the banner, the fights, the click on the basket "
            "and the loot are a player's. The Setup includes the accept (a control step). Deviations: a window that opens before its mark opens at the step's start; the loot is "
            "one click and the loot window (no walk: the basket stands where Murgut fell, within reach of the lead); the Murgut step's premise is the banner still standing at m + 1. "
            "KNOWN FAILS: " + ROWS_FAIL + " FW1, FW7, FW9 and FW10 are the same rows on both worlds. C++ worlds: every judged step is expected green. About 9 min (the event's "
            "480 s). RERUN: the banner's cooldown is unread (SHEET 7.4); wait 10 min between any two Foulweald runs on one world, this card or av-foulweald-banner. "
            "Not covered: FW3, FW4 and FW6 (in av-foulweald-banner), FW12, FW14."])


# ---------------------------------------------------------------------------------------------------------------------------------------- render
def lt(s, lead):
    return re.sub(r"\bOne\b", lead, s) if lead != "One" else s


def render(c):
    lead = c.lead
    L = []
    L.append("# GENERATED by test-cases/Ashenvale/av_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Ashenvale/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# " + c.lead_line)
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the click on the brazier and the basket, the item use and the loot where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place, the clears) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.gobject info`, `.gobject near`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", hdr_world(c.lead_line, "")):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", lt(h, lead)):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr("clear" if c.trash.startswith("cleared") else "n/a"))
    L.append('trash_why = %s' % jstr(lt(c.trash_why, lead)))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "av"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Ashenvale"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-ashenvale/",')
    L.append("]")
    L.append('dungeon = "Ashenvale"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-ashenvale/", "rows:20261114200000", "rows:20261115090000", "rows:20261117030000", "rows:20261117190000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-ashenvale"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % lead)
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
        L.append("card_text = %s" % jstr(lt(st.text, lead)))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
        L.append("actions = [")
        for (d, cm) in st.actions:
            line = "  %s," % tv(d)
            if cm:
                line += "   # " + lt(cm, lead)
            L.append(line)
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
                d = dict(d)
                if "quote" in d:
                    d["quote"] = lt(d["quote"], lead)
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.trash, self.trash_why, self.expect_fail, self.setup = setup_why, trash, trash_why, expect_fail, setup
        self.lead, self.lead_line, self.header = lead, lead_line, header
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header))


def main():
    card_feero_lost()
    card_feero()
    card_vorsha_lost()
    card_vorsha()
    card_ruul()
    card_torek()
    card_foulweald_banner()
    card_foulweald()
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
