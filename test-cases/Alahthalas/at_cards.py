import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Alahthalas/at_cards.py"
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


AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"

GM_OFF = [say(".gm off", "One is a player again: the accepts, the walk, the uses, the gossips, the fights, the loot and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    return A({"click": guid}, c)


def step_marks(names):
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The lead selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the lead himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2), mark(mk + "e")]


def status_read(tag, qid, what):
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]



def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def near_click(name, click_target, click_c, what=""):
    """The player's way to a click on a unit: selected, followed into the client's 9.9 yd and on for 2 s more (five ticks inside 9.9 yd), so he is within
    the 5.56 yd the client's quest-giver cursor needs, then the click."""
    return pick_unit(name) + [
        lua("trtNc = 0 return 'ts near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s" % (name, what)),
        A({"click": click_target}, click_c), w(1)]



def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def P_FLAG(text, tag, quote):
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


# ==== Alah'thalas pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "at_floor.tsv"), "test-cases/Alahthalas/at_cards.py", check=CHECK_ONLY)

LEAD = "One"
Q_SW, QT_SW = 40382, "Sacred Waters of Eldre'thalas"
Q_FS = 40377
VESTIA, VESTIA_G = "Vestia Moonspear", 51257  # 7878 at Feathermoon (`.go creature`)
BOWL_E, STONE_E = 2010815, 2010883
OGRE, OGRE_E = "Furious Ogre", 60430
TUW, TUW_E = "Tu'whak", 60431
GUARD, G1_E, G2_E = "Felstone Guardian", 60426, 60427
DRA, DRA_E = "Dra'lox Felstar", 60425
HELP_E = 60429
HORN = 60148
BOWL_AT = (-4502.5, 1261.0)  # 4.7 yd south-east of the bowl (-4506.33, 1263.66), 19 yd from the nearer bonfire trap
STONE_AT = (3532.5, -1570.5)  # 3.9 yd west of the stone (3536.35, -1570.49)
FB_BOWL = FLOOR.go(1, BOWL_AT[0], BOWL_AT[1], 128.0, "4.7 yd south-east of the Bowl of Sacred Water, on its flat ground")
FB_STONE = FLOOR.go(1, STONE_AT[0], STONE_AT[1], 170.4, "3.9 yd west of the Corrupted Felstone, on open ground")

TXT = {  # the monster-say record: a plain stem of each module line (benilla's client: unverified, the full line is recorded)
    "tis": "This is it, keep me safe",
    "moth": "Mother moon, I call upon you",
    "bless": "Bless us with the light of the moon",
    "tuw": "Tu'whak smack tiny people",
    "done": "It is done",
    "get": "Get away from that Felstone",
    "stand": "You do not stand alone",
    "warn": "We will warn the Sentinels",
    "no": "NO! Thousands of years",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


LUA_AT = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtDie = {} trtDieN = 0 trtAE = 0 trtBusy = nil "
    # the record: monster says and yells (the time of the first hearing, the count, the speaker, the full line), the `.gps` parse, the "X dies." lines,
    # One's own blows (a hit or a miss), the Arcane Explosion lines of the combat log, and the busy notification's text if any client event carries it
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'UI_ERROR_MESSAGE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', 'CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE', "
    "'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE', 'CHAT_MSG_SPELL_CREATURE_VS_PARTY_DAMAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() local s = tostring(arg1) if string.find(s, 'Event in progress', 1, true) then trtBusy = s end "
    "if event == 'CHAT_MSG_SYSTEM' or event == 'UI_ERROR_MESSAGE' then "
    "local _, _, x, y, z = string.find(s, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local _, _, nm = string.find(s, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "elseif string.find(event, 'SPELL_CREATURE', 1, true) then if string.find(s, 'Arcane Explosion', 1, true) then trtAE = trtAE + 1 end "
    "else for k, p in pairs(trtPat) do if string.find(s, p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) trtTxt[k] = s end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtDie = {} trtDieN = 0 trtAE = 0 return 'watch' end "
    # a line's first hearing against a clock stamp: 'at say<k>=ok|off|none dt=<s>' (a record of the speaker and the line follows in trtsaytxt)
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'at say' .. k .. '=none' end if not b then return 'at say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'at say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'at say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtsaytxt(k) return 'at txt' .. k .. '=' .. tostring(trtSpk[k]) .. ': ' .. tostring(trtTxt[k]) end "
    "function trtyes(k) return 'at said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') .. ' n=' .. tostring(trtCnt[k] or 0) end "
    # the quest log's state of the quest by its title
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'at q=complete' elseif d == -1 then return 'at q=failed' end return 'at q=open' end end return 'at q=absent' end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'at dlg=' .. tostring(t) end "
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
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'at loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'at loot=' .. n end "
    # the gossip as One sees it: 'at opt<t> n=<options> [<first option>] text=<the frame's text>'; no frame is n=0 (GetGossipOptions gives two values per option)
    "function trtopt(t) local n = 0 local s = '' if GossipFrame and GossipFrame:IsShown() then local a = { GetGossipOptions() } "
    "n = table.getn(a) / 2 s = tostring(a[1]) end local tx = '' if GetGossipText then tx = tostring(GetGossipText()) end "
    "return 'at opt' .. t .. ' n=' .. n .. ' [' .. s .. '] text=' .. tx end "
    # one tick of a fight: a living enemy of the names within 28 yd (the client's range 4) is the target (picked by the full name); the swing starts only
    # once the target has stood within 9.9 yd for three ticks in a row (a foe that is still running in is not swung at: the runner refuses a swing from beyond
    # melee reach) and again while no blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow `.aoedamage 20000 30` (the player's
    # valid targets only) after `aoe` seconds of the fight, at most once in 5 s, counted in trtAoeN
    "function trtfa(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil trtInN = 0 for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end if not ok() then return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 30', 'SAY') end "
    "if CheckInteractDistance('target', 3) then trtInN = (trtInN or 0) + 1 else trtInN = 0 end "
    "if trtInN >= 3 and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end "
    "return false end "
    # one health read of Dra'lox (the target): true at the first read below `th` of his health; every read is recorded (trtHs, in percent), and a read from at
    # least 75 % to at most 50 % is a jump over his helpers' window (trtJump)
    "function trthp(th) if UnitName('target') ~= \"Dra'lox Felstar\" then TargetByName(\"Dra'lox Felstar\", true) return false end "
    "local h, m = UnitHealth('target'), UnitHealthMax('target') if not m or m <= 0 then return false end local f = h / m "
    "trtHs = (trtHs or '') .. string.format('%d ', f * 100 + 0.5) if trtHp and trtHp >= 0.75 and f <= 0.5 then trtJump = true end trtHp = f "
    "return f < th end "
    "trtInN = 0 trtAoeN = 0 trtSwN = 0 return 'at helpers'")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-alahthalas loaded) and on a rows world (rows run: i3 / w1, the module not loaded: the rows package of SHEET 8.2 R1, updates 20261118060000 and 20261118060100, plays the bowl and the Corrupted Felstone). The world picks the mode; the card neither cleans nor switches it. Quote keys: al = modules/mod-zone-alahthalas/src/alahthalas.cpp at fork/1181dev 639ae9371 (the SHEET's ref, before the module fixes), alf = the same file with the module fixes (fork/1181dev 2f6495ddd), go = src/game/Objects/"
    "GameObject.cpp, gn = src/game/Maps/GridNotifiers.h, w0510 / w0508 / rel / lt0511 = the dated world updates of 2026-05, qt = sql/base/tw_world_quest_template.sql; "
    "the rows of SHEET 1 (W, SV, FS) are cited in the quotes. Setup is the shortest legal way to the subject (the hop, god mode, the premises); the accept, the clicks, "
    "the gossips, the fights, the loot and the turn-in are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise), "
    "the client's quest log beside it. The speakers' lines as benilla shows them are unverified until a first run, so the monster-say record matches a plain stem of "
    "each text and records the whole line. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops "
    "it at the next visibility pass, `go:1278-1284`); the dialogs, the clicks and the fights are played with GM off. Every window hangs on a mark set inside its own step "
    "and ends inside it, so the steps whose windows hang on one mark are one step here; a chat forbid has a `.gps` reply inside its window; where the lead polls a death "
    "or a health read, a wire window starts at the mark of the poll before it, because the poll's mark can be set after the wire line it waits for. Do not run between "
    "02:00 and 03:00: event 152 makes map-0 console errors. The fights: a swing starts only once the foe has stood within 9.9 yd for three ticks (none while it still runs "
    "in), and again while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named where it stands and its count is recorded; deaths are the combat log's "
    "\"X dies.\" lines only. No KNOWN FAILS: the rows package of SHEET 8.2 R1 (updates 20261118060000 and 20261118060100) is applied on i3 and w1, so D1 (the bowl) and D2 (the stone) are judged there like on the C++ worlds; a (R1) in a quote names the rows that close it. Open, never accepted: D3 (\"Event in progress!\" has no rows "
    "form: DECISIONS 3, a core change; the card only records a second select), D5 and D6 (whom a summon attacks and who hears Dra'lox's first line: equal for a solo "
    "player; the fixed module attacks the starter and says the line to all in range, `alf:232`, `alf:272-273`, and the rows copy it). The module fixes of SHEET 8.2 have landed (fork/1181dev e0f5eebe3 and b1d33f9a4, live on i1 / i2 / w2 from build 2f6495dd): the group credit inside the reward distance (item 2, DECISIONS 4), the bowl's 110 s controller (item 1, DECISIONS 5), the Felstone's timed waves, its reset when no player with the quest is near and its \"below 75 %\" once (items 3 and 4, DECISIONS 7). The cards judge the FIXED module, which the rows copy; a C++ world that still runs the old module goes red on the windows those fixes change. The reward shows (40379, 40383, 40384) are dead content and have no card (DECISIONS 1). "
    "the gossips' frame text, page 100304, is the core's fallback \"Greetings $N\" on both modes (on rows a row equal to it, update 20261118060100): it is recorded and nothing is read from it. No old card covers this module. `depends` holds the module, the runner and the two rows updates of R1.")
SETUP_WHY = "the fixed cost of a run: the hop to the subject, god mode and the premises"
CLS_DRA = ("npc_dralox_felstarAI", ["CreatureEventAI"])


def names_lua(names):
    return "{ " + ", ".join("'%s'" % esc(n) for n in names) + " }"


LIVE = "if not trtLive then return true end "  # the Felstone's waits return at once when the stone offered no option (no event to wait on)


def fa(names, aoe=None):
    return "trtfa(%s, %s)" % (names_lua(names), "nil" if aoe is None else str(aoe))


def aiinfo_plain(tag, what):
    """The AI class read, the reply NOT waited for (a rows world may have no such creature: a wait_for would stop the run)."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what), w(3), mark(tag + "e")]


def setup_common(extra_before_hop, hop, what, quests=()):
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_AT, "the card's Lua helpers: the monster-say record, the quest dialogs, the gossip and fight ticks"),
            lua("return trtwatch()", "the record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card (the bonfire traps and the elite satyr)"), w(1)]
    acts += extra_before_hop
    acts += [say(hop, "FALLBACK, setup: the one hop to %s" % what), w(8)]
    acts += list(GM_OFF) + [w(2), mark("gm2")]
    return acts


def p_dra(tag):
    """The premise that Dra'lox is there, read inside the step that needs him (a window never leaves its own step)."""
    acts = [lua("TargetByName(\"%s\", true) return 'at pdra picked'" % DRA, "the premise: Dra'lox picked by name"), w(0.7)] +         lread(tag, "return 'at pdra=' .. ((UnitExists('target') and UnitName('target') == \"%s\" and UnitHealth('target') > 0) and 'yes' or 'no')" % DRA,
              "the premise: the pick is a living Dra'lox")
    chk = E("at pdra=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
            quote="Dra'lox is there to be picked at the start of the step; otherwise there is no Dra'lox to fight")
    return acts, chk


def window_cmt(text):
    return text


# ---------------------------------------------------------------------------------------------------------------------------------------- the bowl
def card_sacred_water():
    # Setup
    acts = setup_common([], ".go creature %d" % VESTIA_G, "Vestia Moonspear at Feathermoon (guid %d, no game_tele names her)" % VESTIA_G)
    acts += [mark("ai", "the `lab = false` proof: the chat from here to the step's end holds no test knob line (no knob boss stands in Feralas, so no `.npc aiinfo` is "
                        "said; the form of the Crescent Grove, Deadmines and Frostmane cards)"), w(1)]
    chk = [FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Vestia Moonspear at Feathermoon", acts, chk, control=True)

    # Accept (SV22)
    acts = [lua("return trtwatch()", "the record is armed afresh at the accept")]
    acts += near_click(VESTIA, VESTIA_G, "the player's click on Vestia opens her dialog (she gives 40382, `rel:2324`)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') return r == 'accepted'" % esc(QT_SW), every=2, mx=10, mk="acc",
                   c="the player presses Accept on 40382 \"Sacred Waters of Eldre'thalas\" (FALLBACK `.quest add 40382` below, recorded: a red of the step)"), w(1)]
    acts += status_read("qa", Q_SW, "SV22: the quest as the server holds it after the accept, before any FALLBACK (INCOMPLETE)")
    acts += [SELF, w(0.5), say(".quest add %d" % Q_SW, "FALLBACK, named: only so the later steps can run if the accept failed (the read above is already red then; "
                                                    "`.quest add` of a quest already held is refused; recorded)"),
             w(1), NO_TARGET, w(0.5), mark("ae")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_SW, "chat", after="qa", before="qae", mn=1,
             quote="SV22: the accept at Vestia 7878 gives 40382 (`rel:2324`, rows on both modes): `.quest status`, read before the FALLBACK `.quest add`, says "
                   "\"[INCOMPLETE]\"; the dialog's title is recorded")]
    s_acc = Step("Accept", "One accepts 40382 through Vestia's dialog (SV22)", acts, chk, timeout=120)

    # Bowl: the hop
    acts = [say(".gm on", "FALLBACK: the hop to the bowl"), w(1),
            say(FB_BOWL, "FALLBACK: the hop, 4.7 yd south-east of the bowl, 19 yd from the nearer bonfire trap and out of the Gordok Enforcers' pull (SHEET 7.1)"), w(8)]
    acts += list(GM_OFF) + [w(2), mark("bg")]
    acts += gps_probe("sg") + [mark("su")]
    chk = [F("seen %d " % 60666, "wire", any_=["seen %d " % OGRE_E, "seen %d " % TUW_E], after="s2", before="su", premise=True,
             quote="nothing of the event stands at the bowl before the use (no Vestia 60666, no ogre, no Tu'whak: an earlier run's event is over, at most one per 180 s); "
                   "otherwise the card cannot be judged; the window opens at the step's start, since the hop streams what stands there before `.gm off`; a `.gps` reply is inside it")]
    s_bowl = Step("Bowl", "One stands 4.7 yd south-east of the bowl: nothing of the event is there yet", acts, chk, timeout=120)

    # Event: Use, Select, Again, Waves, Blast, Done, End -- every window hangs on c (the click) or s (the select)
    acts = status_read("qp", Q_SW, "the premise: 40382 is open on the server before the event")
    acts += [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtSwN = 0 trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtAE = 0 trtFg0 = nil trtFB = nil trtFBn = nil "
                "return 'at event armed'", "the counts of the event start afresh"),
            mark("c"), A({"click": {"object_entry": BOWL_E}}, "One right-clicks the Bowl of Sacred Water (a questgiver GO with the module's hook, `al:21-35`); c is the click"), w(1.5)]
    acts += lread("og", "return trtopt('0')", "SV1 / SV23: the gossip as One sees it: its options, the first option's text and the frame's text (page 100304, the fallback text: recorded)")
    acts += [mark("s"), lua("trtS = GetTime() SelectGossipOption(1) return 'at select'", "One selects the option; s is the select, trtS its clock"), w(0.5),
             lua("CloseGossip() return 'at closed'", "the dialog is closed if it is still open (cleanup, not judged)")]
    acts += [hold_until("trtS", 8, c="One stands by the bowl to s+8: Vestia walks to it at 5 s, the first ogre comes at 15 s")]
    acts += [A({"click": {"object_entry": BOWL_E}}, "SV2: at s+8 One right-clicks the bowl again while the controller lives"), w(1.5)]
    acts += lread("ag", "return trtopt('1')", "SV2: the gossip frame after the second click: no option")
    acts += [lua("CloseGossip() return 'at closed'", "any frame is closed"), w(0.5)]
    acts += [hold_until("trtS", 15, c="One waits to s+15: the first ogre comes")]
    acts += [A({"melee": True}, "One holds melee with the ogres as a player does (a long wait in a fight)"),
             until(fa([OGRE, TUW]) + " if GetTime() - trtS >= 86 and not trtFB then trtFB = true trtFBn = (trtDie['%s'] or 0) + (trtDie['%s'] or 0) "
                   "if trtFBn < 4 then trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end end return GetTime() - trtS >= 89"
                   % (esc(OGRE), esc(TUW)), every=0.5, mx=240,
                   c="One defends and kills each foe: the full names picked, no swing while a foe still runs in, the swing again after 4 s with no blow read; at s+86 any foe "
                     "still alive gets the FALLBACK `.aoedamage` (count recorded: SV15 records that it does not change the credit)"),
             A({"melee": False}, "One lets the melee go"),
             walk(BOWL_AT[0], BOWL_AT[1], "One walks back to his spot by the bowl (the fight may have moved him): the clicks below are in reach, and he is within 30 yd of "
                                         "Vestia for SV13")]
    acts += [hold_until("trtS", 94, c="One stands by the bowl to s+94")]
    acts += status_read("qi", Q_SW, "SV14: the quest as the server holds it at about s+95 (INCOMPLETE: the credit is not early)")
    acts += [A({"click": {"object_entry": BOWL_E}}, "SV2 (no stacking): at about s+97, the waves over and the credit not yet made, One right-clicks the bowl again"), w(1.5)]
    acts += lread("sk", "local r = trtopt('k') if GetTime() - trtS > 102 then return 'at stk=late ' .. r end return 'at stk=in ' .. r",
                  "SV2 / SV5 (no stacking): the gossip after a click between s+60 and the credit; the read is stamped late after s+102 (the credit at 103 s)")
    acts += [lua("CloseGossip() return 'at closed'", "any frame is closed (nothing is selected: a second event is never started)"), w(0.5)]
    acts += [hold_until("trtS", 103.9, c="One stands by the bowl to s+103.9: the blast at 100 s, the credit and the line at 103 s"),
             mark("kn"), A({"shot": "kn"}, "SV13: a shot at s+104: Vestia kneels (no wire read, recorded)")]
    acts += [hold_until("trtS", 105)]
    acts += status_read("qc", Q_SW, "SV14: the quest as the server holds it at about s+105 (COMPLETE)")
    acts += lread("tl", "return trtsayat('tis', trtS, 12, 15) .. ' ' .. trtsayat('moth', trtS, 30, 33) .. ' ' .. trtsayat('bless', trtS, 45, 48) .. ' ' .. "
                        "trtsayat('tuw', trtS, 59, 62) .. ' ' .. trtsayat('done', trtS, 102, 106)",
                  "SV8 / SV10 / SV11 / SV13: the monster-say record: each line within its window from the select")
    acts += lread("rc", "return 'at rec aoe=' .. tostring(trtAoeN or 0) .. ' fbAlive=' .. tostring(trtFBn) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. "
                        "tostring(trtDieN or 0) .. ' arcane=' .. tostring(trtAE or 0) .. ' ' .. trtsaytxt('tis') .. ' | ' .. trtsaytxt('moth') .. ' | ' .. trtsaytxt('bless') "
                        ".. ' | ' .. trtsaytxt('tuw') .. ' | ' .. trtsaytxt('done')",
                  "a record, not judged: the FALLBACK blows, the swings, the deaths, the damage lines of Arcane Explosion, each line as One heard it with its speaker "
                  "(SV15: a FALLBACK kill does not change the credit; SV12: any damage the blast deals)")
    acts += [hold_until("trtS", 114, c="One stands by the bowl to s+114: the controller's 110 s are over (the record of its despawn)"),
             A({"click": {"object_entry": BOWL_E}}, "SV3: at s+114 One right-clicks the bowl after the credit and after the controller"), w(1.5)]
    acts += lread("eg", "return trtopt('3')", "SV3: the gossip frame after the credit: no option")
    acts += [lua("CloseGossip() return 'at closed'", "any frame is closed"), w(0.5), mark("z")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_SW, "chat", after="qp", before="qpe", mn=1, premise=True,
             quote="40382 is incomplete before the event (the Accept step took it); otherwise the event cannot be judged")]
    chk += [F("seen 60666 ", "wire", any_=["seen %d " % OGRE_E, "seen %d " % TUW_E], after="c", before="s",
              quote="SV5 / SV6: nothing of the event is seen from the click to the select (the controller, Vestia, the ogres and Tu'whak come with the select)"),
            E("at opt0 n=1", "lua", after="og", before="oge", mn=1,
              quote="SV1: with 40382 incomplete and no living controller, the bowl offers one option (\"Use Bowl of Sacred Water.\", `al:21-35`) in c+0 .. c+3; the option's text "
                    "and the frame's text are recorded (SV23: page 100304, the fallback text); D1 (R1)"),
            E("seen 10 ", "wire", after="s", within=2, mn=0, mx=9,
              quote="SV5, recorded: the select summons the controller 10 at the bowl (`al:46`): wire `seen 10 ` in s+0 .. s+2; an invisible unit whose create may never reach "
                    "the client (SHEET 7.9), so it is recorded, not judged: the lock it makes is judged by SV2 (the clicks at s+8 and s+97); D1 (R1)"),
            E("seen 60666 ", "wire", after="s", within=2, mn=1,
              quote="SV6: and Vestia 60666 at (-4496.34, 1281.63) for 180 s (`al:48-52`): wire `seen 60666 ` in s+0 .. s+2; D1 (R1)"),
            E("move 60666 walk to ", "wire", any_=["move 60666 ?walk to ", "move 60666 run to ", "move 60666 ?run to "], after="s+4", within=4, mn=1,
              quote="SV7: at 5 s she walks to the bowl (`al:54-60`, ending at (-4505.66, 1265.37)): a wire move of 60666 in s+4 .. s+8 (any of the wire's move words: benilla's "
                    "form is unverified); the end point is recorded in the line, not matched; D1 (R1)"),
            E(" 23017 by 60666 ", "wire", after="s+12", within=3, mn=1,
              quote="SV8: at 13 s Arcane Channeling 23017 on herself (`al:62-68`): the cast record in s+12 .. s+15 (` 23017 by 60666 `: a `start` or a `spell` line, the wire's "
                    "form is unverified); her line \"This is it\" is the monster-say record below; D1 (R1)"),
            E("at opt1 n=0", "lua", after="ag", before="age", mn=1,
              quote="SV2: a click at s+8, the controller alive: the bowl offers no option (no frame, or a frame with none), `al:28`; D1 (R1)"),
            E("seen %d " % OGRE_E, "wire", after="s+14", within=3, mn=1,
              quote="SV9: at 15 s the first Furious Ogre at Vestia's summon point (`al:70-92`): wire `seen 60430 ` in s+14 .. s+17; D1 (R1)"),
            E("seen %d " % OGRE_E, "wire", after="s+29", within=3, mn=1, quote="SV9: at 30 s the second ogre: `seen 60430 ` in s+29 .. s+32; D1 (R1)"),
            E("seen %d " % OGRE_E, "wire", after="s+44", within=3, mn=1, quote="SV9: at 45 s the third ogre: `seen 60430 ` in s+44 .. s+47; D1 (R1)"),
            E("attack start by %d on " % OGRE_E, "wire", after="s+14", within=6, mn=1,
              quote="SV9: the first ogre attacks the nearest hostile player, One alone (`al:70-92`; D5: whom a rows summon attacks): `attack start by 60430 on ` in s+14 .. s+20"),
            E("attack start by %d on " % OGRE_E, "wire", after="s+29", within=6, mn=1, quote="SV9: the second ogre attacks One: in s+29 .. s+35"),
            E("attack start by %d on " % OGRE_E, "wire", after="s+44", within=6, mn=1, quote="SV9: the third ogre attacks One: in s+44 .. s+50"),
            E(" 23017 by 60666 ", "wire", after="s+30", within=3, mn=1,
              quote="SV10: at 31 s the channel again (`al:82-86`): the cast record in s+30 .. s+33"),
            E(" 23017 by 60666 ", "wire", after="s+45", within=3, mn=1,
              quote="SV10: and at 46 s (`al:93-99`): the cast record in s+45 .. s+48; the two lines are the monster-say record below"),
            E("seen %d " % TUW_E, "wire", after="s+59", within=3, mn=1,
              quote="SV11: at 60 s Tu'whak (`al:101-109`): wire `seen 60431 ` in s+59 .. s+62; his yell is the monster-say record below; D1 (R1)"),
            E("melee by %d on player " % TUW_E, "wire", any_=["attack start by %d on " % TUW_E], after="s+59", within=6, mn=1,
              quote="SV11: Tu'whak attacks One: his first swing on One, `melee by 60431 on player ` (or an `attack start by 60431 on `) in s+59 .. s+65; D5. Tu'whak "
                    "takes One as his victim before One's client holds him (his create already carries `target 60431 -> player`), and the server sends the "
                    "attack-start only to the clients that already see him, so it never reaches One on either mode (i1-20261115-111349, i3-20261115-111248: no "
                    "such line, his first swing at s+62); the swing is the attack as a player meets it"),
            E("gone 10 ", "wire", after="s+109", within=4.5, mn=0, mx=9,
              quote="SV5, recorded: the controller despawns after its 110 s (the module fix of SHEET 8.2 item 1, DECISIONS 5; the old module despawned it at 60 s, `al:46`): "
                    "wire `gone 10 ` in s+109 .. s+113.5; recorded as its `seen` is (SHEET 7.9); D1 (R1)"),
            E("Furious Ogre dies.", "combat", after="s", within=99, mn=3,
              quote="SV9: the three ogres die by s+99 (One's blows, the FALLBACK `.aoedamage` of s+86 counted in the record): three \"Furious Ogre dies.\" lines; D1 (R1)"),
            E("Tu'whak dies.", "combat", after="s", within=99, mn=1, quote="SV11: and Tu'whak dies by s+99: one \"Tu'whak dies.\" line; D1 (R1)"),
            E("Quest ID: %d - [INCOMPLETE]" % Q_SW, "chat", after="qi", before="qie", mn=1,
              quote="SV14: the credit is not early: `.quest status 40382` at about s+95 says \"[INCOMPLETE]\"; D1 (R1: the quest can never be completed)"),
            E(" 1449 by 60666 ", "wire", after="s+99", within=3, mn=1,
              quote="SV12: at 100 s Arcane Explosion 1449 on herself (`al:110-113`): the cast record in s+99 .. s+102; any damage it deals is recorded (arcane count above); D1 (R1)"),
            E("at saytis=ok", "lua", after="tl", before="tle", mn=1,
              quote="SV8: Vestia says \"This is it, keep me safe!\" (`al:62-68`, benilla, unverified) in s+12 .. s+15: the monster-say record, with its speaker; D1 (R1)"),
            E("at saymoth=ok", "lua", after="tl", before="tle", mn=1,
              quote="SV10: at 31 s \"Mother moon, I call upon you ...\" (`al:82-86`) in s+30 .. s+33; D1 (R1)"),
            E("at saybless=ok", "lua", after="tl", before="tle", mn=1,
              quote="SV10: at 46 s \"Bless us with the light of the moon ...\" (`al:93-99`) in s+45 .. s+48; D1 (R1)"),
            E("at saytuw=ok", "lua", after="tl", before="tle", mn=1,
              quote="SV11: Tu'whak yells \"Tu'whak smack tiny people! ...\" (`al:101-109`) in s+59 .. s+62; D1 (R1)"),
            E("at saydone=ok", "lua", after="tl", before="tle", mn=1,
              quote="SV13: at 103 s, One within 30 yd of her, Vestia says \"It is done. ...\" (`al:116-121`) in s+102 .. s+106; D1 (R1)"),
            EYES("kn", "SV13: at s+104 Vestia kneels (`al:116-121`): a shot, recorded (no client call reads a kneel)"),
            E("Quest ID: %d - [COMPLETE]" % Q_SW, "chat", after="s+104", within=4.5, mn=1,
              quote="SV14: at 103 s the credit 60318 completes 40382 (`al:122-125`): `.quest status` at about s+105 says \"[COMPLETE]\" in s+104 .. s+108; D1: the quest can never be "
                    "completed on rows (R1)"),
            E("at stk=in at optk n=0", "lua", after="sk", before="ske", mn=1,
              quote="SV2 / SV5, no stacking: a click at about s+97, the waves over and the credit not made, offers no option, read before s+102 (the module fix of SHEET 8.2 item 1, DECISIONS 5: the controller lives 110 s; the old module let it go at 60 s and offered a second event here); D1 (R1)"),
            E("at opt3 n=0", "lua", after="eg", before="ege", mn=1,
              quote="SV3: after the credit (40382 is not incomplete) a click at s+114, the controller gone, offers no option (`al:28`); D1 (R1)")]
    s_event = Step("Event", "One clicks the bowl and selects the option: the controller and Vestia, her walk, three ogres and Tu'whak, the lines, the blast, the credit at 103 s "
                            "(SV1-SV3, SV5-SV14; SV15, SV23 recorded)", acts, chk, timeout=330)

    # Turn-in (SV22)
    acts = [say(".gm on", "FALLBACK: the hop back to Vestia"), w(1), say(".go creature %d" % VESTIA_G, "FALLBACK: the hop back to Vestia at Feathermoon (the ride is 2090 yd)"), w(8)]
    acts += status_read("qp2", Q_SW, "the premise: 40382 is complete on the server before the turn-in")
    acts += list(GM_OFF) + [w(2)]
    acts += near_click(VESTIA, VESTIA_G, "the player's click on Vestia opens her dialog (40382 is complete and she is its ender, `rel:8487`)")
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += [until("local r = trtturnin('%s') return r == 'reward'" % esc(QT_SW), every=2, mx=12, mk="r",
                   c="the player works the dialog of 40382 to the reward and takes the first choice if there is one"), w(2)]
    acts += status_read("ts", Q_SW, "SV22: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_SW, "chat", after="qp2", before="qp2e", mn=1, premise=True,
             quote="40382 is complete before the turn-in (SV14); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_SW, "chat", after="ts", before="tse", mn=1,
             quote="SV22: Vestia 7878 ends 40382 (`rel:8487`, rows on both modes): the turn-in is taken and the server holds the quest as rewarded; equal on both once SV14 holds")]
    s_turn = Step("Turn-in", "One turns 40382 in at Vestia: the server holds it as rewarded (SV22)", acts, chk, timeout=120)

    steps = finish(setup, [s_acc, s_bowl, s_event, s_turn])
    assert [s.name for s in steps[1:]] == ["Accept", "Bowl", "Event", "Turn-in"]
    add("at-sacred-water", "Sacred-Waters",
        "Alah'thalas: the Bowl of Sacred Water -- the option, the controller and Vestia, three ogres and Tu'whak, the lines, the blast, the credit at 103 s, the turn-in "
        "(SV1-SV3, SV5-SV14, SV22)",
        steps, 260, SETUP_WHY, "n/a",
        "no hostile stands within 60 yd of the bowl (the Gordok Enforcers stand 66-81 yd away, the spot is 19 yd from the nearer bonfire trap and past the pull of every spawn); "
        "the ogres and Tu'whak are the subject",
        {}, [
            "Lead faction: One (Alliance): 40382 is races 589 (Alliance only) and Vestia is Darnassian; a Horde lead could not accept it. Measures SV1-SV3, SV5-SV14, SV22 "
            "(SHEET 5: Setup, Accept, Bowl, Use, Select, Again, Waves, Blast, Done, End, Turn-in; the bowl 2010815, Vestia 7878 at guid 51257, the quest 40382); SV15 and SV23 are recorded. "
            "Bowl, Use, Select, Again, Waves, Blast, Done and End: the forbid before the select is in Bowl (from the step's start, the hop included, to the hop's end) and again from the click to the select; "
            "Use to End are one step (Event) because every window hangs on the click mark c or the select mark s. `[setup]`: `quests_rewarded = [40381]`, "
            "`quests_absent = [40382]`. FALLBACKs: the hops, god mode, the reads (`.quest status`), `.quest add 40382` after the judged read of the accept, and `.aoedamage` at s+86 "
            "for any foe still alive (count recorded; SV15). The accept, the clicks, the gossip select, the fights and the turn-in are a player's, GM off, 2 s after `.gm off`. "
            "The mode is the run's world (SHEET 1.3: this card has no creature of the module to read; the `lab = false` proof is the mark `ai` in the Setup). The spot is 4.7 yd south-east of the bowl; SV9 reads each ogre's attack "
            "start by the wire. The windows are the SHEET's, with the half-second margins the clocks need; Vestia's walk and casts (SV7, SV8, SV10, SV12) match any of the wire's move words and a `start` or a `spell` line, "
            "since benilla's form is unverified; the controller's `seen 10` / `gone 10` (SV5) are recorded, since an invisible unit may never reach the client (SHEET 7.9). A kill is a "
            "\"X dies.\" line; One swings only after a foe has stood within 9.9 yd for three ticks. No KNOWN FAILS: the rows of R1 (updates 20261118060000 and "
            "20261118060100) are applied on i3 / w1, so SV1-SV14 and the turn-in are judged on both modes; SV2 and SV3 (no option) are judged for the C++ reason there too. "
            "The card judges the FIXED module (fork/1181dev e0f5eebe3, live on i1 / i2 / w2 from build 2f6495dd): the 110 s controller (item 1, DECISIONS 5): the click at "
            "about s+97 must offer no second event and `gone 10` is recorded at s+109 .. s+113.5; the old module offered one there (the controller gone at 60 s). The group credit inside the reward distance (item 2, DECISIONS 4) changes nothing for One alone (the group "
            "form credits a lone player at any distance); SV16 stays a U row, no group card (DECISIONS 9). About 4 min. RERUN: at most once per 180 s per world (Vestia 60666 and "
            "the controller must be gone); `quests_absent = [40382]` takes the quest back. Not covered: SV4, SV16-SV21 (E / U rows), the reward shows (dead content).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the stone
def card_felstone():
    # Setup
    acts = setup_common([SELF, w(0.5), say(".quest add %d" % Q_FS, "FALLBACK, setup: 40377 is in the log (the quest has no giver, FS16; the accept is not the subject)"), w(1),
                         NO_TARGET, w(0.5)], FB_STONE, "3.9 yd west of the Corrupted Felstone (no game_tele names the place)")
    acts += status_read("qs", Q_FS, "the quest premise: 40377 is open on the server")
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_FS, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="40377 is open (added by the Setup); otherwise the card cannot be judged"),
           F("seen %d " % G1_E, "wire", any_=["seen %d " % G2_E, "seen %d " % DRA_E], after="s0", before="su", premise=True,
             quote="no guardian and no Dra'lox is there before the use (an earlier run's event is over, the stone is free); otherwise the card cannot be judged; the window "
                   "opens at the step's start, since the hop streams what stands there before `.gm off`; a `.gps` reply is inside it"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, 40377, one hop 3.9 yd west of the Corrupted Felstone", acts, chk, control=True)

    # Wave 1: Use, the select, the second select, wave 1, the first death of wave 1 and the start of wave 2
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtSwN = 0 trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtFg0 = nil trtBusy = nil trtLive = nil return 'at wave1 armed'",
                "the counts of the event start afresh"),
            mark("c"), A({"click": {"object_entry": STONE_E}}, "One right-clicks the Corrupted Felstone (a questgiver GO with the module's hook, `al:410-421`); c is the click"), w(1.5)]
    acts += lread("og", "local r = trtopt('0') if string.find(r, ' n=1 ', 1, true) then trtLive = true end return r",
                  "FS1: the gossip as One sees it: its options, the first option's text, the frame's text (page 100304, the fallback text: recorded); an offered option sets the live flag: "
                  "with none every later wait of the card returns at once, its premises then fail and the run stays inside the card's time")
    acts += [mark("f"), lua("trtF = GetTime() SelectGossipOption(1) return 'at select'", "One selects the option; f is the select, trtF its clock"), w(0.5),
             lua("CloseGossip() return 'at closed'", "the dialog is closed if it is still open (cleanup, not judged)"),
             hold_until("trtF", 3, c="One stands by the stone to f+3 while the guardians run in (no swing yet: the click below must stay in reach)"),
             A({"click": {"object_entry": STONE_E}}, "FS3, recorded: at f+3 One clicks the stone again while the event runs"), w(1.5)]
    acts += lread("bg", "return trtopt('b') .. ' busy=' .. tostring(trtBusy)", "FS3, recorded: the gossip after a second click during the event, and whether any client event carried \"Event in progress!\"")
    acts += [lua("if GossipFrame and GossipFrame:IsShown() then SelectGossipOption(1) end return 'at select2'", "FS3, recorded: a second select if the option is offered (the C++ answers with a "
                                                                                                          "notification and leaves the gossip open, `al:431-437`)"), w(1.5),
             lua("return 'at busy=' .. tostring(trtBusy)", "FS3, recorded: the notification text if a client event carried it (SHEET 7.6)"), w(0.5),
             lua("CloseGossip() return 'at closed'", "any frame is closed"),
             A({"melee": True}, "One holds melee with the guardians as a player does")]
    acts += [until("%s%s return (trtDie['%s'] or 0) >= 1" % (LIVE, fa([GUARD], 40), esc(GUARD)), every=0.5, mx=140, mk="k1p",
                   c="One kills the first guardian (FALLBACK `.aoedamage` after 40 s of the fight, count recorded); k1p is the poll that read the first death"),
             until("%s%s return (trtDie['%s'] or 0) >= 2" % (LIVE, fa([GUARD], 40), esc(GUARD)), every=0.25, mx=240, mk="k1",
                   c="and the second: k1 is the poll that read the second \"Felstone Guardian dies.\"; wave 2 starts at it"),
             lua("trtK1 = GetTime() return 'at k1'", "k1's clock")]
    acts += [A({"melee": False}, "One lets the melee go: the probe below selects him, and wave 2 is the next step's fight")] + gps_probe("g1")
    acts += [w(1.2), mark("k1e")]
    chk = [E("at opt0 n=1", "lua", after="og", before="oge", mn=1,
             quote="FS1: with 40377 incomplete the stone offers one option (\"Inspect Felstone.\", `al:410-421`) in c+0 .. c+3; the option's text and the frame's text are recorded; "
                   "D2: rows have no menu, `data3` 0 (R1)"),
           E("seen %d " % G1_E, "wire", after="f", within=2.5, mn=1,
             quote="FS2: the select starts wave 1 (the trigger within 100 yd, `al:300-312`): wire `seen 60426 ` in f+0 .. f+2; D2 (R1)"),
           E("seen %d " % G2_E, "wire", after="f", within=2.5, mn=1, quote="FS2: and `seen 60427 ` in f+0 .. f+2; D2 (R1)"),
           E("attack start by %d on " % G1_E, "wire", after="f", within=4.5, mn=1,
             quote="FS2: the guardian 60426 attacks the user (`al:300-312`, `AttackStart`): `attack start by 60426 on ` in f+0 .. f+4; D2 (R1)"),
           E("attack start by %d on " % G2_E, "wire", after="f", within=4.5, mn=1, quote="FS2: and 60427: `attack start by 60427 on ` in f+0 .. f+4; D2 (R1)"),
           F("Get away from that Felstone", "chat", after="f", before="g1e",
             quote="FS5: no Dra'lox before wave 2 is dead (his first line is said at the start of wave 3, `al:329-346`): the monster-say line is not heard from f to k1+2.5; "
                   "a `.gps` reply is inside the window"),
           F("seen %d " % DRA_E, "wire", after="f", before="k1p", quote="FS5: and no `seen 60425 ` from the select to the first guardian's death"),
           E("seen %d " % G1_E, "wire", any_=["seen %d " % G2_E], after="k1", before="k1e", mn=2, per_unit=True,
             quote="FS4: wave 1 dead (its corpses despawn at death): wave 2 at the swapped points (`al:271-298`, `al:314-328`): two more `seen 60426 / 60427 ` in k1-2 .. k1+3.5 "
                   "(k1 is an until mark, read 2 s early: the poll's mark can come after the wire line); D2 (R1)"),
           E("attack start by %d on " % G1_E, "wire", any_=["attack start by %d on " % G2_E], after="k1", before="k1e", mn=2, per_caster=True,
             quote="FS4: the wave 2 guardians attack One (the starter, `alf:232`; D5): `attack start by 6042x on ` twice by k1+3.5; D2 (R1)"),
           E("Felstone Guardian dies.", "combat", after="f", before="k1e", mn=2, quote="FS4: the two guardians of wave 1 die by One's hand (or the FALLBACK blow, in the record): "
                                                                                      "two \"Felstone Guardian dies.\" lines; D2 (R1)"),
           ]
    s_w1 = Step("Wave 1", "One clicks the Felstone and selects the option: wave 1 comes and attacks, a second select is recorded, One kills both and wave 2 begins (FS1, FS2, FS4; FS3 recorded)",
                acts, chk, timeout=420)

    # Wave 2 (the kills, k2) and Dra'lox's first appearance, W2
    P_W1 = E("at pdie=ok", "lua", after="pw", before="pwe", mn=1, premise=True,
             quote="wave 1 died in the Wave 1 step (two \"Felstone Guardian dies.\" lines read); otherwise there is no event to judge")
    acts = lread("pw", "return 'at pdie=' .. ((trtDie['%s'] or 0) >= 2 and 'ok' or 'no')" % esc(GUARD), "the premise: the two deaths of wave 1 are in the record")
    acts += [lua("trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} return 'at wave2 armed'", "the counts of wave 2 start afresh"),
            A({"melee": True}, "One holds melee with the guardians as a player does"),
            until("%s%s return (trtDie['%s'] or 0) >= 3" % (LIVE, fa([GUARD], 40), esc(GUARD)), every=0.5, mx=140, mk="k2p",
                  c="One kills the first guardian of wave 2 (FALLBACK `.aoedamage` after 40 s of the fight, count recorded); k2p is the poll that read the third death"),
            until("%s%s return (trtDie['%s'] or 0) >= 4" % (LIVE, fa([GUARD], 40), esc(GUARD)), every=0.25, mx=240, mk="k2",
                  c="and the second: k2 is the poll that read the fourth \"Felstone Guardian dies.\"; Dra'lox comes at it"),
            lua("trtK2 = GetTime() return 'at k2'", "k2's clock"), A({"melee": False}, "One lets the melee go"),
            hold_until("trtK2", 4.5, c="One stands while Dra'lox comes (no swing: a blow here would start his health window before the Helpers step reads it)"),
            mark("k2e")]
    acts += lread("kr", "return 'at wave2 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDieN or 0) .. ' ' .. trtsayat('get', trtK2, -1.5, 4.5) .. ' ' .. trtsaytxt('get')",
                  "FS4 / FS5: a record: the FALLBACK blows, the swings, the deaths of wave 2; FS5: Dra'lox's first line within its window from k2, with its speaker")
    acts += pick_unit(DRA, mx=8)
    acts += aiinfo_plain("ai", "the selected Dra'lox")
    acts += [lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), w(0.5), mark("z2")]
    chk = [P_W1,
           E("Felstone Guardian dies.", "combat", after="pwe", before="k2e", mn=2,
             quote="FS4: the two guardians of wave 2 die (four in all with wave 1's, read in the Wave 1 step): two \"Felstone Guardian dies.\" lines; D2 (R1)"),
           E("seen %d " % DRA_E, "wire", after="k2", before="k2e", mn=1,
             quote="FS5: wave 2 dead: Dra'lox is summoned at (3553.80, -1561.09) (`al:329-346`): wire `seen 60425 ` in k2-2 .. k2+4.5 (k2 is an until mark, read 2 s early); D2 (R1)"),
           E("attack start by %d on " % DRA_E, "wire", after="k2", before="k2e", mn=1,
             quote="FS5: and he attacks the starter, One (`alf:272`): `attack start by 60425 on ` by k2+4.5; D2, D5 (R1)"),
           E("at sayget=ok", "lua", after="kr", before="kre", mn=1,
             quote="FS5: his line \"Get away from that Felstone! ...\" (`alf:273`, said to all in range, D6; benilla, unverified) within k2-1.5 .. k2+4.5: the monster-say record; D2 (R1)"),
           ]
    chk += aiinfo_checks("ai", CLS_DRA, "Dra'lox Felstar", "CreatureEventAI from his template's ai_name once the rows package is on; the module's class on the C++ worlds (SHEET 7.8)")
    s_w2 = Step("Wave 2", "One kills wave 2: Dra'lox appears with his line and attacks; his AI class is read (FS4, FS5, W2)", acts, chk, timeout=420)

    # Helpers
    PD_A, P_DRA = p_dra("pd")
    acts = PD_A + [lua("trtHs = '' trtHp = nil trtJump = nil trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtFg0 = nil trtAoeN = 0 trtSwN = 0 return 'at helpers armed'",
                "the reads of the step start afresh"),
            A({"melee": True}, "One holds melee with Dra'lox as a player does (white swings only; no GM damage inside his window)"),
            until(LIVE + fa([DRA]) + " return trthp(0.80)", every=1, mx=90, mk="h80",
                  c="One fights Dra'lox and reads his health each second; h80 is the first read below 80 %: the helpers cannot come before his health is below 75 %, so the window "
                    "starts there (the client's read can lag the server's)"),
            until(LIVE + fa([DRA]) + " return trthp(0.75)", every=1, mx=60, mk="h75", c="and the first read below 75 %"),
            lua("trtH = GetTime() return 'at h75'", "the clock of the first read below 75 %"),
            until(LIVE + fa([DRA]) + " return GetTime() - trtH >= 3.5", every=0.5, mx=30, c="One fights on for the 3 s the helpers have (3.5 s with the poll)"),
            mark("h75e")]
    acts += lread("jr", "return 'at jump=' .. (trtJump and 'yes' or 'no') .. ' hp=' .. tostring(trtHs) .. ' ' .. trtyes('stand') .. ' ' .. trtsaytxt('stand')",
                  "FS6 / FS11, recorded: the health reads (percent) and whether one jumped from at least 75 % to at most 50 % (FS11: the old module skipped the helpers then; "
                  "the fixed module does not); FS6: the first helper's line")
    acts += [mark("z3")]
    chk = [P_DRA,
           E("seen %d " % HELP_E, "wire", after="h80", before="h75e", mn=3, per_unit=True,
             quote="FS6: with his health below 75 % and the event in its third wave, three Summoned Guardians come (`al:348-370`, `al:456-476`): three distinct `seen 60429 ` in h80 .. "
                   "h75+3.5 (within 3 s of the first read below 75 %), whatever his health was at that read: the module fix of SHEET 8.2 item 4 (DECISIONS 7, \"below 75 %\" "
                   "once) brings them after a blow through the 75-50 % window too; the old module skipped them on such a jump (FS11, `al:460`, the jump recorded below); D2 (R1)"),
           E("attack start by %d on " % HELP_E, "wire", after="h80", before="h75e", mn=1,
             quote="FS6: the helpers attack Dra'lox (`al:362`): `attack start by 60429 on ` in the window; D2 (R1)"),
           E("at saidstand=yes", "lua", after="jr", before="jre", mn=1,
             quote="FS6: the first helper says \"You do not stand alone friend! ...\" (`al:364`, benilla, unverified): the monster-say record in the step; D2 (R1)"),
           ]
    s_h = Step("Helpers", "One fights Dra'lox with white swings: three Summoned Guardians come once his health is below 75 % (FS6; FS11 recorded)", acts, chk, timeout=330)

    # Death, loot, end
    PD_A2, P_DRA2 = p_dra("pd2")
    acts = PD_A2 + [lua("trtDie = {} trtDieN = 0 trtSay = {} trtCnt = {} trtSpk = {} trtTxt = {} trtFg0 = nil trtAoeN = 0 trtSwN = 0 trtF4 = GetTime() trtFB4 = nil return 'at death armed'",
                "the counts of the step start afresh"),
            A({"melee": True}, "One holds melee with Dra'lox as a player does"),
            until(LIVE + fa([DRA]) + " if GetTime() - trtF4 >= 150 and not trtFB4 then trtFB4 = true trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end "
                  "return (trtDie['%s'] or 0) >= 1" % esc(DRA), every=0.25, mx=640, mk="d",
                  c="One and the helpers kill Dra'lox (white swings; after 150 s of the fight, long after the helpers' window closed, the FALLBACK `.aoedamage`, count recorded); "
                    "d is the poll that read \"Dra'lox Felstar dies.\""),
            lua("trtD = GetTime() return 'at d'", "d's clock"), A({"melee": False}, "One lets the melee go"),
            lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.3),
            lua("TargetByName(\"%s\", true) return 'at pick'" % DRA, "the corpse by name (a name pick takes a corpse too; the client clears the target on death)"), w(0.5),
            A({"click": DRA}, "One right-clicks Dra'lox's corpse (it lasts 9 s)"), w(2),
            lua("return trtloot()", "the pending row confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5),
            lua(AUTO_LOOT % ("0", "off")), w(0.5)]
    acts += lread("lh", "return 'at horn=' .. trtcount(%d)" % HORN, "FS8: the horn 60148 in the bags after the loot (the corpse lasts 9 s)")
    acts += status_read("ls", Q_FS, "FS8: the quest as the server holds it after the loot (COMPLETE)")
    acts += [until("return GetTime() - trtD >= 19.5", every=0.5, mx=80, c="One stands to d+19.5: his corpse goes at 9 s, the helpers' line, their despawn 5 s later")]
    acts += lread("er", "return trtsayat('warn', trtD, 1, 12.5) .. ' ' .. trtsayat('no', trtD, -1.5, 2.5) .. ' ' .. trtsaytxt('no') .. ' | ' .. trtsaytxt('warn') .. ' aoe=' .. tostring(trtAoeN or 0) "
                        ".. ' swings=' .. tostring(trtSwN or 0)",
                  "FS7 / FS9: the monster-say record: his death line within d-1.5 .. d+2.5, the helper's line in d+1 .. d+12.5, each with its speaker and the whole line; the FALLBACK count")
    acts += [mark("z4")]
    chk = [P_DRA2,
           E("Dra'lox Felstar dies.", "combat", after="s4", before="z4", mn=1,
             quote="FS7: Dra'lox dies by One's and the helpers' hand (the FALLBACK blow, if any, is counted in the record): \"Dra'lox Felstar dies.\"; D2 (R1)"),
           E("at sayno=ok", "lua", after="er", before="ere", mn=1,
             quote="FS7: his death line \"NO! Thousands of years of planning!\" (`al:478-481`, benilla, unverified) within d-1.5 .. d+2.5: the monster-say record; D2 (R1)"),
           E("at horn=1", "lua", after="lh", before="lhe", mn=1,
             quote="FS8: his corpse gives the horn 60148 at 100 % (`lt0511`, rows on both modes): one in the bags in d+1 .. d+8 (the corpse lasts 9 s)"),
           E("Quest ID: %d - [COMPLETE]" % Q_FS, "chat", after="ls", before="lse", mn=1,
             quote="FS8: and the server holds 40377 as COMPLETE (the horn is the quest's item), not rewarded (the quest has no ender)"),
           E("gone %d " % DRA_E, "wire", after="d+1", within=11, mn=1,
             quote="FS9: his corpse goes 9 s after the death and the event resets (`al:271-298`, `al:391-403`): wire `gone 60425 ` in d+1 .. d+12; the window opens at d+1, "
                   "not d+8, for the module fix of SHEET 8.2 item 3 (DECISIONS 7: a reset when no player with the quest is near may come at the horn's loot); D2 (R1)"),
           E("at saywarn=ok", "lua", after="er", before="ere", mn=1,
             quote="FS9: the first helper says \"We will warn the Sentinels about the Felstone, go now!\" (`al:381`, benilla, unverified) in d+1 .. d+12.5 (d+8 on the old module; d+1 for the reset of the module fix, DECISIONS 7): the monster-say record; D2 (R1)"),
           E("gone %d " % HELP_E, "wire", after="d+6", within=12.5, mn=3, per_unit=True,
             quote="FS9: the three helpers despawn 5 s after the reset (`al:372-389`): three distinct `gone 60429 ` in d+6 .. d+18.5 (d+13 on the old module; d+6 for the reset of the module fix, DECISIONS 7); D2 (R1)")]
    s_d = Step("Death", "One and the helpers kill Dra'lox, One loots the horn: 40377 completes, the corpse goes, the helpers say their line and leave (FS7, FS8, FS9)", acts, chk, timeout=520)

    steps = finish(setup, [s_w1, s_w2, s_h, s_d])
    assert [s.name for s in steps[1:]] == ["Wave 1", "Wave 2", "Helpers", "Death"]
    add("at-felstone", "Breaking-the-Felstar",
        "Alah'thalas: the Corrupted Felstone -- the option, two waves of guardians, Dra'lox, his helpers, his death, the horn, the reset (W2, FS1, FS2, FS4-FS9)",
        steps, 480, SETUP_WHY + "; 40377 by GM (the quest has no giver)", "n/a",
        "the Elder Shadowhorn Stags nearby are neutral and do not pull (13-57 yd from the stone); the guardians and Dra'lox are the subject",
        {}, [
            "Lead faction: One (Alliance): 40377 is races 589 (Alliance only), the helpers (faction 10) and the quest's people are allies. Measures W2, FS1, FS2, FS4-FS9 (SHEET 5: Setup, "
            "Use, Wave 1, Wave 2, Dra'lox, Helpers, Death, Loot, End; the stone 2010883, the guardians 60426 / 60427, Dra'lox 60425, the helpers 60429, the horn 60148, the quest 40377); FS3 "
            "and FS11 are recorded. The steps are merged where the SHEET's split would break a window: Use and Wave 1 (the forbid on Dra'lox's line hangs on the select mark f and ends at "
            "the second death), Dra'lox with Wave 2 (the line and the AI read hang on the last death k2), Death, Loot and End (every window hangs on the death mark d). `[setup]`: "
            "`quests_absent = [40377]`, then `.quest add 40377` in the Setup (the quest has no giver: DECISIONS 2). FALLBACKs: the hop, god mode, `.quest add`, the reads (`.quest status`, "
            "`.npc aiinfo`), and `.aoedamage` after 40 s of a wave's fight and after 150 s of Dra'lox's fight (count recorded; none inside his health window: no GM damage sets or plays it). "
            "The clicks, the gossip select, the fights and the loot are a player's, GM off, 2 s after `.gm off`. FS3 (\"Event in progress!\", a notification: DECISIONS 3, open on rows) "
            "is a second click and select at f+3 whose gossip state and any client event text are recorded, never judged; One takes up the melee only after it, so the click is "
            "in reach. FS6 is judged on every run: the fixed module brings the helpers at the first sample below 75 % even after a blow through the 75-50 % window (FS11, the "
            "health reads, recorded). The wire windows of FS4 and FS5 start at the until mark of the last death (k1, k2), read 2 s early, and FS6's at the first read below 80 % "
            "(h80); after wave 2 One does not swing at Dra'lox until the Helpers step. W2: `.npc aiinfo` on Dra'lox (the reply is not waited for: a rows world may show no "
            "Dra'lox, and a missing reply fails the step's premises: cannot judge); the module's class on i1 / i2 / w2, `CreatureEventAI` on i3 / w1; its mark `ai` is the "
            "`lab = false` proof (no knob boss stands in Feralas). The lines are matched by a stem (benilla, unverified) and recorded whole. No KNOWN FAILS: the rows of R1 (updates 20261118060000 and "
            "20261118060100) are applied on i3 / w1, so every step is judged on both modes. D3 is open, not accepted; D5 and D6 are equal for One alone. About 5 min; "
            "a stone that offers no option makes the card's later waits return at once and the run ends well inside the card's time. RERUN: only after the Death step (the reset); a run that stops mid-event leaves the stone \"in progress\" until "
            "the recovery of SHEET 7.2 (the open fix below ends it by the reset). Not covered: FS10, FS12-FS17 (E / U rows). The card judges the FIXED module (SHEET 8.2 items 3 and 4, "
            "DECISIONS 7, landed in fork/1181dev e0f5eebe3 and b1d33f9a4): timed wave summons (the FALLBACK blow after 40 s of a wave's fight keeps every death ahead of the timer, so no "
            "window changes); a reset when no player with the quest is near (FS9's windows open at d+1 and d+6, not d+8 and d+13, since the reset may come at the horn's loot); "
            "\"below 75 %\" once (FS6 judged without the jump premise: the old module went red on a jump).",
        ])


ROWS_UPDATES = ["rows:20261118060000", "rows:20261118060100"]


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Alahthalas/at_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Alahthalas/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's plan).")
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
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "at"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Alahthalas"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-alahthalas/",')
    L.append("]")
    L.append('dungeon = "Alahthalas"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-alahthalas/", "trt:crates/trt/"] + ROWS_UPDATES:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-alahthalas"')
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.party = party or [LEAD]
        self.trash, self.setup_why, self.trash_why, self.expect_fail, self.header = trash, setup_why, trash_why, expect_fail, header
        self.timeout = timeout_of(est)
        self.setup_q = SETUP_Q.get(cid, ([], []))


SETUP_Q = {
    "at-sacred-water": ([40381], [40382]),
    "at-felstone": ([], [40377]),
}


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party))


def main():
    card_sacred_water()
    card_felstone()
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
