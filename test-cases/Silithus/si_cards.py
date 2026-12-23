import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Silithus/si_cards.py"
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


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]









# ==== the floor under the literal teleport points
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

# ==== Silithus pieces
FLOOR = FL.Floors(os.path.join(HERE, "si_floor.tsv"), "test-cases/Silithus/si_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_THU = ("npc_prince_thunderaanAI", ROWS_AI)
CLS_SOL = ("npc_solenorAI", ROWS_AI)
CLS_COL = ("npc_colossusAI", ROWS_AI)
CLS_LAR = ("npc_Geologist_LarksbaneAI", ROWS_AI)
CLS_ROM = ("npc_Emissary_RomankhanAI", ROWS_AI)
CLS_ANA = ("npc_anachronos_the_ancientAI", ROWS_AI)
CLS_JAN = ("npc_janela_stouthammer", ROWS_AI)
CLS_KRU = ("npc_krug_skullsplit", ROWS_AI)

DEM, DEM_GUID = "Highlord Demitrian", 42744
PRINCE = "Prince Thunderaan"
NELSON, SOLENOR, NELSON_GUID = "Nelson the Nice", "Solenor the Slayer", 43224
CLEANER = "The Cleaner"
ASHI = "Colossus of Ashi"
ASHI_GUID = 112006
LARK, LARK_GUID, BARI = "Geologist Larksbane", 42765, "Baristolth of the Shifting Sands"
ROMAN = "Emissary Roman'khan"
OVERLORDS = ["Xil'xix", "Aluntir", "Arakis"]
ANA = "Anachronos the Ancient"
JANELA, JANELA_GUID = "Janela Stouthammer", 42914
BLACK = "Captain Blackanvil"
ABOM = "Hive'Zora Abomination"
KRUG, KRUG_GUID = "Krug Skullsplit", 46167
HK = "Hive'Regal Hunter-Killer"
ORKO = "Orko"
# quest titles from the fork's quest_template (`20260507165648_world.sql` and `w0507`)
QT_CALL, QT_MEM, QT_PAWN, QT_GONG = "The Calling", "Long Forgotten Memories", "A Pawn on the Eternal Board", "Bang a Gong!"
QT_FD, QT_FDP = "Field Duty", "Field Duty Papers"
QT_ARMOR, QT_ARMS = "Armor Kits for the Field", "Arms for the Field"
# the lead's spots (z hints: the floor under each is the server's, `si_floor.tsv`)
FB_DEM = FLOOR.go(1, -6152, 1775, 29.1, "One's stand inside Cenarion Hold, 7 yd from Demitrian among the friendly guards")
FB_NELSON = FLOOR.go(1, -7716, 1680, 7.1, "One's stand 8 yd from Nelson's spawn")
FB_ASHI = FLOOR.go(1, -6560, 975, 0.4, "One's stand 15 yd west of Colossus of Ashi's spawn, open sand")
FB_LARK = FLOOR.go(1, -6820, 812, 51.6, "One's stand in Cenarion Hold's tent, 6 yd from Larksbane")
FB_ROMAN = FLOOR.go(1, -7223, 875, -1.0, "One's stand 5 yd from the Bones of Grakkarond's spell focus 180505: the Glyphs need it within 10 yd (Spell.cpp:7426-7430)")
TEAR_STAND = (-8020.0, 1545.0)
FB_TEAR_C = FLOOR.go(1, -8026.5, 1540.4, 2.6, "One's place 3 yd from the Crystalline Tear (-8028.91 1538.62 2.61): a type 2 object's click reaches 5.56 yd")
FB_GONG_C = FLOOR.go(1, -8066.6, 1639.9, 27.0, "One's place on the gong's platform, 3 yd from the Scarab Gong (-8069.05 1641.72 27.03): a type 2 object's click reaches 5.56 yd")
FB_JANELA = FLOOR.go(1, -7174, 1400, 2.7, "One's stand inside the Ironforge Brigade post, 5 yd from Janela")
FB_KRUG = FLOOR.go(1, -7552, 732, -16.4, "Orko's stand inside the Orgrimmar Legion camp, 14 yd from Krug")
# the three wind stones: 3 yd from each (the stones: 180518 (-7842.69 1902.40 5.73), 180461 (-7928.46 1938.13 5.76), 180466 (-7898.39 1891.27 9.23))
FB_LESSER = FLOOR.go(1, -7845.5, 1905.0, 5.7, "3.5 yd from the Lesser Wind Stone 180518")
FB_WIND = FLOOR.go(1, -7931.0, 1936.0, 5.8, "3 yd from the Wind Stone 180461")
FB_GREAT = FLOOR.go(1, -7901.0, 1893.0, 9.2, "3.5 yd from the Greater Wind Stone 180466")

TXT = {  # the monster-say record: pattern (plain find; a leading = is an exact match) per broadcast text (benilla's text, unverified)
    "9574": "cowardly master",
    # Larksbane's show and Baristolth
    "10762": "I will do my best to translate", "10829": "A history of Silithus", "10830": "In the time before time", "10831": "For millennia this being",
    "10832": "nurturing mother", "10833": "Old God would create avatars", "10836": "An Old God could never be allowed", "10837": "regains her composure",
    "10838": "There is more", "10839": "The moment that", "10840": "The Titans had long since vacated", "10841": "A mighty Qiraji known as General Rajaxx",
    "10842": "Staghelm and his armies were clearly overwhelmed", "10843": "the night elf defense was untenable", "10844": "known as the Twin Emperors",
    "10845": "Valstann Staghelm served as the right hand", "10846": "were commanded to fall back", "10847": "Valstann, eager to please his father",
    "10848": "The war continued but the will", "10849": "Poor man, this explains so much", "10850": "The night elf army was pushed back",
    "10851": "Fascinating, this coincides", "10852": "Hrm, curious", "10853": "shifts uncomfortably", "10854": "When the time is right, my lady",
    # the wind stones' summons
    "tp1": "does not tolerate deceit", "tp2": "My lord will be outraged", "tp3": "It is my duty and honor to die", "tp4": "Your life is a fitting sacrifice",
    "dk1": "ultimate price", "dk2": "This act of defiance", "dk3": "Such a small, frail thing", "dk4": "Imposter",
    "ry1": "Your treachery only speeds", "ry2": "Outrageous", "ry3": "Such a small, frail thing", "ry4": "Killing you and your cohorts",
    # the colossus's zone line and smash emotes
    "ashi": "breaks free of its cocoon", "smash1": "begins to cast Colossus Smash", "smash2": "lets loose a massive attack",
    # the Tear's scene
    "ana1": "We must act quickly", "err": "<error>",
    # Field Duty (Alliance): Janela's dialog at the post
    "fa1": "lookout has spotted something", "fa2": "call Captain Blackanvil at once", "fa3": "requests your presence", "fa4": "Look alive, lads",
    "fa5": "This better be important", "fa6": "going to be one of those days", "fa7": "Stand ready", "fa8": "make a line", "fa9": "Open fire",
    # Field Duty (Horde): Krug's speech
    "fh0": "Lok'tar Ogar", "fh1": "Get into the ranks", "fh2": "Our scouts have reported", "fh3": "Be ready! If I am to sign", "fh4": "suddenly halts",
    "fh5": "Look! Something", "fh6": "Shai, Merok", "fh7": "Strength and Honor", "fh8": "FOR THE HORDE",
    # the gong's world text
    "gg1": "has rung the Scarab Gong",
}




def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "
AOE = ".aoedamage 100000 30"
AOE_OV = ".aoedamage 100000 50"
LUA_EP = (
    _pat() + "trtSay = {} trtCnt = {} trtDie = {} trtDieT = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil "
    # the record: monster says, yells and emotes (the time of the first hearing and the count per text), the `.gps` parse, the "X dies." lines of hostile
    # and friendly units, the blows of One's
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    # the replies of `.npc info` and `.npc aiinfo`, by their first field: a read waits on these, never on a `wait_for` that stops the run when no unit is selected
    "if string.find(tostring(arg1), 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(tostring(arg1), 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieT[nm] = GetTime() trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do local m = false if string.sub(p, 1, 1) == '=' then m = (tostring(arg1) == string.sub(p, 2)) "
    "else m = string.find(tostring(arg1), p, 1, true) end if m then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end "
    "trtSay = {} trtCnt = {} trtDie = {} trtDieT = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil return 'si watch' end "
    "function trtyes(k) return 'si said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'si order=missing ' .. k end "
    "if t < p then return 'si order=off ' .. k end p = t end return 'si order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'si q=complete' elseif d == -1 then return 'si q=failed' end return 'si q=open' end end return 'si q=absent' end "
    # the objectives of the quest by its title: 'si obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'si obj done=' .. d .. ' of ' .. n .. s end end return 'si obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'si unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'si unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'si unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'si dlg=' .. tostring(t) end "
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
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount), and the use of one by its id
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'si use=' .. id end end end return 'si use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'si ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'si ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
    # the follow tick: the unit by name selected, followed; true within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one tick of a fight: a living enemy within 28 yd (by the full names when `nm` is a list) selected, the swing started only within 9.9 yd (with `far`, within
    # 28 yd: a giant's melee reach is wider than 9.9 yd and the melee hold keeps One inside it) and again while no
    # blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow (`.aoedamage 100000 30`, One's valid targets only: the
    # Darrowshire allies are friendly) `aoe` seconds into the fight, at most once in 5 s, counted in trtAoeN
    "function trtfg(nm, aoe, far) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', far and 4 or 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of the guard on a friendly unit `n` (no swing: a foe still running in is beyond reach): the unit selected by name and followed; while it is in
    # combat and near, the FALLBACK blow (`.aoedamage 100000 30`) `aoe` seconds into its fight (not at all with aoe nil), at most once in `aoe` s, counted
    # in trtAoeN; true when it is dead
    "function trtgd(n, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() end "
    "if aoe and GetTime() - trtGd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end return false end trtGd0 = nil return false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'si helpers'")

GM_OFF = [say(".gm off", "One is a player again: the accepts, the clicks, the fights, the walk, the dialogs and the turn-in are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; the player selects himself first (`.gps` reads the selection). A plain wait, not a wait_for."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def say_hold(key, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold until `secs` seconds after the first hearing of the line `key` in the monster-say record."""
    return until("return trtSay['%s'] ~= nil and GetTime() - trtSay['%s'] >= %g" % (key, key, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid, or by its exact name (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def here(tag, x, y, z, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'si %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'si %s ok ' .. t end return 'si %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("si %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation. The reply is waited for by an `until`
    (at most 20 s), never a `wait_for`: on a world where the unit never came nothing is selected, and a missed `wait_for` stops the run."""
    return [lua("trtAi = nil return 'si ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, judged=False, tag="ai", premise=True):
    """The class read: a premise (the module class, or any of the rows' tolerant classes), or with `judged` the module class alone (DC1).
    With premise=False the read is a plain expectation: a step the rows declare as a known fail must fail outright, and a unit the rows never
    bring would turn a premise into "cannot judge" and hide the known fail."""
    if not premise:
        return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1,
                  quote="W2: %s answers `.npc aiinfo` with %s (the C++ world) or %s (the rows world: %s); judged, not a premise: the unit exists only where the script brings it" % (who, cls[0], " / ".join(cls[1]), row_note))]
    if judged:
        out = [E(cls[0], "chat", any_=["CreatureEventAI"], after=tag, before=tag + "e", mn=1,
                 quote="DC1: %s answers `.npc aiinfo` with %s, the module's AI (`CreatureAISelector.cpp:44-46`), on the C++ worlds, or CreatureEventAI on the rows worlds (%s); "
                       "the react state is not in the reply, so the class is the proof" % (who, cls[0], row_note))]
    else:
        out = [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
                 quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, "
                       "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note))]
    out.append(E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"))
    return out


def walk_fallback(tag, x, y, fb, near, why):
    """The player's place by `.gps` after a walk (GM off: the command asks the account's level), and the point by `.go xyz` if the walk did not bring
    him within `near` yd of (x, y)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the `.gps` reads the selection"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: the player's place at the end of the walk"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'si %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'si %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'si %s=fallback' end return 'si %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def fight_acts(name, key, first_mk, kill_mk, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `first_mk`), then fight on to the kill."""
    n = esc(name)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtKd0 = trtDie['%s'] or 0 return 'si fight armed'" % n,
                "the fight counts start afresh; the deaths of this name are counted from here (trtDie runs over the whole card)"),
            A({"melee": True}, "One holds melee with the selected %s as a player does: turned to it and within reach" % name),
            until("trtfg({'%s'}, %d) return (trtHL ~= nil and trtHL >= trtF0) or trtNoT == true" % (n, aoe), every=0.5, mx=120, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who),
            until("trtfg({'%s'}, %d) return ((trtDie['%s'] or 0) > trtKd0) or trtNoT == true" % (n, aoe, n), every=0.25, mx=int((aoe + 120) / 0.25), mk=kill_mk, face=True,
                  c="One fights it down (FALLBACK `%s` after %d s, count recorded) until the combat log's \"%s dies.\"" % (AOE, aoe, name)),
            A({"melee": False}, "the melee hold ends"), w(1)] + lread("fr_" + key, "return 'si fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % (key, n),
                                                                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")



# The second block of Lua helpers: what the Desolace cards add to the first (a plain-substring quest title, the swing tick with a nearest-enemy fallback,
# the follow-and-defend tick, the quest abandon, the loot).
LUA_DE = (
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then if d == 1 then return 'si q=complete' elseif d == -1 then return 'si q=failed' end return 'si q=open' end end return 'si q=absent' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'si abandon=sent' end end return 'si abandon=none' end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'si loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'si loot=' .. n end "
    # the same swing tick as trtfg, with the nearest enemy as a second pick: a corpse of the same name is not picked again
    "function trtfg(nm, aoe, far) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end end "
    "if not ok() then TargetNearestEnemy() end if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', far and 4 or 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of an escort's follow with a defence: a living foe of the list within 28 yd is fought by trtfg; else the escort `e` is selected and followed
    "function trtfw(e, nm, aoe) for _, n in ipairs(nm) do TargetByName(n, true) if UnitExists('target') and UnitName('target') == n and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) then trtfg(nm, aoe) return false end end "
    "trtFg0 = nil TargetByName(e, true) if UnitName('target') == e then FollowUnit('target') end return false end "
    # the sum of the dies-lines of the names in the list
    "function trtds(nm) local s = 0 for _, n in ipairs(nm) do s = s + (trtDie[n] or 0) end return s end "
    "return 'si helpers2'")

# The third block: the monster-say record read as windows (seconds from a base time), as an order and as a count; the gossip page's quest list and its
# first option; a unit's absence; and the wave poll (a living phantasm in sight is struck with the lab's named FALLBACK `.aoedamage 60000 45` 8 s after the first
# sight of the first group, 5 s after a later group's, again every 5 s; a group still alive after 30 s is chased: `.gm on`, a hop to a shade spot, the blow, the
# hop back, `.gm off`; the poll ends when the landing line 11305 is heard).
LUA_MG = (
    "function trtwins(b, l) local s = 'si wins' if not b then return s .. ' nobase' end local i = 1 while i <= table.getn(l) do "
    "local k = l[i] local lo = l[i + 1] local hi = l[i + 2] local t = trtSay[k] "
    "if not t then s = s .. ' ' .. k .. '=none' else local d = t - b if d >= lo and d <= hi then s = s .. ' ' .. k .. '=ok d=' .. string.format('%.0f', d) "
    "else s = s .. ' ' .. k .. '=off d=' .. string.format('%.0f', d) end end i = i + 3 end return s end "
    "function trtord(tag, l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'si ord ' .. tag .. '=missing ' .. k end "
    "if t < p then return 'si ord ' .. tag .. '=off ' .. k end p = t end return 'si ord ' .. tag .. '=ok' end "
    "function trtcnt(k, n) local c = trtCnt[k] or 0 if c >= n then return 'si cnt ' .. k .. '=ok ' .. c end return 'si cnt ' .. k .. '=low ' .. c end "
    "function trtglq() local a = { GetGossipAvailableQuests() } local b = { GetGossipActiveQuests() } "
    "return 'si gq avail=' .. (table.getn(a) / 2) .. ' active=' .. (table.getn(b) / 2) end "
    "function trtsel() if not (GossipFrame and GossipFrame:IsVisible()) then return 'si sel=closed' end SelectGossipOption(1) return 'si sel=sent' end "
    "function trtgone(n) TargetByName(n, true) if UnitExists('target') and UnitName('target') == n then return 'si gone=no' end return 'si gone=yes' end "
    "function trthp(n) TargetByName(n, true) if UnitName('target') == n then local m = UnitHealthMax('target') if m and m > 0 then "
    "return 'si hp ' .. n .. ' ' .. UnitHealth('target') .. ' of ' .. m end end return 'si hp ' .. n .. ' none' end "
    "return 'si helpers3'")


def npcinfo(tag, c="FALLBACK, a GM read: the selected unit's npc flags and faction"):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for` (a rows world may have no such unit)."""
    return [lua("trtNi = nil return 'si ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def gps_read(tag, name, why):
    """The `.gps` of the selected unit: its place in trtGX / trtGY (the player selects it first, the reply is waited for)."""
    n = esc(name)
    return [pick(name, every=0.5, mx=16), w(0.5),
            lua("trtGX = nil trtGY = nil trtGZ = nil trtGOk = (UnitName('target') == '%s') return 'si gps armed ' .. tostring(trtGOk)" % n,
                "the read counts only if %s is the selection (with nothing selected `.gps` answers the player's own place)" % name),
            mark(tag), say(".gps", why), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def gps_dist(tag, x, y, lo=None, hi=None, what="the distance"):
    cond = " and ".join(c for c in (("trtD > %g" % lo) if lo is not None else None, ("trtD <= %g" % hi) if hi is not None else None) if c) or "true"
    return [lua("if not (trtGOk and trtGX and trtGY) then return 'si %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'si %s ok d=' .. string.format('%%.1f', trtD) end return 'si %s off d=' .. string.format('%%.1f', trtD)" % (tag, x, y, cond, tag, tag), what),
            w(1), mark(tag + "e")]


def moved_read(tag, name, x, y, lo=2, hi=None, what=None):
    return gps_read(tag, name, "FALLBACK, a GM read: the place of %s" % name) + gps_dist(tag, x, y, lo, hi, what or "the distance of %s from the given point" % name)


def moved_premise(tag, name, x, y, lo=2, quote=None):
    """The premise of a step that follows an escort: it left its spawn (a world with no escort script leaves it standing, and the step cannot be judged)."""
    return moved_read(tag, name, x, y, lo), E("si %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
                                               quote=quote or "%s has left its spawn by more than %d yd (the escort runs); otherwise no escort started and the step cannot be judged" % (name, lo))


def dialog_open(tag, name, guid):
    """The click on a quest giver: its gossip page recorded (a substring is read, never the whole text). Remulos is clicked by his name: a temporary
    one from the Setup's `.npc summon` has no database guid, and a click by guid on a unit that is not there stops the run."""
    target = guid
    return pick_unit(name) + [click(target, "the click on %s opens its dialog" % name), w(1)] +lread("g_" + tag, "return trtgossip('%s')" % tag, "a record, not judged: the gossip page's options and text", wait=0.5)


def accept_act(qt, mk, what):
    return until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % qt, every=1, mx=10, mk=mk,
                 c="the lead presses Accept on %s" % what)


def turnin_acts(qt, what, mk="tin"):
    return [until("local r = trtturnin('%s') return r == 'reward'" % qt, every=1, mx=15, mk=mk, c="the lead completes and takes the reward of %s" % what), w(2)]


def hop(guid, why, kind="creature"):
    return [say(".gm on", "FALLBACK: the hop"), w(1), say(".go %s %d" % (kind, guid), why), w(8)]


def shot(mk, text):
    return [lua("CameraZoomOut(10) return 'zoom'", "out again right before the shot"), w(0.5), mark(mk), A({"shot": mk}, text)]


def clear_acts(tag, what, radius_note):
    """A named `.aoedamage` with its count of deaths recorded (the FALLBACK is a GM clear of the trash)."""
    return [lua("trtDieN0 = trtDieN return 'si clear armed'"), say(AOE, "FALLBACK, the trash: %s (the lead's valid attack targets only: %s)" % (what, radius_note)), w(2)] + barrier(tag) + \
        [lua("return 'si %s dies=' .. tostring(trtDieN - trtDieN0)" % tag, "a record, not judged: the clear's count of dies-lines"), w(1)]


def status_check(tag, qid, state, who):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is %s on the server (`.quest status`, `Commands.cpp:4276`); otherwise cannot judge" % (who, state.lower()))


def follow_until(esc_name, expr, every=0.5, mx=240, mk=None, c=None):
    """The lead follows an escort until `expr` (a Lua expression) is true."""
    return until("trtfd('%s', 2) return (%s) or trtEscOff == true" % (esc(esc_name), expr), every=every, mx=mx, mk=mk,
                 c=(c or "the lead follows %s (FollowUnit) until the mark's condition" % esc_name) + "; an escort that never started (trtEscOff) ends it at once")


def moving_read(tag, name, why):
    """Two `.gps` reads 8 s apart: the unit moved on (more than 3 yd)."""
    return gps_read(tag + "a", name, why) + [lua("trtX1 = trtGX trtY1 = trtGY return 'si %sa read'" % tag), w(8)] + gps_read(tag, name, why) + [
        lua("if not (trtGX and trtX1) then return 'si %s noread' end local d = math.sqrt((trtGX - trtX1) ^ 2 + (trtGY - trtY1) ^ 2) "
            "if d > 3 then return 'si %s moving d=' .. string.format('%%.1f', d) end return 'si %s still d=' .. string.format('%%.1f', d)" % (tag, tag, tag), "the unit's two places, 8 s apart"),
        w(1), mark(tag + "e")]


def start_acts():
    return [mark("s0"), say(".gm on"), w(1)] + lua_chunks() + [say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]

def wins(tag, base, items, what):
    """The windows read from the monster-say record: each (key, lo, hi) seconds from `base` (a Lua number)."""
    flat = ", ".join("'%s', %g, %g" % (k, lo, hi) for k, lo, hi in items)
    return lread(tag, "return trtwins(%s, { %s })" % (base, flat), what, wait=0.5)


def win_checks(tag, items, quotes):
    return [E("%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=q) for (k, lo, hi), q in zip(items, quotes)]


# The Silithus block of Lua helpers: the gossip option by index or substring, the UI error record (a full bag), the `.wareffort info` parse, the page
# text read as a substring, a unit's place read as a distance from a point.
LUA_SI = (
    "function trtgsel(p) if not (GossipFrame and GossipFrame:IsVisible()) then return 'si sel=closed' end local o = { GetGossipOptions() } local n = 0 local i = 1 "
    "while i <= table.getn(o) do n = n + 1 if (type(p) == 'number' and n == p) or (type(p) == 'string' and string.find(tostring(o[i]), p, 1, true)) then "
    "SelectGossipOption(n) return 'si sel=sent ' .. n end i = i + 2 end return 'si sel=none' end "
    "function trtgopen() if GossipFrame and GossipFrame:IsVisible() then return true end return false end "
    "function trtui() if not trtU then trtU = CreateFrame('Frame') trtU:RegisterEvent('UI_ERROR_MESSAGE') "
    "trtU:SetScript('OnEvent', function() trtUiN = (trtUiN or 0) + 1 trtUiL = tostring(arg1) end) end trtUiN = 0 trtUiL = '' return 'si ui armed' end "
    "function trtuir(tag) return 'si ' .. tag .. ' ui=' .. tostring(trtUiN or 0) .. ' [' .. tostring(trtUiL) .. ']' end "
    # `.wareffort info`: the stage and the gong ring time, parsed from the system lines
    "function trtwe() if not trtWE0 then trtWE0 = CreateFrame('Frame') trtWE0:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtWE0:SetScript('OnEvent', function() local _, _, s = string.find(tostring(arg1), '^Stage: .-%((%d+)%)') if s then trtWeStage = tonumber(s) end "
    "local _, _, g = string.find(tostring(arg1), '^Gong Ring Time: .-%((%d+)%)') if g then trtWeGong = tonumber(g) end end) end "
    "trtWeStage = nil trtWeGong = nil return 'si we armed' end "
    # the first of the names that is selected, alive and within 11 yd: a count of the units of the entry names in the list
    "function trtvis(n) TargetByName(n, true) if UnitName('target') == n and UnitHealth('target') > 0 then return 'si vis ' .. n .. '=yes' end return 'si vis ' .. n .. '=no' end "
    "return 'si helpers4'")


def lua_chunks():
    return [lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest dialogs, the fight tick"),
            lua(LUA_DE, "the card's second block of Lua helpers: the plain-substring quest title, the swing tick with the nearest-enemy pick, the loot"),
            lua(LUA_MG, "the card's third block of Lua helpers: the windows read from the monster-say record, the order, the counts"),
            lua(LUA_SI, "the card's fourth block of Lua helpers: the gossip option by text, the UI error record, the war effort parse"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed")]

# ---------------------------------------------------------------------------------------------------------------------------------------- Silithus pieces
RUN_ROWS = "the rows updates 20261118290000 (SHEET 8.2 R1) and 20261118350000 write part of the subjects; each card's KNOWN FAILS names what it does not write"
ROWS_UPDATES = ["rows:20261118290000", "rows:20261118350000"]
# the later rows updates a card needs beyond ROWS_UPDATES, by card
ROWS_UPDATES_BY_CARD = {
    "si-windstones": ["rows:20261118510000", "rows:20261118570000", "rows:20261118580000", "rows:20261118620000"],
    "si-colossus": ["rows:20261118400000", "rows:20261118540000"],
    "si-romankhan": ["rows:20261118510000"],
    "si-tear": ["rows:20261118510000"],
    "si-fieldduty-h": ["rows:20261118530000", "rows:20261118560000"],
    "si-gong": ["rows:20261118530000", "rows:20261118600000"],
    "si-fieldduty-a": ["rows:20261118540000", "rows:20261118550000", "rows:20261118560000"],
}


def setup_core(hop, hop_why, pre=None, pre_chk=None, subj=None, subj_why=None, clear=None, text="Setup"):
    """The Setup: the hop (a literal `.go xyz`, the floor from si_floor.tsv), god mode, the premises, the subject selected, GM off and 2 s."""
    acts = start_acts() + [say(hop, hop_why), w(8)]
    chk = []
    if clear:
        acts += clear_acts("cl0", clear[0], clear[1])
    if pre:
        acts += [SELF, w(0.5)]
    acts += list(pre or [])
    chk += list(pre_chk or [])
    if subj:
        acts += pick_unit(subj) + lread("v0", "return trtunit('%s')" % esc(subj), subj_why or "%s: alive, within 11 yd of the lead" % subj)
        chk.append(E("si unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
                     quote="%s is alive and selected after the hop; otherwise cannot judge" % subj))
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def gsel(tag, pat, what):
    """The gossip option chosen by a substring of its text (a player's click on it); the read says whether an option matched."""
    return lread(tag, "return trtgsel('%s')" % pat.replace("'", "\\'"), what, wait=1.5)


def sel_premise(tag, what):
    return E("si sel=sent", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s: the option was listed and chosen (on a world with no such option the step cannot be judged)" % what)


def near_click(name, target, c):
    """The player's way to a click on a unit: selected, followed into the client's 9.9 yd and on for five ticks in a row (2 s of follow), so he is
    within the 5.56 yd of the client's NPC service range (a click from farther stops the run), then the click."""
    return pick_unit(name) + [
        lua("trtNc = 0 return 'si near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s (FollowUnit, a player's) until he has been within 9.9 yd of it for five ticks in a row (the click reaches 5.56 yd), at most 40 s" % name),
        click(target, c), w(1)]


def dlg(tag, name, guid):
    """The click on a creature (by its database guid, or by name): its gossip page recorded (options and the first and last 200 characters of the text)."""
    return near_click(name, guid, "the click on %s opens its dialog" % name) + \
        lread("g_" + tag, "return trtgossip('%s')" % tag, "a record, not judged: the gossip page's options and text (benilla's, unverified)", wait=0.5)


def safe_cmd(name, key, cmd, why, cond="true"):
    """A GM line on a unit picked by name, sent only if the pick holds: a selection made in a Lua chunk reaches the server after the chunk's chat
    lines, so the pick and the line are two chunks, and the line goes only when the client's target is that living unit (never the old selection)."""
    n = esc(name)
    # a corpse of the same name (a run before this one) is passed over: the nearest living enemies are cycled until one is that unit
    return [lua("if %s then TargetByName('%s', true) if UnitName('target') ~= '%s' or UnitIsDead('target') then for i = 1, 10 do TargetNearestEnemy() "
                "if UnitName('target') == '%s' and not UnitIsDead('target') then break end end end end return 'si %s pick'" % (cond, n, n, n, key),
                "the pick of %s for the line below (a chunk of its own; a living one, never a corpse)" % name), w(0.5),
            lua("if (%s) and UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('%s', 'SAY') return 'si %s sent' end return 'si %s none'"
                % (cond, n, cmd, key, key), why), w(3)]


def safe_die(name, key, why, cond="true"):
    return safe_cmd(name, key, ".die", why, cond)


def close_gossip():
    return [lua("CloseGossip() return 'closed'", "the dialog is closed"), w(1)]


def item_read(tag, item, what):
    return lread(tag, "return 'si %s item%d=' .. trtcount(%d)" % (tag, item, item), what, wait=0.5)


def item_check(tag, item, n, quote, premise=False):
    return E("%s item%d=%d" % (tag, item, n), "lua", after=tag, before=tag + "e", mn=1, premise=premise, quote=quote)


def addi(item, n=None, why=""):
    return [say(".additem %d%s" % (item, (" %d" % n) if n else ""), "FALLBACK, a GM line: %s" % why), w(1)]


def quest_add(qid, why):
    return [say(".quest add %d" % qid, "FALLBACK, a GM line: %s" % why), w(1)]


def wire_seen(entry, mk, within, quote, mn=1):
    return E("seen %d" % entry, "wire", after=mk, within=within, mn=mn, quote=quote)


def fight2(name, key, first_mk, kill_mk, aoe, who, probe_note):
    """fight_acts with a probe first: a world where the unit never came (trtNoT) skips both loops at once, so a rows run does not wait out the 120 s."""
    n = esc(name)
    return [lua("TargetByName('%s', true) trtNoT = not (UnitName('target') == '%s' and UnitHealth('target') > 0) return 'si %s present=' .. tostring(not trtNoT)" % (n, n, key), probe_note),
            w(0.5)] + fight_acts(name, key, first_mk, kill_mk, aoe, who)


def kill_read(tag, name, what):
    n = esc(name)
    return lread(tag, "return 'si %s dies=' .. tostring((trtDie['%s'] or 0) - (trtKd0 or 0))" % (tag, n), what, wait=0.5)


def wins_any(tag, base, keys, lo, hi, what):
    """Windows for one of several alternative lines (the summon says one of four): every key is read, any one in its window passes."""
    return wins(tag, base, [(k, lo, hi) for k in keys], what)


def aiw2(cls, who, note, subj, tag="ai", premise=True):
    """W2 on `subj`: pick, the `.npc aiinfo` reply and its class as a premise (or, with premise=False, as a plain expectation)."""
    return pick_unit(subj) + aiinfo_read(who, tag), aiinfo_checks(cls, who, note, tag=tag, premise=premise)


FIX_TXT = "the module fixes of SHEET 8.2 items %s are not on the module yet"
TRASH = {
    "si-demitrian": ("n/a", "Cenarion Hold's guards are friendly and nothing hostile stands within 140 yd of Demitrian (SHEET 1.2); nothing is cleared"),
    "si-windstones": ("n/a", "the cultists at each stone are cleared by a named FALLBACK `.aoedamage` with its count of dies-lines recorded, not by the lead; the stones' summons are the subject"),
    "si-solenor": ("n/a", "no hostile spawn stands within 140 yd of Nelson's loop (SHEET 1.2); Nelson and Solenor are the subject"),
    "si-colossus": ("n/a", "no hostile spawn stands within 140 yd of the colossus's spot beyond the colossus itself, the subject (SHEET 1.2); nothing is cleared"),
    "si-larksbane": ("n/a", "Cenarion Hold's tent is friendly ground, no hostile spawn within 140 yd of Larksbane (SHEET 1.2); nothing is cleared"),
    "si-romankhan": ("n/a", "the silithid around the Bones of Grakkarond are cleared by a named FALLBACK `.aoedamage` with its count of dies-lines recorded; the overlords and Roman'khan are the subject"),
    "si-tear": ("n/a", "no hostile spawn stands within 25 yd of the Tear (SHEET open check 6.6); the scene's own summons are the subject and the lead does not fight them"),
    "si-fieldduty-a": ("n/a", "the post is held by the friendly Ironforge Brigade, the hive's mobs stand more than 40 yd away (SHEET open check 6.6); nothing is cleared"),
    "si-fieldduty-h": ("n/a", "the camp is held by the friendly Orgrimmar Legion and nothing hostile stands within 30 yd (SHEET open check 6.10); nothing is cleared"),
    "si-gong": ("n/a", "no hostile spawn stands within 25 yd of the gong (SHEET open check 6.6); nothing is cleared"),
}
HEADER_WORLD = (
    "ONE CARD, RUN TWICE (the Scarab Gong card: i1 / i3 by default, any lab world alone on it): on a C++ world (C++ run: i1 / i2 / w2, mod-zone-silithus loaded: the scripts of Silithus) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "%s). The world picks the mode; the card neither cleans nor switches it, and each card's AI read (`mark(\"ai\")`) records the subject's class as the world proof (W2). "
    "`depends` holds the module, the harness crate and the rows updates 20261118290000 and 20261118350000 (the stones, Nelson and Solenor run on the rows once `ai_name` is EventAI; no core flag is needed beyond what the update writes). "
    "Quote keys: W / DM / TH / WS / SO / CO / LA / RK / AN / GG / WE / FA / FH / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can see gets a module fix and the rows copy it; the cards judge the FIXED behaviour, "
    "so a step that meets such a defect is red on the C++ worlds until the fix lands (an open fix, never accepted), with no `expect_fail` on a C++ world; the module fix of 2026-11 "
    "(fork/1181dev 4755b65c2) is merged, so the steps that judged its items are expected green now; the fix fix/si-module-2 is merged (fork/1181dev 16e53ad83) but not yet in a build, and the step that judges it is red on the C++ worlds until that build is installed. "
    "A crash-class defect (a raw pointer kept across a timer: items 1 and the gong's gate pointers) is fixed by guids in the module and no step judges it. Where no player way meets a defect the card says so. "
    "A card's quests are absent before the run (the harness's quests_absent) and their prerequisites rewarded (quests_rewarded). Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the accepts, the clicks, the walks, the gossip choices and the turn-ins are a player's, GM off. "
    "A quest's server state is read by `.quest status` (never `.quest complete` as a premise); the client's gossip and monster texts are benilla's and unverified until a first run records them, so every text is a tolerant substring and every gossip page is recorded. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not; an area trigger does not fire for a GM). Every window hangs on a mark or a clock set inside its own step; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Death is read by \"X dies.\" lines, never by `UnitIsDead`; a fight the lead must win is a swing loop (face, the swing starts only within 9.9 yd and again until a blow of the lead's is read) with a named `.aoedamage` FALLBACK and its count recorded; every `.aoedamage` here spares the friendly NPCs a card needs. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. " % RUN_ROWS)


# ---------------------------------------------------------------------------------------------------------------------------------------- si-demitrian
DEM_NEXT = ["I am listening", "Continue, please", "A battle", "Nod", "Caught unaware", "So what did Ragnaros do next"]


def story_acts(tag, upto):
    """The chain of option 1: `upto` selects after the first; each page recorded (its options and text)."""
    a = gsel(tag + "0", "What do you know of it", "One chooses option 1, \"What do you know of it?\"")
    for i in range(1, upto + 1):
        a += lread("%sp%d" % (tag, i), "return trtgossip('%sp%d')" % (tag, i), "a record: the page's options and text (benilla's, unverified)", wait=0.5)
        a += gsel("%s%d" % (tag, i), DEM_NEXT[i - 1], "One chooses the next option, \"%s\"" % DEM_NEXT[i - 1])
    return a


def card_demitrian():
    pre = status_read("q0", 7785, "7785 before the dialog: not taken") + addi(18563, None, "the item that shows option 1 (the module's check at `si:77-80`)")
    pc = [status_check("q0", 7785, "NONE", "7785")]
    setup = setup_core(FB_DEM, "FALLBACK, setup: the hop into Cenarion Hold, 7 yd from Highlord Demitrian (no game_tele names the place)", pre, pc, DEM,
                       "Highlord Demitrian: alive, within 11 yd of the lead")

    a = dlg("h", DEM, DEM_GUID)
    c = [E("What do you know of it", "lua", after="g_h", before="g_he", mn=1,
           quote="DM1, DM2: right-click opens the gossip frame; with 18563 in the bags and 7785 not taken the list has \"What do you know of it?\" (`si:77-80`); rows: the same (the rows package 20261118290000, D1)")]
    hello = Step("Hello", "Hello: the gossip frame lists \"What do you know of it?\" (DM1, DM2)", a, c, timeout=90)

    a = story_acts("st", 5)
    a += lread("stp6", "return trtgossip('stp6')", "a record: the last page's options and text", wait=0.5)
    c = [sel_premise("st0", "DM3: option 1")]
    for i in range(1, 6):
        c.append(E(DEM_NEXT[i - 1], "lua", after="stp%d" % i, before="stp%de" % i, mn=1,
                   quote="DM3: page %d of the chain lists the next option, \"%s\" (`si:92-121`: pages 6842, 6843, 6844, 6867, 6868, 6869; the titles are benilla's, a tolerant substring)" % (i, DEM_NEXT[i - 1])))
    c.append(E(DEM_NEXT[5], "lua", after="stp6", before="stp6e", mn=1,
               quote="DM3: the sixth page lists \"So what did Ragnaros do next?\" (page 6869)"))
    story = Step("Story", "Story: the pages of option 1 each list the next option (DM3)", a, c, timeout=150)

    a = gsel("vs", DEM_NEXT[5], "One chooses the last option of the chain (page 6870)") + [w(1)] + item_read("vr", 19016, "the Vessel of Rebirth in the bags")
    a += close_gossip()
    c = [sel_premise("vs", "DM4: the last option"),
         item_check("vr", 19016, 1, "DM4: the last page gives the Vessel of Rebirth 19016 (`si:118-126`); rows: the same (the rows package 20261118290000, D1)")]
    vessel = Step("Vessel", "Vessel: the last select gives the Vessel of Rebirth (DM4)", a, c, timeout=90)

    a = [SELF, w(0.5)] + addi(19016, -1, "the vessel is taken out again (the card's next step is the Call, not the quest)")
    a += addi(17771, 10, "the turn-in items of 7786 (10 x 17771)") + addi(19017, None, "7786's item 19017") + addi(18564, None, "7786's item 18564")
    a += quest_add(7786, "7786 is put on the lead with its items held (its PrevQuestId chain is not the subject)")
    a += status_read("q1", 7786, "7786 with every item held: complete") + status_read("q2", 7787, "7787 not taken (the option's condition)")
    c = [status_check("q1", 7786, "COMPLETE", "7786"), status_check("q2", 7787, "NONE", "7787")]
    ready = Step("Ready", "Ready: 7786 complete by its items, 7787 not taken (the premises of the option)", a, c, timeout=90)

    # Call: the option 2, the prince
    a = dlg("c", DEM, DEM_GUID)
    a += lread("sc", "trtSel = GetTime() return trtgsel('Summon forth')", "One chooses \"Summon forth your cowardly master, fool! Let him face me!\"; the select stamps the prince's clock", wait=1.5)
    a += [w(3)] + lread("pc", "return trtgossip('pc')", "a record: the page after the option (benilla's, unverified)", wait=0.5)
    pa, pc2 = aiw2(CLS_THU, "Prince Thunderaan", "CreatureEventAI: the census row 9026003, no module class", PRINCE, premise=False)
    a += pa + npcinfo("pf", "FALLBACK, a GM read: the prince's faction and npc flags")
    pc2 = pc2 + [E("Faction: 91.", "chat", after="pf", before="pfe", mn=1,
                   quote="R2: the summoned prince has the base's faction 91 (hostile, so TH3-TH5 can be played); w0510's 35 makes him friendly on every world, a world data "
                         "defect the rows package 20261118290000 restores on both modes (SHEET decision 2): green on every world (`.npc info`, mangos_string 539)")]
    c = [E("Summon forth", "lua", after="g_c", before="g_ce", mn=1,
           quote="DM6: with 7786 complete, 7787 not taken and no 19018 held the gossip lists \"Summon forth your cowardly master, fool! Let him face me!\" (`si:81-84`); rows: the same (the rows package 20261118290000, D2)"),
         wire_seen(14435, "sc", 10, "DM7: the option summons Prince Thunderaan at (-6255.0 1706.59 6.137) (`si:128-140`); rows: the same (the rows package 20261118290000, D2)"),
         E("start 20568 by 14435", "wire", any_=["spell 20568 by 14435"], after="sc", within=15, mn=1,
           quote="TH2: he casts Emerge 20568 on his first update (`si:648`); rows: the same (the rows package 20261118290000, D3)")] + pc2
    call = Step("Call", "Call: option 2 summons Prince Thunderaan, who casts Emerge (DM6, DM7, TH2)", a, c, timeout=150)

    # Guard: the 200 yd guard (DM8); then the prince is removed
    a = close_gossip() + dlg("g2", DEM, DEM_GUID)
    a += [mark("g2s"), lua("return trtgsel('Summon forth')", "the same option again within the minute"), w(5)]
    a += gps_probe("gpg")
    a += safe_cmd(PRINCE, "pd", ".npc delete", "FALLBACK, cleanup, counted once: the prince stands for 30 minutes, so the summon is removed for a clean rerun "
                  "(sent only while the prince himself is the target: `.npc delete` on a database creature deletes its row)") + close_gossip()
    c = [E("si sel=sent", "lua", after="g2s", before="gpg", mn=1, premise=True,
           quote="DM8: the option was listed and chosen again (otherwise the guard is not reached and the step cannot be judged)"),
         F("seen 14435", "wire", after="g2s", before="gpg",
           quote="DM8: the second select summons no second prince while one stands within 200 yd (`si:132`)")]
    guard = Step("Guard", "Guard: a second select within the minute summons no second prince (DM8)", a, c, timeout=150)

    # Full bag (module defect 3): the fixed behaviour is an inventory error and no vessel
    a = [SELF, w(0.5), lua("return trtui()", "the UI error record is armed")] + addi(19016, -1, "no vessel from the earlier step") + \
        addi(2589, 5000, "FALLBACK: the bags are filled with linen cloth (the command adds only what fits)")
    a += dlg("fb", DEM, DEM_GUID)
    a += story_acts("fb", 5)
    a += [mark("fbv"), lua("return trtgsel('%s')" % DEM_NEXT[5], "the last option with the bags full"), w(2)]
    a += lread("fb", "return trtuir('fb')", "a record: the UI errors the client received (the judged line is the system chat line)", wait=0.5)
    a += item_read("fz", 19016, "the vessel after the select") + close_gossip()
    a += [SELF, w(0.5)] + addi(2589, -5000, "cleanup: the linen cloth is taken out again")
    c = [E("si sel=sent", "lua", after="fb0", before="fb0e", mn=1, premise=True, quote="item 3: the chain's first option was listed (otherwise the step cannot be judged)"),
         E("You don't have any space in your bags.", "chat", after="fbv", before="fbe", mn=1,
           quote="item 3: a full bag gets the system chat line \"You don't have any space in your bags.\" instead of silence: the fixed module and the rows both call `Player::AddItem` "
                 "(`si:123`; the line is `Player.cpp:24111`); the module fix is merged, green on both modes"),
         item_check("fz", 19016, 0, "item 3: and no vessel is in the bags")]
    full = Step("Full bag", "Full bag: the last select with the bags full says there is no space and gives no vessel (item 3)", a, c, timeout=200)

    steps = finish(setup, [hello, story, vessel, ready, call, guard, full])
    add("si-demitrian", "Thunderfury", "Silithus: Highlord Demitrian's story, the vessel, the call of Prince Thunderaan and the guard (DM1-DM8, TH2)", steps, 260, SETUP_WHY, [
        "Lead faction: One (Alliance): neutral content, the quests have no race mask. Measures W2 (the prince's class), DM1-DM4, DM6-DM8 and TH2 (SHEET 5.1: Setup; Hello; Story; Vessel; Ready; Call; Guard) and, as an extra last step, module defect 3. "
        "RUN ORDER ON ONE WORLD: the prince stands 30 minutes (and Demitrian's option 2 summons none while one stands within 200 yd), so the Guard step removes him with a counted `.npc delete`; "
        "run it alone on a world, and not within 30 minutes of a turn-in of 7786 on the same world. It shares no NPC with the other Silithus cards. "
        "FALLBACKs: the hop, god mode, `.additem` of the story's items and the filler, `.quest add 7786` (its chain is not the subject; the items held make it complete, `.quest status` reads it), the prince's removal. "
        "The dialog, the option choices, the reads of the pages and the second choice are the lead's own, GM off. Every gossip page is recorded; only the option titles and the world's reactions are judged. "
        "MODULE FIX THE CARD JUDGES: item 3 (a full bag loses the vessel in silence): the last step fills the bags, walks the chain and expects the system chat line \"You don't have any space in your bags.\" and no vessel; the fix is merged, so it is expected green on both modes. "
        "KNOWN FAILS: none. The rows package 20261118290000 writes Demitrian's menu (D1), option 2 and its summon (D2) and the emerge (D3), so Hello and Call are judged on i3 / w1 as on the C++ worlds. "
        "R2 / D4: Thunderaan's faction 35 in w0510 made him friendly on both modes; the same package restores the base's 91 (SHEET decision 2), so the Call step's `.npc info` read of 91 is "
        "expected green on every world; TH3-TH5 (his fight) are not yet judged by this card. "
        "Every creature click follows the unit into reach first (the client's NPC service range is 5.56 yd; Demitrian stands 8 yd from the hop). "
        "Defects without a player way: none beyond item 10 (the yell is a literal string; nothing to see). "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "About 4 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-windstones
DISGUISE = [(20406, "the cultist disguise's mantle"), (20408, "its cowl"), (20407, "its robe")]


def wear_set(pieces, took):
    """A fresh worn set before a select: each piece added (One selected) and put on, since the last summon spell took the worn pieces as its reagents."""
    a = []
    for i, wh in pieces:
        a += addi(i, None, "a fresh %s: %s it as a reagent" % (wh, took))
    for i, wh in pieces:
        a += [lua("return trtuse(%d)" % i, "the lead puts on %s" % wh), w(1)]
    return a + [w(1)]


def card_windstones():
    items = [(20406, "the cultist disguise's mantle"), (20408, "its cowl"), (20407, "its robe"), (20416, "the Crimson Crest of Beckoning"),
             (20422, "the Medallion of Station"), (20432, "the Duke of Cynders's signet"), (20451, "the Ring of Lordship"), (20447, "Skaldrenox's scepter")]
    pre = [SELF, w(0.5)]
    for i, wh in items:
        pre += addi(i, None, "the stones' reagents and the worn set: %s" % wh)
    setup = setup_core(FB_LESSER, "FALLBACK, setup: the hop to the Lesser Wind Stone, 3.5 yd from it (no game_tele names the place)", pre, None, None, None,
                       clear=("the cultists of the south-west camp, counted", "no friendly NPC stands within 30 yd of the stones"))

    # Disguise: the three robes, the stone's options (WS1)
    a = [lua("return trtuse(20406)", "the lead puts on the mantle"), w(1), lua("return trtuse(20408)", "the cowl"), w(1), lua("return trtuse(20407)", "the robe"), w(2)]
    a += [A({"click": {"object_entry": 180518}}, "the click on the Lesser Wind Stone opens its gossip"), w(1.5)]
    a += lread("g_d", "return trtgossip('d')", "a record: the stone's options and page text (benilla's, unverified)", wait=0.5)
    a += close_gossip()
    c = [E("Crimson Templar", "lua", after="g_d", before="g_de", mn=1,
           quote="WS1: with the disguise worn and the crest held the Lesser stone lists \"Crimson Templar! I hold your crest of beckoning...\" (menu 6540, option 654002, condition 899; rows on both modes, a tolerant substring)")]
    disguise = Step("Disguise", "Disguise: the three robes worn, the Lesser stone lists the Crimson Templar option (WS1)", a, c, timeout=120)

    # Templar: played last. Each summon spell takes the worn disguise as reagents (Spell.dbc: 24744 takes 20406 / 20408 / 20407 / 20416, 24765 takes
    # 20406 / 20408 / 20407 / 20422 / 20432, 24786 takes 20406 / 20408 / 20407 / 20422 / 20451 / 20447; the stone's trigger spell has none, so the core
    # takes the caster's, `Spell.cpp:7319-7334`, worn pieces included), so the stone after a select shows the page of a lead without the disguise
    # (pages 7749 / 7754, condition 887: no aura 24746; w2-20261116-114953: the Greater stone's page 7754 after the Duke). The steps before each select
    # put a fresh set on.
    a = [say(".gm on", "FALLBACK: the hop"), w(1), say(FB_LESSER, "FALLBACK, the hop back to the Lesser Wind Stone, 3.5 yd from it"), w(8)]
    a += clear_acts("ct", "the cultists of the south-west camp that came back, counted", "no friendly NPC stands within 30 yd of the stones")
    a += [SELF, w(0.5)] + wear_set(DISGUISE, "the Royal's select took") + list(GM_OFF) + [w(2)]
    a += [A({"click": {"object_entry": 180518}}, "the click on the Lesser Wind Stone opens its gossip"), w(1.5)]
    a += [mark("ts"), lua("trtSel = GetTime() return trtgsel('Crimson Templar')", "One chooses \"Crimson Templar! I hold your crest of beckoning...\"; the clock of the summon"), w(5)]
    a += lread("tw", "return trtwins(trtSel, { 'tp1', 1, 4.5, 'tp2', 1, 4.5, 'tp3', 1, 4.5, 'tp4', 1, 4.5 })", "a window: one of the summon's four lines heard 1-4.5 s after the select", wait=0.5)
    a += [hold_until("trtSel", 5.5, mx_extra=10, c="select+5.5")] + lread("cm5", "return 'si cm5 inc=' .. tostring(UnitAffectingCombat('player') and true or false)", "the lead is not in combat at 5.5 s (the summon is pacified 7 s)", wait=0.5)
    a += [hold_until("trtSel", 12, mx_extra=10, c="select+12")] + lread("cm12", "return 'si cm12 inc=' .. tostring(UnitAffectingCombat('player') and true or false)", "the lead is in combat at 12 s (8 s: the summon attacks the caster)", wait=0.5)
    a += item_read("ti", 20416, "the Crimson Crest after the choice")
    a += fight2("Crimson Templar", "tp", "tp_first", "tp_kill", 25, "the Crimson Templar", "FALLBACK probe, recorded: the summon is in sight")
    a += kill_read("tk", "Crimson Templar", "the dies-lines of the Crimson Templar since the fight began")
    a += [say(".gm on", "FALLBACK, a visibility refresh: the module's `me->Despawn()` sends no destroy to a lead who stands still, so the stone leaves a player's "
              "stream at his next visibility update; GM mode on and off is that update"), w(1.5), mark("tv")] + list(GM_OFF) + [w(5)]
    c = [wire_seen(15209, "ts", 5, "WS3: the Fire crest's select summons the Crimson Templar 15209 (24744 -> 15209, `si:176-200`)"),
         E("tp1=ok", "lua", any_=["tp2=ok", "tp3=ok", "tp4=ok"], after="tw", before="twe", mn=1,
           quote="WS7: the summon says one of its four lines (10686 / 10694 / 10695 / 10696) 1-4 s after the select (first words, unverified)"),
         E("cm5 inc=false", "lua", after="cm5", before="cm5e", mn=1, quote="WS7: no blow before 7 s: the lead is not in combat at 5.5 s (the summon is pacified)"),
         E("cm12 inc=true", "lua", after="cm12", before="cm12e", mn=1, quote="WS7: at 8 s the summon attacks the caster: the lead is in combat by 12 s"),
         E("go- 180518", "wire", after="tv", within=6, mn=1,
           quote="WS8: the Lesser stone despawned after the summon (`si:268`, `me->Despawn()`): it leaves the stream at the first visibility update after it, here the "
                 "`.gm off` after the fight (GameObject::Despawn sends the despawn anim and no destroy, `GameObject.cpp:2664-2688`; w2-20261116-070449: `go- 180518` "
                 "2.1 s after the next `.gm off`, none in the 55 s before)"),
         item_check("ti", 20416, 0, "WS11: the trigger spell takes the crest (spell data, rows on both modes)"),
         E("tk dies=1", "lua", after="tk", before="tke", mn=1, quote="the summon dies once (one \"dies.\" line)")]
    templar = Step("Templar", "Templar: the Crimson Templar comes, speaks, attacks the caster at 8 s; the stone despawns (WS3, WS7, WS8, WS11)", a, c, timeout=420)

    # Duke
    a = [say(".gm on", "FALLBACK: the hop"), w(1), say(FB_WIND, "FALLBACK, the hop to the Wind Stone 180461, 3 yd from it"), w(8)]
    a += clear_acts("cd", "the cultists around the Wind Stone, counted", "no friendly NPC stands within 30 yd of the stone") + list(GM_OFF) + [w(2)]
    a += [lua("return trtuse(20422)", "the lead puts on the Medallion of Station (aura 24748)"), w(2),
          A({"click": {"object_entry": 180461}}, "the click on the Wind Stone opens its gossip"), w(1.5)]
    a += lread("g_u", "return trtgossip('u')", "a record: the stone's options and page text (benilla's, unverified)", wait=0.5)
    a += [mark("td"), lua("trtSel = GetTime() return trtgsel('Duke of Cynders')", "One chooses \"Duke of Cynders! I hold your signet! Heed my call\""), w(5)]
    a += lread("dw", "return trtwins(trtSel, { 'dk1', 1, 4.5, 'dk2', 1, 4.5, 'dk3', 1, 4.5, 'dk4', 1, 4.5 })", "a window: one of the duke's lines 1-4.5 s after the select", wait=0.5)
    a += gps_read("dg", "The Duke of Cynders", "FALLBACK, a GM read: the duke's place") + gps_dist("dg", -7927.48, 1935.30, hi=4, what="the distance of the duke from the fixed summon spot (-7927.48 1935.30 5.61)")
    a += safe_die("The Duke of Cynders", "dd", "FALLBACK, cleanup, counted: the duke is struck down (a level 61 elite; the lead does not fight him); sent only while he is the target")
    c = [E("Duke of Cynders", "lua", after="g_u", before="g_ue", mn=1, quote="WS1: with the medallion worn and the signet held the Wind Stone lists \"Duke of Cynders! I hold your signet! Heed my call\" (option 654202, condition 907; rows on both modes)"),
         wire_seen(15206, "td", 5, "WS4: the signet's select summons the Duke of Cynders 15206 (24765 -> 15206, `si:176-200`)"),
         E("si dg ok", "lua", after="dg", before="dge", mn=1, quote="WS6: the duke stands within 4 yd of the fixed summon spot (-7927.48 1935.30 5.61) (`si:211-238`)"),
         E("dk1=ok", "lua", any_=["dk2=ok", "dk3=ok", "dk4=ok"], after="dw", before="dwe", mn=1, quote="WS7: the duke says one of his four lines (10801-10804) 1-4 s after the select (first words, unverified)")]
    duke = Step("Duke", "Duke: the Wind Stone summons the Duke of Cynders at its fixed spot (WS4, WS6)", a, c, timeout=200)

    # Royal
    a = [say(".gm on", "FALLBACK: the hop"), w(1), say(FB_GREAT, "FALLBACK, the hop to the Greater Wind Stone 180466, 3.5 yd from it"), w(8)]
    a += clear_acts("cr", "the cultists around the Greater stone, counted", "no friendly NPC stands within 30 yd of the stone")
    a += [SELF, w(0.5)] + wear_set(DISGUISE + [(20422, "the Medallion of Station (aura 24748)")], "the Duke's select took") + list(GM_OFF) + [w(2)]
    a += [lua("return trtuse(20451)", "the lead puts on the Ring of Lordship (aura 24782)"), w(2),
          A({"click": {"object_entry": 180466}}, "the click on the Greater Wind Stone opens its gossip"), w(1.5)]
    a += lread("g_r", "return trtgossip('r')", "a record: the stone's options and page text (benilla's, unverified)", wait=0.5)
    a += [mark("tr"), lua("trtSel = GetTime() return trtgsel('Skaldrenox')", "One chooses \"Skaldrenox! I hold your scepter...\""), w(5)]
    a += safe_die("Prince Skaldrenox", "rd", "FALLBACK, cleanup, counted: the royal is struck down (the lead does not fight him); sent only while he is the target")
    c = [E("Skaldrenox", "lua", after="g_r", before="g_re", mn=1, quote="WS1: with the ring worn and the scepter held the Greater stone lists \"Skaldrenox! I hold your scepter...\" (option 654302, condition 915; rows on both modes)"),
         wire_seen(15203, "tr", 5, "WS5: the scepter's select summons Prince Skaldrenox 15203 (24786 -> 15203, `si:176-200`)")]
    royal = Step("Royal", "Royal: the Greater Wind Stone summons Prince Skaldrenox (WS5)", a, c, timeout=200)

    setup.actions.append(mark("ai"))
    steps = finish(setup, [disguise, duke, royal, templar])
    add("si-windstones", "Wind-Stones", "Silithus: the wind stones' gossip, the Crimson Templar's summon, the Duke and the royal (WS1, WS3-WS8, WS11)", steps, 420, SETUP_WHY, [
        "Lead faction: One (Alliance): the stones are hostile to all. Measures WS1, WS3-WS8 and WS11 (SHEET 5.1: Setup; Disguise; Duke; Royal; Templar: the Templar is played last). "
        "THE WORN SET IS A REAGENT: each summon spell takes the worn disguise (and the medallion, the ring, the crest, the signet or the scepter) as its reagents "
        "(Spell.dbc 24744 / 24765 / 24786; the stone's trigger spell has none, so the core takes the caster's, worn pieces included, `Spell.cpp:7319-7334`); "
        "the lab's Greater stone after the Duke showed the page of a lead without the disguise (page 7754, condition 887: no aura 24746, w2-20261116-114953), "
        "so Royal and Templar add a fresh set (a FALLBACK `.additem`) and the lead puts it on before the click. W2: the stones are objects (no AI class), so W2 is the summons' existence: `seen 15209` / `seen 15206` / `seen 15203` on the C++ worlds, none on the rows. "
        "SPOTS: the SHEET's spot (-7935 1925) is 85 yd from the Lesser stone (180518 stands at (-7842.69 1902.40 5.73), the Wind Stone 180461 at (-7928.46 1938.13 5.76), the Greater 180466 at (-7898.39 1891.27 9.23)), so each step hops to 3-3.5 yd from its own stone. "
        "RUN ORDER ON ONE WORLD: free, but each stone stays inert or gone until its respawn (Lesser 300 s, Wind 900 s, Greater 10800 s): a rerun on the same world waits that long or takes another camp. The stone's despawn (WS8) is read at the visibility update after the Templar's fight (a FALLBACK `.gm on` / `.gm off`): `me->Despawn()` sends no destroy to a lead who stands still. CONSOLE: none expected. The stones' page for a lead without the disguise (menus 6540 / 6542 / 6543, pages 7744 / 7749 / 7754) runs gossip script 6540, which activates the trap 180502 within 10 yd; the two traps stand on every world, so no `FindScriptTargets ... id 6540 (target_param1: 180502)` red is expected (the card's lead is disguised at every click; an undisguised lead at the Lesser stones 180461 and 180466 now meets Abyssal Punishment 24803, as at the other ten). "
        "FALLBACKs: the hops, god mode, `.additem` of the worn set and the reagents, the clear of the camps by `.aoedamage` (counted, nothing friendly near), `.die` on the Duke and the royal (counted; picked in a chunk of their own and sent only while each is the target, so a rows world with no summon strikes nothing). The choices, the equipping, the clicks and the fight with the Crimson Templar "
        "(a swing loop with a named `.aoedamage` FALLBACK) are the lead's own, GM off. "
        "KNOWN FAILS: the rows package 20261118350000 writes the stones (watch, summon, pacify, face, line, attack, despawn), and the rows update 20261118510000 starts the watch a map update later, once the summon spell's aura is on the lead. "
        "Templar is judged on both modes: the rows update 20261118620000 (core batch 3e) summons the Templar pacified for 7 s by the summon step itself, as the C++ (the summon's pacify timer, `silithus.cpp:238`), and retires the earlier flag bridge; the stone despawn is `Despawn()` alone, as `silithus.cpp:266`. "
        "The loot recipient is not judged (open, core request 1). "
        "Module defect 1 (raw pointers) and the unspawned-stone path (WS9) have no player way. About 7 min."],
        {})


def cast(spell, entry, after, within, quote, mn=1):
    return E("start %d by %d" % (spell, entry), "wire", any_=["spell %d by %d" % (spell, entry)], after=after, within=within, mn=mn, quote=quote)


# ---------------------------------------------------------------------------------------------------------------------------------------- si-solenor
def card_solenor():
    # Nelson walks a loop far from his spawn: the hop 8 yd from the spawn found him 150.6 yd away on w1-20261116-070336 and not streamed at all on
    # w2-20261116-070227 ("creature 43224 not streamed within 5 s"), so the hop goes onto him where he stands now. `.go creature` takes the live spot
    # only when the GM is on the creature's map already (`Commands.cpp:9280-9285`, else the database spawn): sent from map 0 it landed on the spawn,
    # 230 yd from Nelson (w2-20261116-110239), so the first hop is to his spawn on map 1 and the second onto him
    pre = [say(".go creature %d" % NELSON_GUID, "FALLBACK, setup: the hop onto Nelson the Nice where he stands now (on his map, `.go creature` takes his live spot)"), w(5)]
    pre += quest_add(7636, "7636 is put on the lead and left incomplete: the module lists the option while it is incomplete (`si:545-556`)")
    setup = setup_core(FB_NELSON, "FALLBACK, setup: the hop to Nelson the Nice's spawn on his map (Silithus), the first of two (no game_tele names the place)", pre, None, NELSON,
                       "Nelson the Nice: alive, within 11 yd of the lead")

    a = dlg("n", NELSON, NELSON_GUID)
    pa, pc = aiw2(CLS_SOL, "Nelson the Nice", "CreatureEventAI: no module class on the rows (the census rows 9026012-9026014 run on 14536 / 14530 once `ai_name` is EventAI)", NELSON)
    c = [E("Show me your real face", "lua", after="g_n", before="g_ne", mn=1,
           quote="SO2: with 7636 incomplete Nelson's page lists \"Show me your real face, demon.\" (`si:545-556`)")]
    option = Step("Option", "Option: Nelson's page lists \"Show me your real face, demon.\" (SO2)", a + pa, c + pc, timeout=120)

    a = dlg("u", NELSON, NELSON_GUID)
    a += [mark("us"), lua("trtSel = GetTime() return trtgsel('real face')", "One chooses \"Show me your real face, demon.\"; the clock of the change"), w(1.5)]
    a += pick_unit(NELSON) + npcinfo("uf", "FALLBACK, a GM read: Nelson's npc flags one second after the select")
    a += [hold_until("trtSel", 10.5, mx_extra=10, c="select+10.5")] + lread("sv", "return trtvis('Solenor the Slayer')", "a record, not judged: Solenor in sight at 10.5 s (the Cleaner may already have removed him)", wait=0.5)
    c = [E("npcFlags: 0.", "chat", after="uf", before="ufe", mn=1,
           quote="SO3: the select closes the gossip and Nelson stands with no npc flags one second later (`si:355-370`)"),
         cast(23272, 14530, "us", 14, "SO4: Solenor casts Soul Flame 23272 within 2 s of the change (`si:502`)")]
    sol = esc(SOLENOR)
    a += [A({"melee": True}, "One holds melee with the selected Solenor as a player does: turned to him and within reach"), w(1),
          until("TargetByName('%s', true) if not (UnitExists('target') and UnitName('target') == '%s') then return true end trtfg({'%s'}, nil) return false" % (sol, sol, sol),
                every=0.5, mx=60, face=True,
                c="One swings at Solenor (a non-hunter's aggro: `si:383-391` calls DemonDespawn) until he is gone; the swing starts only within 9.9 yd, at most 30 s"),
          A({"melee": False}, "the melee hold ends"), w(1)]
    a += [hold_until("trtSel", 40, mx_extra=10, c="select+40: the module despawns Solenor at once on a non-hunter's aggro (`si:391`), so the Cleaner stands within seconds of the first blow")]
    a += safe_die(CLEANER, "cd", "FALLBACK, cleanup, counted: The Cleaner is struck down so the rerun starts clean; sent only while it is the target (a rows world has no Cleaner)")
    c += [wire_seen(14503, "us", 38, "SO5: a non-hunter in the fight: The Cleaner 14503 comes (`si:391`, `DemonDespawn` `si:412-439`)"),
         E("gone 14530", "wire", after="us", within=38, mn=1, quote="SO5: Solenor despawns when the Cleaner comes (`si:412-439`)")]
    unmask = Step("Unmask", "Unmask: the select stops Nelson; Solenor appears, casts Soul Flame and The Cleaner ends the fight (SO3, SO4, SO5)", a, c, timeout=200)

    steps = finish(setup, [option, unmask])
    add("si-solenor", "Solenor", "Silithus: Nelson the Nice unmasks as Solenor the Slayer and The Cleaner ends a non-hunter's fight (SO2-SO5)", steps, 200, SETUP_WHY, [
        "Lead faction: One (Alliance): the quest 7636 is neutral. Measures W2 (the AI class on Nelson), SO2, SO3, SO4 (Soul Flame 23272) and SO5 (SHEET 5.1: Setup; Option; Unmask; Spells; Cleaner), cut to Option; Unmask (the Cleaner clauses sit in Unmask: a wire window cannot leave the step that sets its mark, and The Cleaner comes within seconds of Solenor). "
        "SHEET POINTS NOT FOLLOWED: the SHEET has One swing at Solenor and judge Creeping Doom 23589 at 3-7 s; but a non-hunter's `Aggro()` calls `DemonDespawn()` at once (`si:383-390`), which summons The Cleaner and force-despawns Solenor, so the fight is over before any such cast; "
        "the card judges Soul Flame 23272 (cast on the change, `si:502`, 150 ms after the reset) and the Cleaner only. The lead swings at Solenor from 10.5 s (face, then the swing within 9.9 yd) "
        "until he is gone: a non-hunter's blow is what calls DemonDespawn, and a sight aggro is not certain while both stand still. Should Solenor take the lead by sight inside the 150 ms "
        "before Soul Flame, the Cleaner comes first and SO4 is red for a race, not a defect: the lab reads the order on the wire (a lab check). A level 60 hunter seat is not in the lab's party. "
        "Nelson walks a loop of more than 150 yd: the Setup hops to his spawn on map 1 first and then onto him by `.go creature 43224` (his live spot: the command takes it only on the creature's own map, `Commands.cpp:9280-9285`; from map 0 the lab's hop landed on the spawn, 230 yd from him, w2-20261116-110239), and every click follows him into reach first (the client's NPC service range is 5.56 yd). "
        "RUN ORDER ON ONE WORLD: Nelson walks his loop and is Nelson again after Solenor is gone; the Cleaner step removes The Cleaner with a counted `.die`; leave 2 minutes before a rerun on the same world. "
        "FALLBACKs: the hop, god mode, `.quest add 7636` (the core's `.quest add` checks no class), the Cleaner's `.die` (sent only while The Cleaner is the target). The dialog, the option, the swing and the reads are the lead's own, GM off. "
        "KNOWN FAILS: none. No step judges the guardians, another hunter, the Fright hold or 5.0 yd until the core requests land; SO8 has no hunter seat. "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "About 3 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-colossus
def card_colossus():
    pre = [lua("return trtwe()", "the war effort reply is armed"), say(".wareffort info", "FALLBACK, a GM read: the war effort's stage before the card"), w(3)]
    pre += lread("we0", "if trtWeStage == nil then return 'si we0 noread' end if trtWeStage ~= 0 then return 'si we0 off stage=' .. trtWeStage end "
                 "return 'si we0 ok stage=' .. trtWeStage", "the stage: the card moves the war effort to BATTLE (9) and Restore puts it back to COLLECTION (0), so only 0 can be put back", wait=0.5)
    pre += [mark("hv"), say(".variable 30055 0", "FALLBACK, a GM read: the hive reward variable (a value of 0 reads it)"), w(2), mark("hve")]
    pc = [E("si we0 ok", "lua", after="we0", before="we0e", mn=1, premise=True,
            quote="the war effort's stage is COLLECTION (0): the card sets BATTLE (9) for the fight and Restore sets 0 back (`.wareffort setstage`, `Commands.cpp:19181-19192`); "
                  "another stage could not be put back as it was; otherwise cannot judge"),
          E("Not found variable 30055", "chat", any_=["Variable 30055 value is 0", "Variable 30055 value is 8"], after="hv", before="hve", mn=1, premise=True,
            quote="the hive reward variable 30055 holds no colossus bit (unset, 0 or the card's own restore value 8): a bit 1 left by an earlier kill would start event 62 without this card's kill; otherwise cannot judge")]
    setup = setup_core(FB_ASHI, "FALLBACK, setup: the hop 15 yd west of Colossus of Ashi's spawn, open sand (no game_tele names the place)", pre, pc, None, None)

    a = [say(".gm on", "FALLBACK: a GM is not aggroed while the event spawns the colossus; One stays GM until the Smash step pulls"), w(1), mark("sp"),
         say(".wareffort setstage 9", "FALLBACK: the war effort's BATTLE stage (9), the stage that requires event 65 \"AQ War - Spawn of Crystals\": the command runs "
                                      "the game event update at once, which enables and starts 65 (`he:1132-1165`, `he:1395-1470`); at stages 0-8 the next update stops a "
                                      "hand-started 65 within a minute (lab: the colossus went 57 s after its spawn), too soon for the 60 s smash"), w(10)]
    a += pick_unit(ASHI)
    pa, pc = aiw2(CLS_COL, "Colossus of Ashi", "CreatureEventAI: the module's class is not on the rows", ASHI)
    a += pa
    a += lread("co2", "return trtyes('ashi')", "a read of the monster-say record: the zone line was heard", wait=0.5)
    c = [wire_seen(15742, "sp", 10, "CO1: event 65, started by the war effort's BATTLE stage, spawns Colossus of Ashi 15742 (`creature` 112006, `game_event_creature` 112006 / 65; rows on both modes)"),
         E("saidashi=yes", "lua", after="co2", before="co2e", mn=1,
           quote="CO2: the constructor sends \"Colossus of Ashi breaks free of its cocoon beneath Hive'Ashi.\" to the whole zone as a monster emote (`si:700-712`, MonsterScriptToZone with "
                 "CHAT_MSG_MONSTER_EMOTE; text unverified); the rows send nothing (D8)")] + pc
    spawn = Step("Spawn", "Spawn: event 65 brings Colossus of Ashi, who says the zone line (CO1, CO2)", a, c, timeout=120)

    a = [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtPull = nil "
             "return 'si pull armed combat=' .. ((UnitAffectingCombat('player') and 'yes') or 'no')", "armed; One is out of combat (GM on) before the pull"),
         say(".gm off", "One is a player again: the colossus 15 yd off aggroes him at once (the lab: its attack 0.8 s after `.gm off`)"),
         until("if trtPull == nil and UnitAffectingCombat('player') then trtPull = GetTime() end return trtPull ~= nil", every=0.25, mx=60, mk="pull",
               c="the mark is the colossus's aggro on One, read as One's combat flag: its smash timer runs only while it has a victim (`si:749-752`)"),
         say(".gm visible on", "One is visible"), w(1),
         pick(ASHI, every=0.5, mx=16), w(0.5),
         A({"melee": True}, "One holds melee with the selected colossus as a player does"),
         lua("return 'si pull stamped ' .. ((trtPull and string.format('%.1f', GetTime() - trtPull)) or 'none')", "the pull's clock, recorded: seconds since the aggro"),
         until("trtfg({'Colossus of Ashi'}, 400, true) return trtPull ~= nil and GetTime() - trtPull >= 72", every=0.5, mx=300, face=True,
               c="One keeps fighting while the colossus's timers run (a god-mode lead; no FALLBACK blow in this step)"),
         A({"melee": False}, "the melee hold ends"), w(1)]
    a += wins("sm", "trtPull", [("smash1", 58, 63), ("smash2", 63, 68)], "the windows of the two smash emotes, from the pull")
    c = win_checks("sm", [("smash1", 58, 63), ("smash2", 63, 68)],
                   ["CO3: \"Colossus begins to cast Colossus Smash\" 58-63 s after the pull (`si:750-776`: 60 s of combat; text unverified); rows on both modes",
                    "CO3: \"Colossus lets loose a massive attack\" 5 s after it, 63-68 s (text unverified)"])
    c.append(cast(26167, 15742, "pull", 70, "CO3: Colossal Smash 26167 is cast within 70 s of the pull (`si:750-776`)"))
    smash = Step("Smash", "Smash: 60 s after the pull the colossus announces and casts Colossal Smash (CO3)", a, c, timeout=300)

    # Colossal Smash throws the lead 225-270 yd (w2: i1-20261116-114528 landed at (-6759 1127), the colossus at (-6580 992); i3-20261116-114531 at
    # (-6789 1094)): out of the client's 60 yd death-log range on C++ (no "dies." line though the kill set the hive bit) and out of sight on the rows
    # (`gone 15742`, the pick found nothing), so the lead hops back onto the colossus first (`.go creature` on the same map takes its live spot).
    # The smash comes twice: at 60 s of combat, then 10 s after it (`si:754-763`: the timer 10000 after the first, 60000 after the second), each with the
    # 5 s cast of the emotes. The second throw lands about 75 s after the pull, after the Smash step's 72 s: a hop before it was thrown off again
    # (i1-20261116-153133, i3-20261116-153154: `kd dies=1` 0x), so Death waits for pull+80 first
    a = [until("return trtPull ~= nil and GetTime() - trtPull >= 80", every=0.5, mx=30,
               c="pull+80: the second Colossal Smash (cast at 70 s, `si:754-763`, the throw 5 s later) has thrown the lead before the hop back"),
         say(".go creature %d" % ASHI_GUID, "FALLBACK: the hop back onto the colossus after the smash threw the lead off (the live spot, same map)"), w(3),
         lua("trtKd0 = trtDie['Colossus of Ashi'] or 0 return 'si kd armed'"), pick(ASHI, every=0.5, mx=16), w(0.5)]
    a += safe_die(ASHI, "ck", "FALLBACK, the kill, counted: a raid boss's health is not the subject; the death is (sent only while the colossus is the target)")
    a += kill_read("kd", "Colossus of Ashi", "the dies-lines of the colossus since the pull")
    a += [mark("ev"), say(".event 62", "FALLBACK, a GM read: the info of event 62 \"Ashi\"; \" [active]\" marks it running"), w(2), mark("eve")]
    a += [mark("hb"), say(".variable 30055 0", "FALLBACK, a GM read: the hive reward variable after the kill (a value of 0 reads it)"), w(2), mark("hbe")]
    c = [E("kd dies=1", "lua", after="kd", before="kde", mn=1, quote="CO5: the colossus dies once (one \"dies.\" line)"),
         E("Variable 30055 value is 1", "chat", any_=["Variable 30055 value is 9"], after="hb", before="hbe", mn=1,
           quote="CO5: its death ORs Ashi's bit 0x01 into the hive reward variable 30055 (`si:779-800`, WAR_EFFORT_ASHI_REWARD `HardcodedEvents.h:326`): 1, or 9 over the card's "
                 "own restore value 8 (`Commands.cpp:13580-13605` replies \"Variable %u value is %u\"); rows on both modes"),
         E("[active]", "chat", after="ev", before="eve", mn=1,
           quote="CO5: its death ORs the hive bit into the war effort variable and forces the update: event 62 runs (`si:779-800`, `he:1522-1539`; the reply text is unverified); rows on both modes since update 20261118400000")]
    death = Step("Death", "Death: the colossus dies and event 62 starts (CO5)", a, c, timeout=120)

    a = [say(".variable 30055 8", "FALLBACK, restore: the hive reward variable holds no colossus bit again (bits 1 / 2 / 4 are the colossi, `he:1522-1539`; the command "
                                  "writes only a nonzero value, so 8, a bit nothing reads, stands for none): the war effort's next update starts no hive event"), w(1)]
    a += [say(".wareffort setstage 0", "FALLBACK, restore: the war effort is COLLECTION (0) again; its update stops and disables 65 and the other BATTLE events "
                                        "and starts the COLLECTION ones (`he:1395-1470`)"), w(2),
          say(".event stop 62", "FALLBACK, restore: event 62 is stopped (no stage holds it, `he:1522-1539`)"), w(1), mark("r1"),
          say(".event 62", "FALLBACK, a GM read: event 62 is no longer active"), w(2), mark("r1e"), mark("r2"),
          say(".event 65", "FALLBACK, a GM read: event 65 is no longer active"), w(2), mark("r2e")]
    c = [F("[active]", "chat", after="r1", before="r1e", quote="restore: event 62 is stopped again (the reply carries no \" [active]\")"),
         F("[active]", "chat", after="r2", before="r2e", quote="restore: event 65 is stopped again by the COLLECTION stage (the reply carries no \" [active]\")")]
    restore = Step("Restore", "Restore: the war effort back to COLLECTION, event 62 stopped", a, c, timeout=90)

    steps = finish(setup, [spawn, smash, death, restore])
    add("si-colossus", "Colossi", "Silithus: Colossus of Ashi from event 65, its zone line, Colossal Smash and the hive event on its death (CO1-CO3, CO5)", steps, 330, SETUP_WHY, [
        "Lead faction: One (Alliance): the colossus is hostile to all. Measures W2 (the class on the colossus), CO1, CO2, CO3 and CO5 (SHEET 5.1: Setup; Spawn; Smash; Death; Restore). "
        "RUN ORDER ON ONE WORLD: the card runs with --trt-owns-world alone on its world (no other card on the world; i1 / i3 by default, any lab world, Linux or Windows): it moves the world's war effort stage and the hive variable. "
        "RESTORE (what and how): the card sets the war effort to BATTLE (9, `.wareffort setstage 9`), the stage whose update enables and starts event 65 itself "
        "(`he:1132-1165`, `he:1395-1470`), and the kill starts event 62 (Ashi's bit; 63 / 64 belong to the other colossi and are not touched); "
        "Restore clears the hive bit first (`.variable 30055 8`: no colossus bit), sets the stage back to COLLECTION (0), whose update stops and disables 65 and the "
        "other BATTLE events and starts the COLLECTION ones again, stops 62, and reads that 62 and 65 are no longer active; the colossus's corpse despawns with its event. "
        "What stays: the variable 30055 at 8 instead of unset (the command writes only a nonzero value; 8 is a bit nothing reads, and Setup's premise accepts it) "
        "and the stage transition time (`setstage` writes it, `Commands.cpp:19181-19192`; COLLECTION does not read it). "
        "The module's comment says the bit is not saved, but `SetSavedVariable` with no third argument defers the save (the next save tick writes it), "
        "so a kill's bit survives a world restart and would start event 62 on every war effort update: that is why Restore clears it and Setup reads it. "
        "WHY THE STAGE: at stages 0-8 event 65 is not required, so the next game event update stops a hand-started 65 (`he:1395-1470`); the lab saw the colossus go "
        "57 s after its spawn at stage 0 (wire \"attack stop by 15742\", then \"gone 15742\"), before the 60 s smash. Setup reads the stage (`.wareffort info`) and "
        "judges only from COLLECTION (0), the stage Restore can put back. "
        "THE PULL: the colossus's smash timer runs only while it has a victim (`si:749-752`), so the pull is its aggro on One, read as One's combat flag polled every 0.25 s from "
        "`.gm off` in the Smash step. The swing starts within 28 yd: the melee hold stands One at the colossus's melee reach (10.8 yd in the lab), beyond the 9.9 yd of a plain fight, "
        "where the lab's One never swung. "
        "FALLBACKs: the hop, god mode, the war effort and variable reads, `.gm on` until the pull, the stage, the hop back onto the colossus (`.go creature 112006`) and the kill by `.die` "
        "(counted, sent only while the colossus is the target), the restore. "
        "THE HOP BACK: Colossal Smash throws the lead 225-270 yd (the lab: i1-20261116-114528, i3-20261116-114531), beyond the client's 60 yd death-log range and on the rows out of "
        "sight, so Death first hops back onto the colossus's live spot, and only from 80 s after the pull: the smash comes twice, at 60 s and 10 s later (`si:754-763`), "
        "and a hop before the second throw (about 75 s) was thrown off again (i1-20261116-153133, i3-20261116-153154: Death red, `kd dies=1` 0x). "
        "The pull and the 72 s of melee are the lead's own (a god-mode lead; no FALLBACK blow in the first 400 s). "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "KNOWN FAILS: none. The rows package 20261118290000 writes the smash pairs and the hive bit (for every value 0-15 of 30055 since update 20261118540000, so 9 over the restore's 8, as the C++), and 20261118400000 the zone line (CO2) and the forced events update "
        "at the death (event 62 at the next world tick), so Spawn and Death are judged on i3 / w1 too. "
        "CO4 (evade) has no player way. About 5.5 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-larksbane
SHOW = [("10762", 4), ("10829", 13), ("10830", 20), ("10831", 31), ("10832", 40), ("10833", 51), ("10836", 62), ("10837", 71), ("10838", 74),
        ("10839", 78), ("10840", 90), ("10841", 99), ("10842", 108), ("10843", 120), ("10844", 132), ("10845", 144), ("10846", 156), ("10847", 168),
        ("10848", 180), ("10849", 189), ("10850", 192), ("10851", 204), ("10852", 213)]


def card_larksbane():
    pre = quest_add(8315, "8315 is put on the lead (its chain 8314 is rewarded by the card's setup)") + addi(20465, None, "the quest item that completes 8315")
    setup = setup_core(FB_LARK, "FALLBACK, setup: the hop into Cenarion Hold's tent, 6 yd from Geologist Larksbane (no game_tele names the place)", pre, None, LARK,
                       "Geologist Larksbane: alive, within 11 yd of the lead")
    pa, pc = aiw2(CLS_LAR, "Geologist Larksbane", "CreatureEventAI: the module's class is not on the rows", LARK)
    a = dlg("l", LARK, LARK_GUID) + pa + npcinfo("fl0")
    ta = turnin_acts(QT_CALL, "8315 \"The Calling\"", mk="rew")
    ta.insert(1, lua("trtRw = GetTime() return 'si rw stamped'", "the turn-in's clock: this chunk runs right after the tick that pressed the reward"))
    a += ta + pick_unit(LARK) + npcinfo("fl1")
    c = pc + [E("npcFlags: 3.", "chat", after="fl0", before="fl0e", mn=1, premise=True, quote="Larksbane stands with the gossip and quest giver flags (`npcFlags: 3.`) before the turn-in; otherwise an earlier run left him running"),
              E("npcFlags: 0.", "chat", after="fl1", before="fl1e", mn=1, quote="LA1: the reward takes his giver and gossip flags (`si:854-880`); rows on both modes"),
              E("go+ 180514", "wire", after="rew", within=6, mn=1, quote="LA1: the reward summons the crystals 180514 (`si:854-880`)"),
              E("go+ 210342", "wire", after="rew", within=6, mn=1, quote="LA1: and the crystal 210342")]
    turn = Step("Turn-in", "Turn-in: the reward takes Larksbane's flags and summons the crystals (LA1)", a, c, timeout=180)

    items = [(k, t - 3, t + 5) for k, t in SHOW]
    a = [hold_until("trtRw", 218, mx_extra=40, c="the show runs 230 s: the hold is to 218 s after the turn-in")]
    a += wins("sh", "trtRw", items, "the windows of the show's 23 lines from the turn-in (Larksbane, timers of `si:880-1060`; the first words are unverified)")
    a += lread("so", "return trtord('show', { %s })" % ", ".join("'%s'" % k for k, t in SHOW), "the lines came in the module's order", wait=0.5)
    qs = ["LA2: Larksbane says line %s at %d s (-3 / +5 s window; `si:880-1060`; first words unverified); rows on both modes" % (k, t) for k, t in SHOW]
    c = win_checks("sh", items, qs) + [E("ord show=ok", "lua", after="so", before="soe", mn=1, quote="LA2: the lines come in the module's order")]
    show = Step("Show", "Show: the 23 lines of Larksbane's account, each in its window (LA2)", a, c, timeout=420)

    a = [mark("b0"), hold_until("trtRw", 245, mx_extra=40, c="the show's last timers and the crystals' end")]
    a += wins("bs", "trtRw", [("10853", 213, 221), ("10854", 217, 225)], "Baristolth's emote and line, from the turn-in")
    c = win_checks("bs", [("10853", 213, 221), ("10854", 217, 225)],
                   ["LA3: Baristolth shifts uncomfortably at 216 s (`si:1060-1080`: case 25; the text is unverified); rows on both modes",
                    "LA3: and says \"When the time is right, my lady...\" 4 s later"]) + [
        E("go- 180514", "wire", after="b0", within=24, mn=1, quote="LA4: the crystals are deleted at the show's end (`si:1080-1095`, case 27 at 225 s); rows on both modes")]
    bari = Step("Baristolth", "Baristolth: his emote and his line close the show (LA3)", a, c, timeout=300)

    a = [hold_until("trtRw", 245, mx_extra=40, c="the end of the show")] + pick_unit(LARK) + npcinfo("fl2")
    c = [E("npcFlags: 3.", "chat", after="fl2", before="fl2e", mn=1, quote="LA4: Larksbane has his flags back (`npcFlags: 3.`)")]
    end = Step("End", "End: the crystals go and Larksbane has his flags back (LA4)", a, c, timeout=360)

    steps = finish(setup, [turn, show, bari, end])
    add("si-larksbane", "The-Calling", "Silithus: Geologist Larksbane's account after the turn-in of The Calling (LA1-LA4)", steps, 330, SETUP_WHY, [
        "Lead faction: One (Alliance): the Calling chain has no race mask. Measures W2 (his class), LA1-LA4 (SHEET 5.1: Setup; Turn-in; Show; Baristolth; End). "
        "RUN ORDER ON ONE WORLD: the show takes 230 s with Larksbane's flags off; a second run on the same world waits until his flags are back (the End step reads it); si-romankhan (event 9208) shares no NPC with this card. "
        "FALLBACKs: the hop, god mode, `.quest add 8315`, `.additem 20465`. The dialog and the turn-in are the lead's own, GM off. "
        "The windows run from the turn-in (the clock is set by the chunk right after the tick that pressed the reward); each line's window is its timer sum (`si:880-1060`, "
        "checked line by line) -3 s to +5 s, the late side for the up to one AI tick each of the 23 steps can add. "
        "KNOWN FAILS: none. The rows package 20261118290000 writes the show (D9): the flags taken at the reward and given back at its step 28, the 23 lines, "
          "Baristolth's emote and the crystals, so every step is judged on i3 / w1 as on the C++ worlds; End now judges the flags the rows give back. "
          "The windows' -3 / +5 s already hold the one AI tick of drift both modes share. "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "

        "MODULE FIX NOT JUDGED: item 6 (a reset mid-show orphans the crystals) has no player way (the show cannot be cut), so no step judges it; it stays an open module fix, never accepted. About 5.5 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-romankhan
def card_romankhan():
    pre = addi(20464, None, "the Glyphs of Calling that start event 9208 (a player's item)")
    setup = setup_core(FB_ROMAN, "FALLBACK, setup: the hop to the Bones of Grakkarond, 5 yd from their spell focus (no game_tele names the place)", pre, None, None, None,
                       clear=("the silithid around the Bones, counted", "no friendly NPC stands within 30 yd of the Bones"))

    # the Glyphs' spell 24815 has a cast time: the lab saw its start 0.1 s after the use, its go 9.7 s later and the overlords 12 s after the use
    # (w2-20261116-110523), so the window runs 20 s from the use and the step waits 15 s
    a = [mark("gl"), lua("return trtuse(20464)", "the lead uses the Glyphs of Calling (a player's right-click)"), w(15)]
    c = [wire_seen(15286, "gl", 20, "RK1: event 9208 summons the overlord 15286 at the end of the Glyphs' cast (`event_scripts` 9208; rows on both modes)"),
         wire_seen(15288, "gl", 20, "RK1: and 15288"), wire_seen(15290, "gl", 20, "RK1: and 15290")]
    glyphs = Step("Glyphs", "Glyphs: the Glyphs of Calling bring the three overlords (RK1)", a, c, timeout=120)

    ovl = "{ %s }" % ", ".join("'%s'" % esc(n) for n in OVERLORDS)
    # the overlords stand 45-59 yd from the Bones (event 9208: 15286 at (-7258.5 828.2), 15288 at (-7223.8 820.8), 15290 at (-7268.3 878.3)), beyond a 30 yd
    # blow: the lab's lead struck nothing for 40 s (w2-20261116-110523). One walks to (-7250 850), 23-39 yd from all three and 59 yd from Roman'khan's spot
    # (-7307.9 838.7), and the blow reaches 50 yd: the three fall inside the client's 60 yd death-log range and Roman'khan stays out of the blow
    a = [mark("ov0")] + legs(((-7250, 850), "the lead walks 37 yd south-west from the Bones, among the three overlords (open sand)")) + \
        [lua("trtOv0 = trtds(%s) trtAoe = nil return 'si ov armed'" % ovl),
         until("if trtds(%s) - trtOv0 >= 3 then return true end if GetTime() - (trtAoe or 0) >= 8 then trtAoe = GetTime() SendChatMessage('%s', 'SAY') end return false" % (ovl, AOE_OV),
               every=1, mx=40, mk="ovk", c="FALLBACK, the overlords: the named `%s` every 8 s until three dies-lines of the overlords' names are read (the lead does not fight them; "
                                         "the silithid that fall to the same blow are not counted)" % AOE_OV),
         w(12)]
    a += lread("ov", "return 'si ov dies=' .. tostring(trtds(%s) - trtOv0)" % ovl, "the dies-lines of the three overlords, by their names", wait=0.5)
    c = [E("ov dies=3", "lua", after="ov", before="ove", mn=1, quote="RK1: three \"dies.\" lines of the overlords' names (Xil'xix 15286, Aluntir 15288, Arakis 15290; creature_template)"),
         wire_seen(14862, "ov0", 90, "RK1: then Emissary Roman'khan 14862 comes (`generic_scripts` 920802; rows on both modes)")]
    over = Step("Overlords", "Overlords: the three overlords die and Roman'khan comes (RK1)", a, c, timeout=180)

    pa, pc = aiw2(CLS_ROM, "Emissary Roman'khan", "CreatureEventAI: the module's class is not on the rows", ROMAN)
    a = pa + lread("mn", "return 'si mn mana=' .. tostring(UnitMana('target'))", "the selected emissary's mana", wait=0.5)
    c = pc + [E("mn mana=0", "lua", after="mn", before="mne", mn=1, quote="RK2: his mana is 0 before the pull (`si:1139-1150`); rows on both modes since update 20261118510000 (its SPAWNED row sets mana 0)")]
    emi = Step("Emissary", "Emissary: Roman'khan stands with no mana before the pull (RK2)", a, c, timeout=120)

    # the overlords' stand (-7250 850) is 59 yd from Roman'khan's spot (-7307.9 838.7): the swing tick picks only within CheckInteractDistance 4 (about
    # 30 yd), so it cleared the selection and the first blow never came (w2-20261116-151603, w1-20261116-154810: Spells nelze, `rk_first` never reached).
    # One walks to 16 yd of his spot first (the open sand west of the Bones)
    a = legs(((-7292, 841), "the lead walks 42 yd west from the overlords' stand to 16 yd of Roman'khan's spot (open sand), inside the swing tick's 30 yd pick")) + \
        [pick(ROMAN, every=0.5, mx=16), w(0.5)] + fight2("Emissary Roman'khan", "rk", "rk_first", "rk_kill", 45, "the Emissary", "FALLBACK probe, recorded: the emissary is in sight")
    c = [cast(23772, 14862, "rk_first", 25, "RK3: Wilt 23772 within 25 s of the pull (`si:1211`: 3-5 s); rows on both modes since update 20261118510000"),
         cast(23774, 14862, "rk_first", 35, "RK4: System Shock 23774 within 35 s of the pull (`si:1197`: 8-12 s); rows on both modes since update 20261118510000")]
    spells = Step("Spells", "Spells: Wilt and System Shock after the pull (RK3, RK4)", a, c, timeout=300)

    steps = finish(setup, [glyphs, over, emi, spells])
    add("si-romankhan", "The-Calling", "Silithus: the Glyphs of Calling, the three overlords and Emissary Roman'khan with no mana (RK1-RK4)", steps, 330, SETUP_WHY, [
        "Lead faction: One (Alliance): the glyphs are a neutral item. Measures W2 (his class), RK1-RK4 (SHEET 5.1: Setup; Glyphs; Overlords; Emissary; Spells). "
        "RUN ORDER ON ONE WORLD: the event stands once; Roman'khan dies in the Spells step (the swing loop, FALLBACK `.aoedamage` at 45 s, count recorded); leave the respawn of the overlords between two runs. si-larksbane shares no NPC with this card. "
        "FALLBACKs: the hop, god mode, `.additem 20464`, the clears and the overlords' death by `.aoedamage 100000 50` (counted) from a stand among them that the lead walks to "
        "(23-39 yd from each, inside the client's 60 yd death-log range; Roman'khan's spot 59 yd off, outside the blow). "
        "THE WALK TO ROMAN'KHAN: the swing tick picks only within about 30 yd (CheckInteractDistance 4), so from the overlords' stand it never struck him "
        "(w2-20261116-151603, w1-20261116-154810: `rk_first` never reached); Spells walks the lead to (-7292, 841), 16 yd from his spot, first. "
        "THE GLYPHS' CAST: 24815 has a cast time (the lab: its go 9.7 s after the use, the overlords 12 s after it), so Glyphs reads the overlords 20 s from the use. "
        "THE HOP: the Glyphs of Calling (24815) need spell focus 1346, the Bones of Grakkarond 180505 at (-7219.4, 878.8); the core searches for a focus only within 10 yd of the caster (`Spell.cpp:7426-7430`, whatever the focus's own 35 yd), so One stands 5 yd from it. The earlier hop (-7275, 845) was 65 yd away and the cast failed on both modes (wire \"cast failed 24815 reason 0x5e\", SPELL_FAILED_REQUIRES_SPELL_FOCUS), which turned Glyphs, Overlords and Emissary red. "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "KNOWN FAILS: none. The rows update 20261118510000 writes Roman'khan (mana 0 at the spawn and each evade, Wilt, System Shock, Suffering of Sanity, the 2 % per kill), "
        "so Emissary and Spells are judged on i3 / w1 too, once it is applied; RK1 (Glyphs, Overlords) is rows on both modes. "
        "RK5 / RK6 (full mana needs dead players) have no player way. About 5.5 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-tear
# event 83 "AQ Gate" spawns the three gates (`game_event_gameobject` 66334-66336). Its end_time 2025-01-01 has passed on the lab clock: the war effort
# starts it at every update of stages 0-7 (`he:1132-1150`, `he:1416-1470`), and the core's own loop over the dated events stops it again in the same
# update (`GameEventMgr.cpp:642-665`, CheckOneGameEvent false), so `.event 83` never read " [active]" in the lab (i1 / i3, 2026-11-16) and no gate stood.
# The GM start moves the event's window to now (`GameEventMgr.cpp:92-97`), so it stays.
AQ_GATE_START = [say(".event start 83", "FALLBACK, setup: event 83 \"AQ Gate\" is started so its gates stand (its dated window has passed on the lab clock; the GM start "
                                         "moves the window to now; where it runs already the command only answers so)"), w(2),
                 mark("e83"), say(".event 83", "FALLBACK, a GM read: event 83 runs (\" [active]\")"), w(2), mark("e83e")]
AQ_GATE_PREMISE = E("[active]", "chat", after="e83", before="e83e", mn=1, premise=True,
                    quote="event 83 \"AQ Gate\" runs, so the gates 176146-176148 stand (`game_event_gameobject` 66334-66336 / 83); otherwise the gates cannot be judged")


def card_tear():
    pre = [say(".modify rep 910 3000", "FALLBACK, setup: Brood of Nozdormu standing for the quest chain (the reputation is not the subject)"), w(1)] + \
        quest_add(8305, "8305 is put on the lead (its chain 8303 is rewarded by the card's setup)") + \
        [say(".quest complete 8305", "FALLBACK, a GM line: 8305 is an event quest (SpecialFlags 2) its own start script completes as Anachronos in Tanaris gives it "
                                     "(`quest_start_scripts` 8305, command 7); `.quest add` runs no start script (`Commands.cpp:4110-4150`), so the gaze is completed by hand"), w(1)] + \
        status_read("q0", 8305, "8305 is complete before the Tear")
    pre_chk = [E("Quest ID: 8305 - [COMPLETE]", "chat", after="q0", before="q0e", mn=1, premise=True,
                 quote="8305 is complete on the lead before the click, as its start script leaves it; otherwise the Tear has nothing to take and AN1 cannot be judged")]
    pre += AQ_GATE_START
    pre_chk += [AQ_GATE_PREMISE]
    setup = setup_core(FB_TEAR_C, "FALLBACK, setup: the hop 3 yd from the Crystalline Tear by the Scarab Wall (a type 2 object's click reaches 5.56 yd; no game_tele names the place)", pre, pre_chk, None, None)

    a = [A({"click": {"object_entry": 180633}}, "the click on the Crystalline Tear opens its quest dialog"), w(1.5)] + \
        turnin_acts(QT_MEM, "8305 \"Long Forgotten Memories\"", mk="mem") + status_read("m1", 8305, "8305 after the turn-in")
    c = [E("Rewarded: Yes", "chat", after="m1", before="m1e", mn=1, quote="AN1: the Tear ends 8305 (`gameobject_involvedrelation` 180633 / 8305; rows on both modes)")]
    mem = Step("Memories", "Memories: the Tear takes 8305 (AN1)", a, c, timeout=120)

    a = [A({"click": {"object_entry": 180633}}, "the click on the Crystalline Tear offers 8519"), w(1.5), accept_act(QT_PAWN, "acc", "8519 \"A Pawn on the Eternal Board\""), w(2)]
    a += [lua("trtAcc = trtAcc or GetTime() return 'si acc stamped'", "the accept's clock")]
    a += legs(((TEAR_STAND[0], TEAR_STAND[1]), "the lead steps back 10 yd from the Tear to watch, out of the battle's way (open sand, nothing between)"))
    pa, pc = aiw2(CLS_ANA, "Anachronos the Ancient", "CreatureEventAI: the module's class is not on the rows", ANA, premise=False)
    a += pa
    c = [wire_seen(15381, "acc", 5, "AN2: the accept summons Anachronos 15381 at the Tear (`si:2228-2251`; the rows: start script 8519)"),
         wire_seen(15382, "acc", 8, "AN4: the scene's Fandral Staghelm 15382 (`si:1822-1871`)")] + pc
    acc = Step("Accept", "Accept: 8519 brings Anachronos and the scene (AN1, AN2, AN4)", a, c, timeout=180)

    c = [wire_seen(15423, "acc", 25, "AN6: the battle's Kaldorei infantry 15423 (`si:1640-1680`)"),
         wire_seen(15424, "acc", 25, "AN6: and the Anubisath Conquerors 15424"),
         E("go~ 176146 state", "wire", after="acc", within=250, mn=1, quote="AN5: the gates change state during the scene (`SetupAQGate` `si:1507`)")]
    battle = Step("Battle", "Battle: the Kaldorei army and the Conquerors come; the gates move (AN5, AN6)", [hold_until("trtAcc", 30, mx_extra=20, c="acc+30: the scene is well under way")], c, timeout=300)

    a = [hold_until("trtAcc", 25, mx_extra=20, c="acc+25")] + gps_read("an", ANA, "FALLBACK, a GM read: Anachronos's place") + \
        [lua("if not (trtGOk and trtGX and trtGY) then return 'si an noread' end trtD = math.sqrt((trtGX + 8028.91) ^ 2 + (trtGY - 1538.62) ^ 2) "
             "if trtD <= 10 then return 'si an ok d=' .. string.format('%.1f', trtD) end return 'si an off d=' .. string.format('%.1f', trtD)", "the distance of Anachronos from the Tear"),
         w(1), mark("ane")]
    c = [E("si an ok", "lua", after="an", before="ane", mn=1,
           quote="AN11: Anachronos stands near the Tear (within 10 yd) while his army fights, instead of chasing each infantry himself (`si:1665`, module defect 2); the module fix is merged: green on the C++ worlds")]
    stand = Step("Stand", "Stand: Anachronos stays by the Tear while the army fights (module defect 2)", a, c, timeout=120)

    # the scene ran faster than the sum of its timers: Time Stop at acc+113 and the despawn at acc+249 (i1-20261116-115132), before the old Complete
    # step's own mark at acc+320, so the despawn is read in the Scene step from the accept to the scene's end mark (acc+400)
    c = [cast(25158, 15381, "acc", 330, "AN7: Time Stop 25158 by Anachronos (`si:1892-2087`)"), cast(25159, 15381, "acc", 330, "AN7: and the seal spell 25159"),
         E("gone 15381", "wire", after="acc", before="tend", mn=1, quote="AN9: Anachronos flies off and despawns by the scene's end mark, acc+400 (`si:2200-2208`)")]
    seal = Step("Seal", "Seal: Anachronos casts Time Stop and the seal, then flies off (AN7, AN9)",
                [hold_until("trtAcc", 400, mx_extra=40, c="acc+400: the end of the scene"), mark("tend")], c, timeout=480)

    a = status_read("an8", 8519, "8519 after the scene")
    c = [E("Quest ID: 8519 - [COMPLETE]", "chat", after="an8", before="an8e", mn=1, quote="AN8: the scene ends with `GroupEventHappens(8519)`: the quest is complete on the server (`si:2181`)")]
    comp = Step("Complete", "Complete: 8519 is complete after the scene (AN8)", a, c, timeout=120)

    acc.actions = acc.actions + stand.actions + battle.actions + seal.actions
    acc.checks = acc.checks + stand.checks + battle.checks + seal.checks
    acc.name = "Scene"
    acc.text = "Scene: 8519 brings Anachronos and the battle; he stays by the Tear, casts Time Stop and the seal and flies off (AN2, AN4-AN7, AN9, module defect 2)"
    acc.timeout = 560
    steps = finish(setup, [mem, acc, comp])
    add("si-tear", "Eternal-Board", "Silithus: the Crystalline Tear, Anachronos's scene and the end of A Pawn on the Eternal Board (AN1, AN2, AN4-AN9)", steps, 520, SETUP_WHY, [
        "Lead faction: One (Alliance): the Tear's chain has no race mask. Measures W2 (the class on Anachronos), AN1, AN2, AN4-AN9 and module defect 2 (SHEET 5.1: Setup; Memories; Accept; Battle; Stand; Seal; Complete, cut to Setup; Memories; Scene; Complete). "
        "RUN ORDER ON ONE WORLD: the scene runs 6-7 minutes and the gates stay changed until its end; no other Silithus card touches the Tear, the gates or Anachronos; si-gong's opening aborts any Anachronos, so never run si-gong inside this card's window. "
        "RUN WITH --trt-owns-world alone on its world (i1 / i3 by default, any lab world, Linux or Windows). "
        "FALLBACKs: the hop (3 yd from the Tear: the client's object click reaches 5.56 yd), god mode, `.modify rep 910 3000`, `.quest add 8305` and `.quest complete 8305`, `.event start 83` and its read. The clicks, the turn-in, the accept and the step back to a 10 yd stand are the lead's own, GM off; "
        "the lead does not fight (god mode). "
        "The Scene step's class read is judged, not a premise, and Stand's distance read counts only with Anachronos selected, so the step fails outright on a world with no scene. "
        "THE GATES: event 83 \"AQ Gate\" spawns them; its end_time 2025-01-01 has passed on the lab clock, so the core's loop over the dated events stops it in the same update "
        "that the war effort starts it (`GameEventMgr.cpp:642-665`): the lab never read it \" [active]\" and no gate stood, so AN5 had nothing to move (i1-20261116-115132: no "
        "`go+ 176146` at all). Setup starts it (`.event start 83` moves its window to now, `GameEventMgr.cpp:92-97`) and reads \" [active]\" as a premise. What stays: event 83 "
        "runs on, the state the war effort asks for at stages 0-7 (`he:1132-1150`), until the world restarts. "
        "THE END: the scene runs faster than its timers' sum (the lab: Time Stop at acc+113, Anachronos gone at acc+249), so AN9 is read in Scene, from the accept to the "
        "end mark at acc+400; the seal windows (acc+330) are a bound. The gates stand about 113 yd from the 10 yd stand, inside the 250 yd sight, so the client streams them (AN5's `go~`). "
        "MODULE FIX THE CARD JUDGES: item 2 (Anachronos chases each infantry himself, `si:1665`): the Stand step expects him by the Tear at acc+25 (within 10 yd); the fix is merged, so it is green on the C++ worlds. "
        "8305 IN SETUP: 8305 is an event quest (SpecialFlags 2) completed by its own start script (`quest_start_scripts` 8305, command 7 QUEST_EXPLORED) as Anachronos gives it in Tanaris; "
        "`.quest add` runs no start script, so the lab's first rows run left it [INCOMPLETE] and the Tear could not take it (i3-20261116-075003: `.quest status 8305` \"[INCOMPLETE]\" after the click). "
        "This is not a rows matter: both modes share that start script; Setup now completes it by `.quest complete 8305` and reads \"[COMPLETE]\" as a premise. "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "Items 1 and 12 (raw gate pointers) have no player way and no step judges them. "
        "KNOWN FAILS: none. The rows update 20261118510000 writes the scene (D12: the start script 8519 at the accept, Anachronos on EventAI, the army, the gates, Time Stop and the seal, the flight and `GroupEventHappens` 8519), so Scene and Complete are judged on i3 / w1 too, once it is applied; Memories (AN1) is rows on both modes. The rows update 20261118750000 shows and hides the gates as the C++ does (SET_VISIBILITY in the five gate scripts), and Scene's `go~ 176146 state` check holds on both modes. The SHEET steps Accept, Battle, Stand and Seal are one step, Scene: a wire window never leaves the step that sets its mark, and every window here counts from the accept. About 9 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-fieldduty-a
# each stage of the event waits for the 0.4 s pulse after its cooldown, so the lines come at the quantized sums (3.2, 4.0, 3.2, 4.0, 2.0, 2.0, 10.0, 4.0, 2.8, 3.2, 3.2, 2.0 s:
# `trigger_field_duty_alliance.h:57`, `:63`; `tfa:268-278`); the raw sum put fa9 at 42.5 s and w2-20261116-170927 read it at 45.1 s
FA_TIMES = [("fa1", 3.2), ("fa2", 7.2), ("fa3", 14.4), ("fa4", 16.4), ("fa5", 18.4), ("fa6", 28.4), ("fa7", 35.2), ("fa8", 38.4), ("fa9", 43.6)]
FA_CLEAR = ("FALLBACK, named: the wild Hive'Zora near the post are struck down (`%s`, One's valid targets only, so the Brigade is spared): "
            "they held Janela off her walk home and kept her and Blackanvil in combat at the clicks (w2-20261116-170927)" % AOE_OV)


def out_of_combat(name, mk):
    """A click on a unit in combat is dropped by the server (`Player::CanInteractWithNPC`): the lead waits up to 10 s until the unit is out of combat."""
    return [until("TargetByName('%s', true) return UnitName('target') == '%s' and not UnitAffectingCombat('target')" % (esc(name), esc(name)), every=1, mx=10, mk=mk,
                  c="%s is out of combat before the click (a click on a unit in combat is dropped)" % name)]
ABOM_ESC = "Hive\\\\'Zora Abomination"


def die_if_alive(name, key, why):
    """The FALLBACK blow on a foe that has not died yet: picked in one chunk, struck in the next only while it is the living target (never the old selection)."""
    return safe_die(name, key, why, cond="(trtDie['%s'] or 0) <= trtKd0" % esc(name))


def card_fieldduty_a():
    pre = quest_add(8507, "8507 is put on the lead as the quest the option is shown with (`ja:175-203`: any status)")
    setup = setup_core(FB_JANELA, "FALLBACK, setup: the hop into the Ironforge Brigade post, 5 yd from Janela Stouthammer (no game_tele names the place)", pre, None, JANELA,
                       "Janela Stouthammer: alive, within 11 yd of the lead")
    pa, pc = aiw2(CLS_JAN, "Janela Stouthammer", "CreatureEventAI: the module's class is not on the rows", JANELA)

    a = gps_read("jg0", JANELA, "FALLBACK, a GM read: Janela's spawn place, kept for the end") + [lua("trtJx = trtGX trtJy = trtGY return 'si jg0 kept'")]
    a += dlg("j", JANELA, JANELA_GUID) + pa
    a += lread("jr", "return trtgsel('reporting for Field Duty')", "One chooses \"I'm reporting for Field Duty. I need someone to sign my papers.\"", wait=1.5)
    a += lread("jp", "return trtgossip('jp')", "a record: page 2593002 and its options", wait=0.5)
    c = pc + [E("reporting for Field Duty", "lua", after="g_j", before="g_je", mn=1, quote="FA1: with 8507 on the lead Janela's page lists \"I'm reporting for Field Duty...\" (`ja:175-203`; menu 6623 page 7874); rows on both modes since update 20261118540000"),
              E("si sel=sent", "lua", after="jr", before="jre", mn=1, quote="FA2: option 1 was listed and chosen (judged, not a premise: the rows list no option and the step must fail outright there)"),
              E("ready", "lua", after="jp", before="jpe", mn=1, quote="FA2: the next page lists \"I'm ready. (Start Event)\" (`ja:218-223`; first words \"Is that so?\" unverified)")]
    report = Step("Report", "Report: Janela's page lists the Field Duty option and then \"I'm ready\" (FA1, FA2)", a, c, timeout=150)

    a = [mark("us"), lua("trtSel = GetTime() return trtgsel('ready')", "One chooses \"I'm ready. (Start Event)\"; the clock of the event"), w(1.5)]
    a += [lua("return 'si jc open=' .. tostring(trtgopen())", "the dialog closed"), w(0.5)]
    a += pick_unit(JANELA) + npcinfo("jf", "FALLBACK, a GM read: Janela's npc flags")
    c = [E("jc open=false", "lua", after="us", mn=1, within=6, quote="FA3: the select closes the gossip frame (`ja:225-230`)"),
         E("npcFlags: 2.", "chat", after="jf", before="jfe", mn=1, quote="FA3: Janela loses her gossip flag (npcFlags 3 to 2; `tfa:238-241`); the rows leave her talking"),
         wire_seen(15449, "us", 3, "FA4: the Hive'Zora Abomination 15449 is summoned at (-7241.50 1503.58 -6.57) (`tfa:203-218`)")]
    ready = Step("Ready", "Ready: \"I'm ready\" closes the frame, Janela loses her flag, the abomination comes (FA3, FA4)", a, c, timeout=120)

    items = [(k, t - 1.5, t + 3.5) for k, t in FA_TIMES]
    a = [mark("d0"), hold_until("trtSel", 48, mx_extra=30, c="select+48: the dialog's last line is at 43.6 s")]
    a += wins("fd", "trtSel", items, "the windows of the dialog's nine lines from the select")
    c = win_checks("fd", items, ["FA5: the line %s at %s s from the select (-1.5 / +3.5 s; `tfa:433-716`, each stage on the 0.4 s pulse; first words unverified); rows on both modes since update 20261118540000" % (k, t) for k, t in FA_TIMES])
    c += [wire_seen(15440, "d0", 13, "FA5: the summoned Captain Blackanvil 15440 at 9-12 s (`tfa:433-716`)"),
          E("seen 15440", "wire", after="d0", within=38, mx=1, quote="module defect 14: only one Captain Blackanvil is seen over the event (the database one stays away until the reset: `tfa:198-212`); the module fix is merged, green on the C++ worlds")]
    dialog = Step("Dialog", "Dialog: Janela's nine lines in their windows and one Captain Blackanvil (FA5, module defect 14)", a, c, timeout=200)

    a = [mark("f0"), lua("trtKd0 = trtDie['Hive\\'Zora Abomination'] or 0 return 'si kd armed'"),
         lua("TargetByName('Hive\\'Zora Abomination', true) trtAbP = (UnitName('target') == 'Hive\\'Zora Abomination' and UnitHealth('target') > 0) and true or false "
             "return 'si ab present=' .. tostring(trtAbP)", "a record: the abomination is there and alive as the fight is read (End's premise needs it)"), w(0.5),
         until("return trtSel ~= nil and GetTime() - trtSel >= 95 and (GetTime() - trtSel >= 170 or (trtDie['Hive\\'Zora Abomination'] or 0) > trtKd0)", every=1, mx=260, c="the fight runs until the abomination dies or 170 s from the select"),
         ] + die_if_alive(ABOM, "ab", "FALLBACK, counted: the abomination is struck down at 170 s if the guards have not killed it (sent only while it is the living target)")
    a += kill_read("ad", "Hive'Zora Abomination", "the dies-lines of the abomination")
    a += [lua("trtDead = GetTime() return 'si dead stamped'"), mark("dead")]
    c = [cast(14518, 15443, "f0", 45, "FA13: Janela's Crusader Strike 14518 in the fight (`ja:71-155`)"),
         cast(16856, 15440, "f0", 45, "FA14: Blackanvil's Mortal Strike 16856 (`ba:32-71`)"),
         cast(13375, 15444, "f0", 45, "FA15: Nozzlespring's Fireball 13375 (`nz:16-43`)"),
         E("start 25262 by 15449", "wire", any_=["spell 25262 by 15449", "spell 25198 by 15449"], after="f0", within=45, mn=1, quote="FA16: the abomination's Abomination Spit 25262 or Poison Cloud 25198 (`hz:21-125`)"),
         E("ad dies=1", "lua", after="ad", before="ade", mn=1, quote="FA8: one \"Hive'Zora Abomination dies.\" line ends the fight (`tfa:413-430`); "
           "a module defect: at its death the abomination's OnCombatStop runs DisappearAndDie (`hz:46-58`; the death's CombatStop, `Unit.cpp:7954`), which destroys it for every client "
           "(`Creature.cpp:3439`) before its health of 0 is sent, so no client words a death (w2-20261116-070555: `.die` at 07:10:25.35, no hp line, `gone 15449` at 07:10:27.42); red on the C++ worlds until it is fixed")]
    fight = Step("Fight", "Fight: the guards' spells and the abomination's death (FA8, FA13-FA16)", a, c, timeout=400)

    # the premise reads the abomination was there as the fight began and is dead now: gone (the module before the fix destroyed it for every client at its
    # death, see Fight) or a corpse (with the fix it dies as any creature and its corpse stays, the event reads its CORPSE state, `tfa:441-443`; the gone-only
    # premise read the corpse as there: w2-20261116-155934, End nelze)
    a = lread("ed", "local g = trtgone('%s') local c = UnitName('target') == '%s' and (UnitIsDead('target') or UnitHealth('target') <= 0) "
              "return 'si ed dead=' .. ((trtAbP == true and (g == 'si gone=yes' or c)) and '1' or '0')" % (esc(ABOM), esc(ABOM)),
              "the abomination was there at the fight's start and is gone or a corpse now", wait=0.5)
    a += [say(AOE_OV, FA_CLEAR), w(1)]
    a += [hold_until("trtDead", 15, mx_extra=20, c="death+15: all walk home")] + gps_read("je", JANELA, "FALLBACK, a GM read: Janela's place") + \
        [lua("if not (trtGOk and trtGX and trtJx) then return 'si je noread' end local d = math.sqrt((trtGX - trtJx) ^ 2 + (trtGY - trtJy) ^ 2) "
             "if d <= 3 then return 'si je ok d=' .. string.format('%.1f', d) end return 'si je off d=' .. string.format('%.1f', d)", "Janela's distance from her kept spawn place"), w(1), mark("jee")]
    a += [hold_until("trtDead", 21, mx_extra=20, c="death+21")] + pick_unit(BLACK) + npcinfo("bf", "FALLBACK, a GM read: the summoned Blackanvil's npc flags")
    c = [E("si ed dead=1", "lua", after="ed", before="ede", mn=1, premise=True,
           quote="the abomination was there as the Fight step began and is dead now: gone (the module before the fix destroys it for every client at its death, `hz:46-58`) or a corpse (with the fix, `tfa:441-443`); a world with no event (the rows) never had it and the step cannot be judged"),
         E("si je ok", "lua", after="je", before="jee", mn=1, quote="FA9: Janela walks home and stands within 3 yd of her spawn place by 15 s (`tfa:268-346`); rows on both modes since update 20261118540000"),
         E("npcFlags: 3.", "chat", after="bf", before="bfe", mn=1, quote="FA9: Captain Blackanvil has the gossip and quest giver flags by 20 s (`tfa:268-346`)")]
    end = Step("End", "End: Janela is home and Captain Blackanvil is a quest giver again (FA9)", a, c, timeout=200)

    a = [say(AOE_OV, FA_CLEAR), w(1)] + out_of_combat(BLACK, "boc") + dlg("b", BLACK, BLACK)
    a += lread("bq", "return trtglq()", "the quest list on the page: available and active counts", wait=0.5)
    a += addi(23024, None, "the item 8508 asks for")
    a += [until("local r = trtturnin('Field Duty Papers') if r == 'reward' then return true end trtaccept('Field Duty Papers') return false", every=1, mx=25, mk="bt",
                c="the lead takes 8508 from Blackanvil and turns it in (the accept and the reward are the lead's)"), w(2)] + item_read("bi", 20810, "the reward 20810")
    c = [E("fend off", "lua", after="g_b", before="g_be", mn=1, quote="FA10: Blackanvil's page 2593004 \"So ye helped us fend off that attack, eh?\" (`ba:78-94`; first words unverified); rows on both modes since update 20261118540000"),
         E("avail=0 active=1", "lua", after="bq", before="bqe", mn=1, quote="FA10: 8508 is listed on his page: an auto-complete quest the lead can take is put in the list with DIALOG_STATUS_REWARD_REP "
           "(`Player.cpp:14533-14534`), which the client shows among the active quests (w2-20261116-070555 and the Horde card's rows run: `avail=0 active=1` with the quest not taken)"),
         item_check("bi", 20810, 1, "FA17: the turn-in of 8508 gives 20810 (rows on both modes)")]
    black = Step("Blackanvil", "Blackanvil: his page and 8508's turn-in (FA10, FA17)", a, c, timeout=180)

    jq = ("local a = { GetGossipActiveQuests() } local n = 0 local i = 1 while i <= table.getn(a) do if string.find(tostring(a[i]), 'for the Field', 1, true) then n = n + 1 end i = i + 2 end "
          "return 'si jq fieldquests=' .. n")
    # While the event is FINISHED Janela has the quest giver flag only (the start takes her gossip flag, `tfa:474`; only the reset gives it back, `ja:157-168`), and the client's
    # right-click on a quest-giver-only unit acts only while that unit's quest status for the player is more than none or unavailable (benilla `cursor_mode.rs:608-623`, the
    # client's 0x5df490): with no quest of hers the click does nothing (w2-20261116-070555: `no service on creature 42914`). The lead takes the two Field quests she ends first,
    # as a player would come to her, and then clicks her.
    a = [SELF, w(0.5)] + addi(21263, None, "Logistics Task Briefing VII, the item that starts 8780 (item_template start_quest; `.quest add` refuses a quest an item starts)") + \
        addi(21260, None, "Logistics Task Briefing VI, the item that starts 8781")
    for item, title in ((21263, QT_ARMOR), (21260, QT_ARMS)):
        a += [lua("return trtuse(%d)" % item, "the lead uses the briefing (a player's right-click): the quest's accept page opens"), w(1.5),
              until("return trtaccept('%s') == 'accepted'" % title, every=1, mx=8, c="the lead accepts \"%s\" (Janela is its ender, `creature_involvedrelation` 15443)" % title), w(1)]
    a += [say(AOE_OV, FA_CLEAR), w(1)] + out_of_combat(JANELA, "joc") + dlg("t", JANELA, JANELA_GUID) + lread("jq", jq, "the active quests of the page that are Janela's two Field quests", wait=0.5) + close_gossip()
    a += [SELF, w(0.5), say(".quest remove 8780", "FALLBACK, cleanup: the two Field quests are removed again (One selected: the command names the selected player)"), w(1),
          say(".quest remove 8781"), w(1)] + addi(21263, -1, "cleanup: the briefings (each its quest's required item) are taken out again") + addi(21260, -1, "cleanup")
    c = [E("Thanks for the assist", "lua", after="g_t", before="g_te", mn=1, quote="FA12: in the FINISHED state Janela's page 2593005 \"Thanks for the assist...\" (`ja:193-197`; first words unverified), "
           "clicked while the lead carries 8780 and 8781 (her quest giver flag alone, `tfa:474`); rows on both modes since update 20261118540000"),
         E("fieldquests=2", "lua", after="jq", before="jqe", mn=1, quote="module defect 12: Janela's hello lists 8780 and 8781 as active quests she ends (the hello prepares the quest menu: `ja:188-191`); the module fix is merged, green on the C++ worlds")]
    thanks = Step("Thanks", "Thanks: with her two Field quests taken, Janela's thanks page lists their ends (FA12, module defect 12)", a, c, timeout=150)

    # the reset comes about 197 s after the death: 3 s to the end of the fight (`tfa:443`), 4 s, 10 s, then 180 s (`tfa:298`, `tfa:354`, `tfa:365`); the old window
    # 170-190 s missed it, and the click at 190 s came while Janela was still a quest giver only (w2-20261116-155934: `no service on creature 42914`)
    a = [mark("r0"), hold_until("trtDead", 185, mx_extra=30, c="death+185"), mark("r0x"),
         hold_until("trtDead", 210, mx_extra=30, c="death+210: the reset at about 197 s (`tfa:298`, `tfa:354`, `tfa:365`, `tfa:443`)"), mark("r0y")]
    a += dlg("r", JANELA, JANELA_GUID) + pick_unit(JANELA) + npcinfo("rf", "FALLBACK, a GM read: Janela's npc flags after the reset") + close_gossip()
    c = [E("gone 15440", "wire", after="r0x", before="r0y", mn=1, quote="FA11: about 197 s after the death the summoned Blackanvil disappears (3 s, 4 s, 10 s and 180 s: `tfa:443`, `tfa:298`, `tfa:354`, `tfa:365`; window 185-210 s)"),
         F("gone 15440", "wire", after="r0", before="r0x", quote="FA11: not before the reset (none before 185 s)"),
         E("reporting for Field Duty", "lua", after="g_r", before="g_re", mn=1, quote="FA11: Janela's option is back on a hello after the reset (`ja:157-168`)"),
         E("npcFlags: 3.", "chat", after="rf", before="rfe", mn=1, quote="module defect 13: Janela has both flags back after the reset (`ja:157-168`); the module fix is merged, green on the C++ worlds")]
    reset = Step("Reset", "Reset: Blackanvil's summon goes at 180 s and Janela has her option and flags back (FA11, module defect 13)", a, c, timeout=300)

    steps = finish(setup, [report, ready, dialog, fight, end, black, thanks, reset])
    add("si-fieldduty-a", "Field-Duty-Alliance", "Silithus: the Alliance Field Duty event at the Ironforge Brigade post (FA1-FA5, FA8-FA17)", steps, 460, SETUP_WHY, [
        "Lead faction: One (Alliance): Janela Stouthammer and Captain Blackanvil are Ironforge Brigade. Measures W2 (Janela's class), FA1-FA5, FA8-FA17 and module defects 12, 13, 14 (SHEET 5.1). "
        "RUN ORDER ON ONE WORLD: the event runs about 3 minutes, then resets 180 s after its end; no other Silithus card touches the post; a rerun waits for the reset (the Reset step ends on it) and the 25 s respawn of the database Blackanvil. "
        "FALLBACKs: the hop, god mode, `.quest add 8507`, `.additem` of 23024 and of the briefings 21263 / 21260 (8780 and 8781 start from these items, which `.quest add` refuses, "
        "so the lead uses them and accepts as a player; both quests are removed again with One selected, and the briefings taken out), "
        "the abomination's `.die` after 170 s (counted; picked in a chunk of its own and sent only while it is the living target, never Janela). "
        "Every creature click follows the unit into reach first (the client's NPC service range is 5.56 yd). "
        "MODULE FIXES THE CARD JUDGES: item 12 (Janela's hello hides 8780 / 8781), item 13 (the reset leaves Janela without the quest giver flag), item 14 (two Captain Blackanvils); the fixes are merged on the C++ worlds and the steps are expected green. "
        "MODULE DEFECT THE CARD MEETS: the abomination is destroyed for every client at its death (`hz:46-58`), so Fight's FA8 dies-line is red on the C++ worlds until it is fixed; End's premise reads the abomination gone instead. "
        "Thanks: while the event is FINISHED Janela keeps only the quest giver flag, and a client clicks such a unit only when it has a quest status for the player, so the lead takes 8780 and 8781 before the click. "
        "Blackanvil: 8508 is auto-complete and the client lists it among the active quests (`Player.cpp:14533-14534`). "
        "CONSOLE: none expected: no `FindScriptTargets ... id 6540 (target_param1: 180502)` red is expected: the update adds the two missing traps, so the two traps stand on every world. "
        "Item 15 (a lost fight is counted as a win) has no player way (the lead cannot lose the fight by play) and no step judges it; its fix is merged. "
        "KNOWN FAILS: none. The rows update 20261118540000 writes the event (D14-D17: Janela's menu, the trigger and its stages, the fight, the end, Blackanvil's page, the thanks and the reset), so every step is judged on i3 / w1 as on the C++ worlds. The updates 20261118740000 (the swing timer after a cast) and 20261118760000 (the footmen's calls for help, Janela's hello with her gossip flag off, the Enveloping Winds target, the abomination's fight stop) closed those divergences; one is left open (a core request, not accepted) and judged by no step: the forced reset's ticks. "
        "End: its premise reads the abomination's death and is judged as the fixed behaviour; on the C++ worlds it goes green once a build with fix/si-module-2 (fork/1181dev 16e53ad83) is installed; until then the red is the unbuilt fix, never accepted. "
        "On the rows End is judged too: the rows run the event, so its premise reads a real death. "
        "Lab check: the briefings' quests are level 60 (MinLevel 60): One must be 60. About 8 min."],
        {})


# ---------------------------------------------------------------------------------------------------------------------------------------- si-fieldduty-h
FH_TIMES = [("fh1", 10), ("fh2", 20), ("fh3", 30), ("fh4", 40), ("fh5", 46.5), ("fh6", 47.5), ("fh7", 53.5)]


def card_fieldduty_h():
    pre = addi(20810, -1, "a 20810 left by an earlier win's reward is taken out (8731 asks for it: held, 8731 would be complete and Krug's option hidden; none held, the line answers an error)") + \
        quest_add(8731, "8731 is put on the lead and stays incomplete (it asks for 20810, which the lead does not hold): Krug lists \"Continue.\" only while 8731 is incomplete (`kr:302-325`)")
    setup = setup_core(FB_KRUG, "FALLBACK, setup: the hop into the Orgrimmar Legion camp, 14 yd from Krug Skullsplit (no game_tele names the place)", pre, None, KRUG,
                       "Krug Skullsplit: alive, within 11 yd of the lead")
    pa, pc = aiw2(CLS_KRU, "Krug Skullsplit", "CreatureEventAI: the module's class is not on the rows", KRUG)

    a = dlg("k", KRUG, KRUG_GUID) + pa + lread("kq", "return trtglq()", "the quest list on Krug's page", wait=0.5) + close_gossip()
    c = pc + [E("Continue", "lua", after="g_k", before="g_ke", mn=1, quote="FH1: with 8731 incomplete and the event not started Krug's page lists \"Continue.\" (`kr:302-325`); rows on both modes since update 20261118530000 (menu 5501810)"),
              E("avail=0 active=0", "lua", after="kq", before="kqe", mn=1, quote="FH1: and no quest list (8732 is not offered): the module hides it before a win; rows on both modes since update 20261118530000 (`RequiredCondition` 5501891; before it the rows listed 8732 "
           "in the active list, since 8732 is auto-complete (`Player.cpp:14533-14534`; w1-20261116-071437: `avail=0 active=1`)")]
    hello = Step("Hello", "Hello: Krug's page lists \"Continue.\" and no quest list (FH1)", a, c, timeout=150)

    a = [SELF, w(0.5)] + quest_add(8732, "8732 is put on the lead before any win") + addi(23024, None, "the item 8732 asks for") + dlg("e", KRUG, KRUG_GUID)
    a += lread("eq", "return trtglq()", "the quest list on Krug's page: available and active", wait=0.5) + close_gossip()
    a += [SELF, w(0.5), say(".quest remove 8732", "FALLBACK, cleanup: 8732 is taken off again (Orko selected: the command names the selected player)"), w(1)] + \
        addi(23024, -1, "cleanup: the item is taken out again")
    c = [E("active=1", "lua", after="eq", before="eqe", mn=1,
           quote="module defect 18: an accepted 8732 with its item held is on Krug's page as an active quest to turn in, also before a win (`kr:302-325`); the module fix is merged, green on the C++ worlds")]
    early = Step("Early", "Early: an accepted 8732 can be turned in before the win (module defect 18)", a, c, timeout=150)

    a = dlg("c", KRUG, KRUG_GUID) + lread("cs", "return trtgsel('Continue')", "One chooses \"Continue.\"", wait=1.5) + lread("cp", "return trtgossip('cp')", "a record: the next page", wait=0.5)
    c = [sel_premise("cs", "FH2: option \"Continue.\""), E("Very well", "lua", after="cp", before="cpe", mn=1, quote="FH2: the same page then lists \"Very well, let's go!\" (`kr:329-333`)")]
    cont = Step("Continue", "Continue: \"Continue.\" brings \"Very well, let's go!\" (FH2)", a, c, timeout=120)

    a = lread("us", "trtSel = GetTime() return trtgsel('Very well')", "One chooses the option \"Very well, let's go!\"; the clock of the event", wait=1.5) + [
         lua("return 'si kc open=' .. tostring(trtgopen())", "the dialog closed"), w(0.5)] + pick_unit(KRUG) + npcinfo("kf", "FALLBACK, a GM read: Krug's npc flags")
    a += wins("kl", "trtSel", [("fh0", 0, 2.5)], "Krug's \"Lok'tar Ogar!\" within 2.5 s of the select")
    c = [sel_premise("us", "FH3: option \"Very well, let's go!\""),
         E("kc open=false", "lua", after="us", within=6, mn=1, quote="FH3: the select closes the gossip frame (`kr:335-340`)"),
         E("fh0=ok", "lua", after="kl", before="kle", mn=1, quote="FH3: Krug says \"Lok'tar Ogar!\" within 1 s (`kr:89-120`; text unverified)"),
         E("npcFlags: 1.", "chat", after="kf", before="kfe", mn=1, quote="FH3: Krug loses the quest giver flag (npcFlags 1; `kr:89-120`)")]
    go = Step("Go", "Go: \"Very well\" closes the frame, Krug shouts and loses his quest flag (FH3)", a, c, timeout=150)

    items = [(k, t - 1.5, t + 2.5) for k, t in FH_TIMES]
    a = [hold_until("trtSel", 78, mx_extra=30, c="select+78: the speech's last line is at 53.5 s, the Hunter-Killer turns hostile by 65 s; Merok's 4-8 s Lightning Shield timer restarts when he loses his target, so his cast may come at about 70 s")]
    a += wins("sp", "trtSel", items, "the windows of Krug's speech from the select")
    c = win_checks("sp", items, ["FH4: Krug's line %s at %s s from the select (-1.5 / +2.5 s; `kr:194-254`; first words unverified); rows on both modes since update 20261118530000" % (k, t) for k, t in FH_TIMES])
    c.append(wire_seen(15620, "s5", 56, "FH5: the Hive'Regal Hunter-Killer 15620 is seen by 62 s (`hk:18-37`)"))
    # Merok casts Lightning Shield 4-8 s into his fight and again only when its aura is gone (`mk:18`, `mk:93-98`, `mk:148-157`); his fight starts when the Hunter-Killer
    # reaches the camp and attacks Krug (`hk:89-93`), inside this step (w2-20261116-071121: the attack at select+56.6 s, the cast at select+62.5 s, 4.6 s before the Fight step began)
    c.append(E("start 15507 by 15613", "wire", after="s5", before="spe", mn=1, quote="FH9: Merok's Lightning Shield 15507, 4-8 s after the Hunter-Killer's attack on the camp (`mk:18`, `mk:93-98`, `mk:148-157`; `hk:89-93`)"))
    speech = Step("Speech", "Speech: Krug's speech by 10 s steps (FH4)", a, c, timeout=200)

    a = [hold_until("trtSel", 65, mx_extra=30, c="select+65")] + lread("hk", "TargetByName('Hive\\'Regal Hunter-Killer', true) return 'si hk canatk=' .. tostring(UnitName('target') == 'Hive\\'Regal Hunter-Killer' and UnitCanAttack('player', 'target') and true or false)",
                                                                    "the Hunter-Killer can be attacked by 65 s", wait=0.5)
    c = [E("hk canatk=true", "lua", after="hk", before="hke", mn=1, quote="FH5: it turns hostile and can be attacked by 65 s (`hk:85-114`)")]
    hunter = Step("Hunter", "Hunter: the Hunter-Killer arrives and turns hostile (FH5)", a, c, timeout=200)

    a = [mark("f0"), lua("trtKd0 = trtDie['Hive\\'Regal Hunter-Killer'] or 0 return 'si kd armed'"),
         until("return trtSel ~= nil and GetTime() - trtSel >= 115 and (GetTime() - trtSel >= 190 or (trtDie['Hive\\'Regal Hunter-Killer'] or 0) > trtKd0)", every=1, mx=300, c="the fight runs until the Hunter-Killer dies or 190 s from the select"),
         ] + die_if_alive(HK, "hk", "FALLBACK, counted: the Hunter-Killer is struck down at 190 s if the camp has not killed it (sent only while it is the living target, never Krug)")
    # the death's clock is the time of its dies-line (the read above comes 3.5 s after the blow), the camp's cheer is timed from it
    a += kill_read("hd", "Hive'Regal Hunter-Killer", "the dies-lines of the Hunter-Killer") + [
        lua("local n = 'Hive\\'Regal Hunter-Killer' trtDead = ((trtDie[n] or 0) > trtKd0 and trtDieT[n]) or GetTime() return 'si dead stamped ' .. string.format('%.1f', GetTime() - trtDead)",
            "the death's clock: the time of the Hunter-Killer's dies-line (else now)"), mark("dead")]
    c = [cast(16856, 15612, "f0", 45, "FH9: Krug's Mortal Strike 16856 (`kr:21-23`)"), cast(17194, 15615, "f0", 45, "FH9: Shai's Mind Blast 17194 (`sha:54-86`)"),
         E("start 11427 by 15620", "wire", any_=["spell 11427 by 15620", "spell 15588 by 15620"], after="f0", within=45, mn=1, quote="FH8: the Hunter-Killer's Cleave 11427 or Thunderclap 15588 (`hk:57-64`)"),
         E("hd dies=1", "lua", after="hd", before="hde", mn=1, quote="FH10: one \"Hive'Regal Hunter-Killer dies.\" line wins the event (`kr:122-129`)")]
    fight = Step("Fight", "Fight: the camp's spells and the Hunter-Killer's death (FH8-FH10)", a, c, timeout=420)

    a = [hold_until("trtDead", 7, mx_extra=20, c="death+7")] + wins("ch", "trtDead", [("fh8", 2, 6)], "the grunts' \"FOR THE HORDE!\" 2-6 s after the death") + pick_unit(KRUG) + npcinfo("kg", "FALLBACK, a GM read: Krug's npc flags")
    c = [E("fh8=ok", "lua", after="ch", before="che", mn=1, quote="FH11: a grunt yells \"FOR THE HORDE!\" 2-6 s after the death line (`gr:47-65`; Orcish, text unverified)"),
         E("npcFlags: 3.", "chat", after="kg", before="kge", mn=1, quote="FH10: Krug has the quest giver flag back (`kr:122-129`)")]
    cheer = Step("Cheer", "Cheer: the grunts yell and Krug is a quest giver again (FH10, FH11)", a, c, timeout=120)

    a = dlg("p", KRUG, KRUG_GUID) + lread("pq", "return trtglq()", "the quest list on Krug's page after the win", wait=0.5)
    a += addi(23024, None, "the item 8732 asks for")
    a += [until("local r = trtturnin('Field Duty Papers') if r == 'reward' then return true end trtaccept('Field Duty Papers') return false", every=1, mx=25, mk="pt",
                c="the lead takes 8732 from Krug and turns it in"), w(2)] + item_read("pi", 20810, "the reward 20810")
    c = [E("avail=0 active=1", "lua", after="pq", before="pqe", mn=1, quote="FH12: after the win Krug's page lists 8732 (`kr:315-321`), in the active list: 8732 is auto-complete and listed with DIALOG_STATUS_REWARD_REP "
           "(`Player.cpp:14533-14534`; w2-20261116-071121 and w1-20261116-071437: `avail=0 active=1`)"),
         item_check("pi", 20810, 1, "FH13: the turn-in of 8732 gives 20810 (rows on both modes)")]
    papers = Step("Papers", "Papers: after the win 8732 is offered and turned in (FH12, FH13)", a, c, timeout=150)

    steps = finish(setup, [hello, early, cont, go, speech, hunter, fight, cheer, papers])
    add("si-fieldduty-h", "Field-Duty-Horde", "Silithus: the Horde Field Duty event at the Orgrimmar Legion camp (FH1-FH5, FH8-FH13)", steps, 420, SETUP_WHY, [
        "Lead faction: Orko (Horde): Krug Skullsplit, Merok and Shai are Orgrimmar Legion, so the lead is Orko (`party = [\"Orko\"]`). Measures W2 (Krug's class), FH1-FH5, FH8-FH13 and module defect 18 (SHEET 5.1). "
        "RUN ORDER ON ONE WORLD: the event runs about 4 minutes and stays COMPLETE for 30 minutes after a win (Krug's hello then shows the quest list); a rerun waits those 30 minutes or the world is restarted; no other Silithus card touches the camp. "
        "FALLBACKs: the hop, god mode, `.additem 20810 -1` and `.quest add 8731` in Setup (Krug's \"Continue.\" needs 8731 incomplete, and the harness's quests_absent has just removed it), "
        "`.quest add 8732` and `.additem 23024` (the Early step takes both back, Orko selected), the Hunter-Killer's `.die` after 190 s (counted; picked in a chunk of its own and sent only while it is the living target, "
        "never Krug). Every click on Krug follows him into reach first (he stands 14 yd from the hop; the client's NPC service range is 5.56 yd). "
        "MODULE FIX THE CARD JUDGES: item 18 (8732 turned in only after a win): the Early step expects the active quest on Krug's page before any win; the fix is merged, green on both modes (the rows: the core's list). "
        "8732 is auto-complete: the core lists it with DIALOG_STATUS_REWARD_REP and the client shows it among the active quests (`Player.cpp:14533-14534`), so Hello reads no list at all and Papers reads it active. "
        "Merok's Lightning Shield is judged in the Speech step, where the Hunter-Killer's attack starts his fight; the cheer is timed from the death's dies-line. "
        "CONSOLE: none expected: no `FindScriptTargets ... id 6540 (target_param1: 180502)` red is expected: the update adds the two missing traps, so the two traps stand on every world. "
        "Item 17 (a failed run leaves Krug without his quest giver flag) has no player way short of losing the fight and no step judges it. "
        "KNOWN FAILS: none. The rows update 20261118530000 writes the event (D18-D21: Krug's menu 5501810 and the gate of 8732, the speech, the Hunter-Killer, the fight and the cheer), so every step is judged on i3 / w1 as on the C++ worlds; Continue and Go too (the options are there). The updates 20261118740000 (the casts' swing timer, Merok's heal, the assists) and 20261118750000 (8732 offered only in Krug's own menu, as his C++ menu does) closed the other divergences; one is left open (a core request, not accepted) and judged by no step: the Hunter-Killer's walk timers. About 7 min."],
        {}, party="Orko")


# ---------------------------------------------------------------------------------------------------------------------------------------- si-gong
def card_gong():
    pre = [lua("return trtwe()", "the war effort reply is armed"), say(".wareffort info", "FALLBACK, a GM read: the war effort's stage and gong ring time before the card"), w(3),
           lua("trtWeStage0 = trtWeStage trtWeGong0 = trtWeGong return 'si we0 stage=' .. tostring(trtWeStage) .. ' gong=' .. tostring(trtWeGong)", "recorded: the stage and the gong time to restore"), w(1),
           mark("vr"), say(".variable 30053 0", "FALLBACK, a GM read: the saved counter of the gong's rings (a value of 0 reads it)"), w(2), mark("vre")] + AQ_GATE_START
    setup = setup_core(FB_GONG_C, "FALLBACK, setup: the hop onto the gong's platform, 3 yd from the Scarab Gong's spot (a type 2 object's click reaches 5.56 yd; no game_tele names the place)", pre, [
        E("Not found variable 30053", "chat", after="vr", before="vre", mn=1, premise=True, quote="the gong's counter is unset before the card (the opening runs only on a count of 0; otherwise a previous run's row must be deleted first: see the header)"),
        AQ_GATE_PREMISE], None, None)

    # the standing and the item come before the gong spawns: a quest giver object's "can be used" flag is written into the object as the client first sees it
    # (`GameObject.cpp:1314-1334` CanTakeQuest, `Object.cpp:808-826`), and a standing set later does not refresh it, so the client found nothing to do on it
    # the event spawns the gong before it makes its quest 8743 active (`GameEventMgr.cpp:703-725`: GameEventSpawn, then UpdateEventQuests; 8743 is a
    # `game_event_quest` of 85), and a client that sees the gong spawn gets it with the inactive quest's "can be used" flag clear, never refreshed
    # (`Object.cpp:526-535`, `GameObject.cpp:1336-1370`): the click found nothing to do on both modes with the standing set first (i1-20261116-120231,
    # i3-20261116-120235). So the lead stands 1.5 km off in Cenarion Hold while the stage spawns the gong and first sees it after the hop back
    a = [say(".modify rep 910 3000", "FALLBACK, setup: Brood of Nozdormu standing for 8743 (RequiredMinRepFaction 910), before the gong spawns"), w(1)] + \
        addi(21175, None, "the gong's item") + \
        [say(".gm on", "FALLBACK: the hop"), w(1), say(FB_DEM, "FALLBACK: the hop to Cenarion Hold, 1.5 km from the gong (beyond the 250 yd sight), while the stage spawns it"), w(8),
         mark("sg"), say(".wareffort setstage 7", "FALLBACK, the stage that spawns the gong: the core's war effort starts event 85 at GONG_WAIT (WE1)"), w(6),
         ] + list(GM_OFF) + [mark("gb"), say(FB_GONG_C, "FALLBACK: the hop back onto the gong's platform, GM off (a GM gets every quest object usable): the client "
                                                    "first sees the gong now, its quest active"), w(8)]
    a += [A({"click": {"object_entry": 180717}}, "the click on the Scarab Gong opens its quest dialog"), w(1.5)] + lread("gq", "return trtdlg()", "the quest dialog's title", wait=0.5)
    c = [E("go+ 180717", "wire", after="gb", within=12, mn=1, quote="WE1: the stage spawned the Scarab Gong 180717, seen by the lead back on the platform (`game_event_gameobject` 49451 / 85; rows on both modes)"),
         E("Bang a Gong", "lua", after="gq", before="gqe", mn=1, quote="GG1: the gong's quest dialog is 8743 \"Bang a Gong!\" (the core's GO quest menu; rows on both modes)")]
    ring = Step("Ring", "Ring: the gong spawns at the stage and its quest dialog is 8743 (WE1, GG1)", a, c, timeout=200)

    a = [mark("o0")] + [until("local r = trtturnin('Bang a Gong') if r == 'reward' then return true end trtaccept('Bang a Gong') return false", every=1, mx=25, mk="grw",
                     c="the lead takes 8743 from the gong and turns it in (the accept page, if there is one, and the reward are the lead's)"), lua("trtGr = GetTime() return 'si gr stamped'", "the ring's clock: this chunk runs right after the tick that pressed the reward"), w(2)] + \
        [hold_until("trtGr", 18, mx_extra=20, c="ring+18: the barrier opens at 14 s (1 + 5 + 8 s, `si:2312-2335`)")]
    c = [E(TXT["gg1"], "chat", after="grw", within=5, mn=1,
           quote="GG3: the world text \"..., Champion of the Bronze Dragonflight, has rung the Scarab Gong...\" within 5 s of the reward (`si:2382`, SendWorldText: a system line, read from the chat log; "
                 "text unverified); the rows send it since update 20261118600000: CHAT_TYPE_WORLD_TEXT with the ringing player's name for `$n`, a core change of 1181dev d6eb2e806)"),
         E("go~ 176147 state", "wire", after="grw", within=3, mn=1, quote="GG3: the roots 176147 open 1 s after the reward (`si:2384` eventTimer += 1000, `si:2316-2322`), 0-3 s"),
         E("go~ 176148 state", "wire", after="grw", within=8, mn=1, quote="GG3: the runes 176148 5 s later (`si:2322-2330`), by 8 s"),
         E("go~ 176146 state", "wire", after="grw", within=16, mn=1, quote="GG3: the barrier 176146 8 s after the runes (`si:2330-2335`), by 16 s")]
    opening = Step("Opening", "Opening: 8743 is turned in, the world text comes and the three gates move in turn (GG1, GG2, GG3)", a, c, timeout=120)

    a = [hold_until("trtGr", 30, mx_extra=20, c="ring+30: the war stage runs 10 s after the barrier (1 + 5 + 8 + 10 = 24 s, `si:2335-2346`), then the forced game event update"),
         lua("trtWeStage = nil return 'si we clear'"), say(".wareffort info", "FALLBACK, a GM read: the war effort's stage"), w(3)] + \
        lread("wa", "local s = tonumber(trtWeStage) return 'si wa stage=' .. tostring(trtWeStage) .. ((s == 8 or s == 9) and ' rung=ok' or ' rung=no')", "the stage read from the reply", wait=0.5)
    c = [E("rung=ok", "lua", after="wa", before="wae", mn=1, quote="GG4: 10 s after the barrier the war effort moves to GONG_RUNG, stage 8 (`si:2346`), and its next update moves it on to BATTLE, stage 9, at once (`he:1229-1260`: GONG_RUNG closes the gate event and sets WAR_EFFORT_STAGE_BATTLE in the same pass), so the read 20 s later finds 8 or 9; rows on both modes since update 20261118530000")]
    war = Step("War", "War: ten seconds on, the war effort is past the gong, stage 8 or 9 (GG4)", a, c, timeout=120)

    a = [lua("if trtWeStage0 then SendChatMessage('.wareffort setstage ' .. trtWeStage0, 'SAY') return 'si restore stage' end return 'si restore stage=noread'",
             "FALLBACK, restore: the stage the card found (only when Setup read one)"), w(2),
         lua("if trtWeGong0 then SendChatMessage('.wareffort setgongtime ' .. trtWeGong0, 'SAY') return 'si restore gong' end return 'si restore gong=noread'",
             "FALLBACK, restore: the gong ring time the card found (only when Setup read one)"), w(2)] + \
        addi(21176, -1, "restore: the item the quest gave is taken out again") + \
        [lua("trtWeStage = nil return 'si we clear'"), say(".wareffort info", "FALLBACK, a GM read: the war effort after the restore"), w(3)] + \
        lread("rs", "return 'si rs same=' .. tostring(trtWeStage == trtWeStage0)", "the restored stage equals the found one", wait=0.5) + \
        [mark("cn"), say(".variable 30053 0", "FALLBACK, a GM read: the gong's counter after the card (recorded: no GM command can reset it)"), w(2), mark("cne")]
    c = [E("rs same=true", "lua", after="rs", before="rse", mn=1, quote="restore: the war effort stage is back to what the card found")]
    restore = Step("Restore", "Restore: the stage and the gong time are put back", a, c, timeout=120)

    setup.actions.append(mark("ai"))
    steps = finish(setup, [ring, opening, war, restore])
    add("si-gong", "Scarab-Gong", "Silithus: the Scarab Gong's spawn, its quest and the opening of the Scarab Wall (WE1, GG1-GG4)", steps, 160, SETUP_WHY, [
        "Lead faction: One (Alliance): the gong's quest has no race mask. Measures WE1, GG1-GG4 (SHEET 5.1: Setup; Ring; Opening; War; Restore). THIS CARD RUNS ON i1 / i3 ONLY: it changes the server-wide war effort and the gong's saved counter. "
        "RUN ORDER ON ONE WORLD: run it alone, never inside si-tear's window (the opening aborts any Anachronos); the card needs the gong's counter unset (see Restore). "
        "FALLBACKs: the hops, god mode, `.event start 83`, `.modify rep 910 3000`, `.additem 21175`, `.wareffort setstage 7`. The click, the accept and the turn-in are the lead's own, GM off. "
        "THE GATES: event 83 \"AQ Gate\" spawns them; its end_time 2025-01-01 has passed on the lab clock, so the core's loop over the dated events stops it in the same update "
        "that the war effort starts it (`GameEventMgr.cpp:642-665`), and the lab never read it \" [active]\" (i1 / i3, 2026-11-16): no gate stood for the opening. Setup starts it "
        "(`.event start 83` moves its window to now, `GameEventMgr.cpp:92-97`) and reads \" [active]\" as a premise. What stays: event 83 runs on, the state the war effort asks for "
        "at stages 0-7 (`he:1132-1150`), until the world restarts and reloads the dated window. "
        "THE ORDER IN RING: the core writes the gong's \"can be used\" flag into the object as the client first sees it (`Object.cpp:526-535`, `GameObject.cpp:1336-1370`): "
        "8743 must be takeable then. It asks for Brood of Nozdormu (RequiredMinRepFaction 910), so the standing comes before the stage; and event 85 spawns the gong before it "
        "makes 8743 (a `game_event_quest` of 85) active (`GameEventMgr.cpp:703-725`), so a lead in sight of the gong's spot gets it unusable whatever his standing: the click found "
        "nothing to do on both modes (i1-20261116-120231, i3-20261116-120235). The lead waits in Cenarion Hold, 1.5 km off, while the stage spawns the gong and hops back after. "
        "A player standing by the gong when it spawns meets the same: an open core matter (the event's quests should be active before its objects spawn). "
        "RUN WITH --trt-owns-world alone on its world (i1 / i3 by default, any lab world, Linux or Windows). "
        "RESTORE IS A STEP: the runner restores only its `[env.sql]` / `[env.conf]` files whatever the play ends in (test-cases/README.md, Restore); the war effort lives in the "
        "server's memory and moves only by GM commands, so an abort before Restore leaves the stage set and the lab puts it back (`.wareffort setstage <found>`, `.wareffort setgongtime <found>`). "
        "CONSOLE: the red `FindScriptTargets ... id 6540 (target_param1: 180502)` (the Lesser Wind Stone's gossip script looks for a trap that is not spawned) is not "
        "expected: the update adds the two missing traps, so the Lesser Wind Stone's gossip script finds one on every world. "
        "RESTORE (what and how): the card records the stage and the gong ring time (`.wareffort info`) in Setup and puts both back (`.wareffort setstage`, `.wareffort setgongtime`), takes the quest item 21176 out (`.additem 21176 -1`) and reads the war effort again; "
        "the module's opening (`si:2354-2392`) and the core's war effort (`he:1166-1300`) change the gates and the events, and the events follow the restored stage by the core's own update. "
        "The gates are not closed again: the opening's UseDoorOrButton has no autoclose on these objects and the module's ResetAQGates is never reached (module defect 7, an open fix), "
        "so they stay open until event 83 respawns them; the next opening finds the barrier open and stops silently (\"Should not be open\"). "
        "The quest 8743 is rewarded on One and its reward 21176 taken out; the harness's quests_absent removes 8743 before the next run, and quests_rewarded marks its PrevQuestId 8742. "
        "WHAT CANNOT BE RESTORED: the saved counter VAR_WE_GONG_BANG_TIMES (30053, `ObjectMgr.h:625`) is read and written only by the gong's turn-in hook (`si:2427-2430`); `.variable 30053 <value>` writes only a nonzero value and `.wareffortset` sets resources only, so no GM command resets it to 0 "
        "(the SHEET assumed `.wareffortset 30053 0`). The opening runs only when the counter was 0, so the card still needs the lab's clear of 30053 before every rerun: the characters DB's `variables` row (`index` 30053; not `saved_variables`, `ObjectMgr.cpp:518-519`, `:624`) deleted "
        "and the server's memory cleared with it (a restart or `.reload variables` after the delete; the map in memory is what the turn-in reads). Setup's premise reads \"Not found variable 30053\", "
        "so a world where the clear was skipped cannot be judged instead of going red. "
        "Lab checks: the gates stand about 133 yd from the gong, inside the 250 yd sight (`Visibility.Distance.Continents`), so the client streams them (GG3's `go~`). "
        "Module defect 4 (the counter goes up before a silent failure when a gate is missing) has no player way (the gates exist) and no step judges it; it stays an open module fix, never accepted. "
        "KNOWN FAILS: none. The rows update 20261118530000 writes the opening (D13: the count, the roots, the runes, the barrier and the war stage) and 20261118600000 its world text (CHAT_TYPE_WORLD_TEXT puts the ringing player's name in for `$n` since 1181dev d6eb2e806; both in `depends`). About 3 min."],
        {})


SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the world proof"
CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, rewarded, absent, party="One", depends=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent, self.party = rewarded, absent, party
        self.depends = list(depends or [])
        self.trash, self.trash_why = TRASH[cid]
        self.timeout = timeout_of(est)


QUESTS = {
    "si-demitrian": ([], [7785, 7786, 7787]),
    "si-windstones": ([], []),
    "si-solenor": ([], [7636]),
    "si-colossus": ([], []),
    "si-larksbane": ([8314], [8315]),
    "si-romankhan": ([], []),
    "si-tear": ([8303], [8305, 8519]),
    "si-fieldduty-a": ([], [8507, 8508, 8780, 8781]),
    "si-fieldduty-h": ([], [8731, 8732]),
    "si-gong": ([8742], [8743]),
}


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party="One", depends=None):
    """`depends` adds a card's own dependencies; its rows updates beyond ROWS_UPDATES are in ROWS_UPDATES_BY_CARD."""
    rewarded, absent = QUESTS[cid]
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, rewarded, absent, party, depends))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Silithus/si_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Silithus/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-silithus loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the option clicks and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    ex = c.cid in ("si-colossus", "si-tear", "si-gong")
    if not ex:
        L.append("map = 1")
        L.append("instanced = false")
    L.append('module = "mod-zone-silithus"')
    L.append("exclusive_world = %s" % ("true" if ex else "false"))
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "si"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Silithus"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-silithus/",')
    L.append("]")
    L.append('dungeon = "Silithus"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-silithus/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []) + c.depends:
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
    for fn in (card_demitrian, card_windstones, card_solenor, card_colossus, card_larksbane, card_romankhan, card_tear, card_fieldduty_a, card_fieldduty_h, card_gong):
        fn()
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
