#!/usr/bin/env python
"""The Orgrimmar test card: the generator of test-cases/Orgrimmar/Shenthul/og-shenthul-salute/card.toml (1 card, id `og-*`).

Spec: test-cases/Orgrimmar/SHEET.md (the row ids of section 1 are cited in the quotes, with the module / rows lines; section 5 is the card
plan, section 4 the seat). One file for the one planned unit, played on a C++ world (mod-zone-orgrimmar loaded) and on a rows world (the module
not loaded, the rows package og-rows applied). `python og_cards.py` writes the card; `--check` writes nothing and exits 1 when a file differs.
The helpers up to the line `# ==== Orgrimmar pieces` are those of test-cases/Elwynn-Forest/el_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Orgrimmar/og_cards.py"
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
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]




# ==== Orgrimmar pieces
SHEN = "Shenthul"
SHEN_ENTRY = 3401
SHEN_GUID = 6594
QUEST = "The Shattered Salute"
QUEST_ID = 2460
CPP_CLASS = "npc_shenthulAI"
ROWS_CLASS = "CreatureEventAI"
SALUTE_CHAT = "You salute %s with respect." % SHEN
HIS_SALUTE = "emote 66 by %d" % SHEN_ENTRY
# Shenthul's one spawn (`cre:59`, SHEET 1.1): the hop is `.go creature` (his live spot); the same-level read is against the base spot.
SHEN_GO = ".go creature %d" % SHEN_GUID
SHEN_XYZ = (1771.21, -4284.42, 7.84054)
# The click's reach: the quest giver must stand inside the interaction distance (5 yd).
NEAR = 5
T_QC = "'" + QUEST + "'"

LUA_OG = (
    "function trtqs(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd, co, cm = GetQuestLogTitle(i) "
    "if ti == t then if cm == 1 then return 'og q complete=yes' elseif cm == -1 then return 'og q complete=failed' end return 'og q complete=no' end end "
    "return 'og q absent' end "
    "function trtoffer(t) local o = { GetGossipAvailableQuests() } for i = 1, table.getn(o), 2 do if string.find(tostring(o[i]), t, 1, true) then "
    "return (i + 1) / 2 end end return 0 end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd = GetQuestLogTitle(i) "
    "if ti == t and not hd then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'og abandon asked' end end return 'og abandon none' end "
    "if not trtGW then trtGW = CreateFrame('Frame') trtGW:RegisterEvent('CHAT_MSG_SYSTEM') trtGW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end "
    "return 'og helpers'")


def quest_read(tag, what):
    """The quest log by title: `og q complete=yes | failed | no` or `og q absent`; the marks `tag` / `tage` bound the line's window."""
    return [mark(tag), lua("return trtqs(%s)" % T_QC, what), w(1), mark(tag + "e")]


def qline(state):
    return "og q " + state


def salute(tag, why):
    """A player's /salute at Shenthul: the pick first (TargetByName lands a frame late, so DoEmote waits for it), then the emote."""
    return [pick(SHEN, every=0.5, mx=8), w(0.5), mark(tag),
            lua("DoEmote('SALUTE') return 'og salute'", why), w(1)]


def accept(tag, c):
    """The quest from Shenthul's own dialog: the click opens his gossip window, the quest is picked from its list by title, the detail panel
    is accepted as a player does. The offer premise is read from the window; the mark `tag` is the accept."""
    return [mark(tag + "c"), A({"click": SHEN_GUID}, c),
            until("return (GossipFrame:IsVisible() and GetGossipAvailableQuests() ~= nil) or QuestFrame:IsVisible()", every=0.5, mx=14),
            w(0.5),
            lua("return 'og offer=' .. (trtoffer(%s) > 0 and 'yes' or 'no')" % T_QC, "the dialog lists the quest by its title"), w(1), mark(tag + "ce"),
            lua("local n = trtoffer(%s) if n > 0 then SelectGossipAvailableQuest(n) return 'og pick=' .. n end return 'og pick=none'" % T_QC,
                "the quest is picked from his list as a player does"),
            until("return QuestFrameDetailPanel:IsVisible()", every=0.5, mx=10),
            w(0.5), mark(tag),
            lua("AcceptQuest() return 'og accept'", "the accept: his quest hook runs (the client's own AcceptQuest, never `.quest add`)"), w(0.5)]


def abandon(tag, c):
    return [lua("return trtabandon(%s)" % T_QC, c), w(1)] + quest_read(tag, "the log after the abandon")


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-orgrimmar loaded: npc_shenthulAI) and on a rows world (rows run: i3 / w1, "
             "the module not loaded, the rows package og-rows applied: CreatureEventAI). The world picks the mode; the card neither cleans nor switches it. "
             "ROWS STAY RED until og-rows is applied: before it Shenthul is a ReactorAI on a rows world, the W2 premise fails and the run is cannot judge by "
             "design (SHEET 5; D1, the rows defect), so do not run it there. WORLD PROOF (W2): `.npc aiinfo` on Shenthul in the Setup; the AI class is the "
             "mode read (npc_shenthulAI on C++, CreatureEventAI on rows). THE SEAT: Rogo, an Orc Rogue of level 60, Horde, alone (no companion, no group: "
             "a group would bring the party offer, SH12); he has neither done 2460 nor 2458. Rogo has no class spells and the card casts none: the quest "
             "is taken from the dialog, the salute is the /salute emote, everything else is a read. Quote keys: og = modules/mod-zone-orgrimmar/src/"
             "orgrimmar.cpp, cre = sql/base/tw_world_creature.sql, w0510 = the world update of his template, w0507 = the world update of the quests; the "
             "lines are those of the SHEET. RERUN: Shenthul is left reset (the fail resets him) and Rogo without 2460, so the next run may start at once. "
             "After an aborted run wait 70 s (his count and window end), then rerun: the Setup's fallback removes a left-over 2460 from the log.")
SETUP_WHY = ("the fixed cost of a Shenthul run: one hop to his spawn, the world read (W2) and the quest premise; a one-unit subject cannot make it smaller")
TRASH = ("the card plays at one spot (Shenthul's spawn in the Cleft of Shadow, reached by one hop); Rogo is Horde, so the Orgrimmar Grunts "
         "21-36 yd away are friendly and nothing is cleared, read or attacked but Shenthul")


def same_level(tag, near):
    """Rogo's own place after the hop, against Shenthul's spawn (`cre:59`): the GM `.gps` reads the selection, so Rogo selects himself first."""
    x, y, z = SHEN_XYZ
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Rogo's own place: the GM `.gps` reads the selection, Rogo"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Rogo's place after the hop"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'og same-level noread' end local dz = math.abs(trtGZ - %.4f) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'og same-level ok ' .. t end return 'og same-level off ' .. t" % (z, x, y, near),
                "the same-level read of Shenthul's spot"),
            w(1), mark(tag + "e")]


def gm_off():
    return [say(".gm visible on", "Rogo is visible first: a player is seen by those around him"), w(1), say(".gm off"), w(1)]


def fresh_pick():
    """ClearTarget lands a frame late: the first tick after it can still read the unit it cleared, so the pick waits a second before its first tick."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"), w(1)]


def setup():
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_OG, "the card's Lua helpers: the quest read by title, the offer index, the abandon"),
            say(SHEN_GO, "FALLBACK, setup: the one hop to Shenthul's spawn %d on map 1 (`cre:59`), `.go creature` follows the live spot; the walk through "
                         "Orgrimmar to the Cleft of Shadow is the travel a player does once and the card does not measure" % SHEN_GUID),
            w(8)] + fresh_pick() + [
        pick(SHEN, every=0.5, mx=20)] + barrier("gb") + [
        w(1), mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
        lua("TargetUnit('player') return 'og self'", "Rogo selects himself: a GM `.quest remove` acts on the selected player"), w(0.5),
        lua("if string.find(trtqs(%s), 'absent', 1, true) then return 'og leftover=no' end SendChatMessage('.quest remove %d', 'SAY') return 'og leftover=yes'"
            % (T_QC, QUEST_ID),
            "FALLBACK, setup: a 2460 left in the log by an aborted run is removed (the premise below is read again); not taken by the card"), w(1.5)] + \
        quest_read("q0", "the quest read: Rogo does not hold it (premise)") + same_level("sl", NEAR) + gm_off() + [mark("su")]
    chk = [E("seen %d" % SHEN_ENTRY, "wire", after="s0", before="su", mn=1,
             quote="SH1: one Shenthul 3401 comes into view at the live spot of guid %d after the hop (`cre:59`)" % SHEN_GUID),
           E(CPP_CLASS, "chat", any_=[ROWS_CLASS], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Shenthul answers `.npc aiinfo` with %s (the C++ world, `og:112-115`) or %s (the rows world once og-rows is applied); neither "
                   "(a ReactorAI on a rows world before og-rows, D1), and the world cannot be judged" % (CPP_CLASS, ROWS_CLASS)),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(qline("absent"), "lua", after="q0", before="q0e", mn=1, premise=True,
             quote="SH2: the seat holds no 2460 before the card takes it (a Horde Rogue who has not done it; the card never turns it in); otherwise cannot judge"),
           E("og same-level ok", "lua", after="sl", before="sle", mn=1, premise=True,
             quote="the hop put Rogo on Shenthul's level (|dz| < 3 yd) within %d yd (2D) of his spawn 1771.21 -4284.42 7.84054 (`cre:59`; `.go creature` "
                   "lands on the live spot): the click and the salutes are made from his side; otherwise cannot judge" % NEAR),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: one hop to Shenthul, the world read (W2), the seat without 2460", acts, chk, control=True)


def card_salute():
    # ---- Accept
    acts = accept("a", "the player's click on Shenthul (faction 126, npc_flags 19): his gossip window opens with the quest list") + \
        quest_read("qa", "SH2: the quest is in the log, not complete")
    s1 = Step("Accept", "Rogo takes The Shattered Salute from Shenthul's own dialog (SH1, SH2)", acts, [
        E("og offer=yes", "lua", after="ac", before="ace", mn=1, premise=True,
          quote="SH1: his gossip window lists \"%s\" for a Horde Rogue (`w0507b:7329`, `w0507:2582`: Rogue, Horde races, level 20); otherwise cannot judge (SHEET 7 point 2)" % QUEST),
        E("og accept", "lua", after="a", within=3, mn=1, premise=True,
          quote="SH2: the accept went out through the quest dialog (`QuestHandler.cpp:163`, `Player.cpp:14988-14998`: the hook runs only with a quest giver); otherwise cannot judge"),
        E(qline("complete=no"), "lua", after="qa", before="qae", mn=1,
          quote="SH2: the quest is in the log, incomplete (`og:117-125` marks the accepter; the quest itself is the core's accept)")])
    # ---- Early
    # The accept's own moment is taken again in this step (the wait's mark is the "og accept" line's stamp), so the 6 s count is
    # judged here: the judge never lets a window leave the step that sets its mark.
    acts = [A({"wait_for": {"log": "lua", "text": "og accept", "within": 5, "after": "ac", "mark": "a1"}},
              "the accept's moment again, as this step's mark: the stamp of the `og accept` line of the Accept step")] +         salute("e", "SH4: a salute before his salute (a player's /salute with Shenthul targeted)") +         quest_read("q2", "SH4: the quest after the early salute") + [
        A({"wait_for": {"log": "wire", "text": HIS_SALUTE, "within": 14, "after": "a1", "mark": "h"}},
          "his salute, 6 s after the accept (`og:96-98`): the step waits for it before the salute back"), w(0.5)]
    s2 = Step("Early", "Rogo salutes at once, before Shenthul has: nothing happens; 6 s after the accept Shenthul salutes (SH3, SH4)", acts, [
        E(SALUTE_CHAT, "chat", after="e", before="a1+5", mn=1, premise=True,
          quote="SH4: the client's /salute reached the targeted Shenthul within 5 s of the accept, before his salute can come (the chat line \"You salute Shenthul with respect.\"; "
                "`ChatHandler.cpp:1047`, `:1055-1056`); an empty target or a late salute is cannot judge (SHEET 7 point 3)"),
        F(qline("complete=yes"), "lua", after="e", before="q2e",
          quote="SH4: a salute before his salute does nothing: `CanEmote` is still false (`og:70`); rows: the RECEIVE_EMOTE event fires in phase 2 only"),
        E(qline("complete=no"), "lua", after="q2", before="q2e", mn=1,
          quote="SH4: a second after the early salute the quest is still incomplete (`og:70`)"),
        F(HIS_SALUTE, "wire", after="a1", before="a1+4",
          quote="SH3: no salute of his in the first 4 s after the accept: the count is 6 s (`og:62`, `og:96`; rows: the precise timer while alive 3401001, armed at 6001 ms by the accept)"),
        E(HIS_SALUTE, "wire", after="a1+4", within=5, mn=1, mx=1,
          quote="SH3: 4 to 9 s after the accept Shenthul salutes once, emote 66 EMOTE_ONESHOT_SALUTE, and the 60 s window opens (`og:96-101`; rows: the "
                "precise timer while alive 3401001 at 6001 ms, the update the C++ 6000 ms count ends in, in a fight too)")])
    # ---- Salute
    acts = [w(2)] + salute("p", "SH5: the salute in the window (a player's /salute with Shenthul targeted)") + \
        quest_read("q3", "SH5: the quest after the salute in the window") + [w(0.5)]
    s3 = Step("Salute", "Rogo salutes back while the window is open: the quest is complete (SH5)", acts, [
        E(SALUTE_CHAT, "chat", after="p", before="q3e", mn=1, premise=True,
          quote="SH5: the /salute reached the targeted Shenthul (the chat line); otherwise cannot judge"),
        E(qline("complete=yes"), "lua", after="q3", before="q3e", mn=1,
          quote="SH5: a salute in the open window completes 2460 (`og:68-73` -> `AreaExploredOrEventHappens`, `Player.cpp:15952-15974`); rows: R1 E3 -> QUEST_EXPLORED")])
    # ---- Again
    acts = abandon("ab", "the quest is dropped from the log by the client (SelectQuestLogEntry, SetAbandonQuest, AbandonQuest); 2460 is never turned in, a reward would "
                         "lock the seat out of the next run") + \
        accept("a2", "the second click on Shenthul: a fresh accept, as at the first") + \
        quest_read("qb", "SH3: the second accept holds the quest, incomplete") + [
        A({"wait_for": {"log": "wire", "text": HIS_SALUTE, "within": 14, "after": "a2"}},
          "his second salute, 6 s after the second accept: the card's clock below starts at it"),
        lua("trtH2 = GetTime() return 'og clock'", "the card's clock: the second salute, where his 60 s window starts"), w(0.5)]
    s4 = Step("Again", "The quest is abandoned and taken again: Shenthul, reset by the success, salutes again (SH3)", acts, [
        E(qline("absent"), "lua", after="ab", before="abe", mn=1, premise=True,
          quote="SH3: the abandon took the quest out of the log (a completed, never rewarded quest can be taken again, `Player.cpp:14668-14678`); otherwise cannot judge"),
        E("og offer=yes", "lua", after="a2c", before="a2ce", mn=1, premise=True,
          quote="SH1: his dialog lists \"%s\" again; otherwise cannot judge" % QUEST),
        E("og accept", "lua", after="a2", within=3, mn=1, premise=True,
          quote="SH2: the second accept went out through the dialog (the hook runs again, `og:121-122`); otherwise cannot judge"),
        E(qline("complete=no"), "lua", after="qb", before="qbe", mn=1, premise=True,
          quote="SH2: the second accept holds the quest, incomplete; otherwise cannot judge"),
        F(HIS_SALUTE, "wire", after="a2", before="a2+4",
          quote="SH3: no salute of his in the first 4 s after the second accept: a fresh 6 s count (`og:62`, `og:96`)"),
        E(HIS_SALUTE, "wire", after="a2+4", within=5, mn=1, mx=1,
          quote="SH3: 4 to 9 s after the second accept Shenthul salutes once again (`og:96-101`): the success reset him (`og:73`, `Reset`), so the count starts "
                "anew; rows: the salute's script sets phase 0, the quest start script sets phase 1 and the 6 s timer")])
    # ---- Lapse
    # His second salute is taken again as this step's mark h2 (the wait finds the line already logged and takes its stamp), so the
    # 60 s window is judged against it here, not only by the card's Lua clock.
    acts = [A({"wait_for": {"log": "wire", "text": HIS_SALUTE, "within": 5, "after": "a2", "mark": "h2"}},
              "his second salute again, as this step's mark: the stamp of the line the Again step waited for"),
            until("return trtH2 ~= nil and GetTime() - trtH2 >= 54", every=1, mx=70, c="the card's clock: 54 s after his second salute, 6 s before the window ends")] + \
        quest_read("q4", "SH7: the quest 54 s into the window: not failed yet") + [
        until("return trtH2 ~= nil and GetTime() - trtH2 >= 63", every=1, mx=15, c="the card's clock: 63 s after his second salute, 3 s after the window ends")] + \
        quest_read("f", "SH7: the quest after the 60 s with no salute: failed") + [
        pick(SHEN, every=0.5, mx=8), w(0.5), mark("p2"),
        lua("DoEmote('SALUTE') return 'og salute'", "SH8: a salute after the fail (a player's /salute with Shenthul targeted)"), w(1)] + \
        quest_read("q5", "SH8: the quest after the late salute") + [
        lua("ToggleQuestLog() return 'og log'", "the player opens the quest log (the key L) for the shot"), w(1.5),
        A({"shot": "log"}, "the quest log with the failed Shattered Salute"), w(1),
        lua("ToggleQuestLog() return 'og log closed'", "the log is closed again"), w(0.5)]
    s5 = Step("Lapse", "Rogo does not salute: the 60 s run out and the quest fails; a salute after it does nothing (SH7, SH8)", acts, [
        E(qline("complete=no"), "lua", after="h2+52", before="h2+59", mn=1,
          quote="SH7: 52-59 s after his salute (the read at 54 s by the card's clock) the quest is still incomplete, not failed early (`og:80-92`: the "
                "window counts 60 s, `og:100`; rows: the precise timer while alive 3401002 at 60001 ms, the update the C++ 60000 ms ends in, in a fight too)"),
        E(qline("complete=failed"), "lua", after="h2+61", before="h2+67", mn=1,
          quote="SH7: 61-67 s after his salute (the read at 63 s), with no salute from Rogo, the quest is failed: the log flag reads -1 (`og:80-89` -> "
                "`FailQuest`, `Player.cpp:15398-15429`; rows: the 60001 ms timer event 3401002 -> FAIL_QUEST 70 on the remembered player)"),
        F(HIS_SALUTE, "wire", after="h2+1", before="q5e",
          quote="SH3 / SH7: one salute per accept: none of his after the second one, through the fail and the late salute (`og:57-64`: the fail resets "
                "him; rows: the timer events are one-shot and phase 0 follows the fail)"),
        E(SALUTE_CHAT, "chat", after="p2", before="q5e", mn=1, premise=True,
          quote="SH8: the late /salute reached the targeted Shenthul (the chat line); otherwise cannot judge"),
        E(qline("complete=failed"), "lua", after="q5", before="q5e", mn=1,
          quote="SH8: a salute after the fail does nothing: the quest stays failed (`og:68`: the status is no longer incomplete; rows: the condition QUESTTAKEN 9 value 1)"),
        EYES("log", "SH7: the quest log shows The Shattered Salute failed; read by eyes")])
    # ---- Clean
    acts = abandon("cl", "Clean: the quest is dropped from the log by the client; the card leaves Rogo without 2460") + [
        lua("if string.find(trtqs(%s), 'absent', 1, true) then return 'og stuck=no' end TargetUnit('player') SendChatMessage('.quest remove %d', 'SAY') return 'og stuck=yes'"
            % (T_QC, QUEST_ID),
            "FALLBACK, clean up: only if the client's abandon left the quest in the log (SHEET 7 point 7), the GM removes it"), w(1.5)] + \
        quest_read("cr", "the log after the clean-up")
    s6 = Step("Clean", "The quest is gone from the log and Shenthul stands reset for the next run", acts, [
        E(qline("absent"), "lua", after="cr", before="cre", mn=1,
          quote="the card leaves the world as found: Rogo without 2460 (`AbandonQuest`; `Commands.cpp:4179-4185` as the fallback); Shenthul was left reset by the fail (`og:57-64`), so the next run may start at once")])
    add("og-shenthul-salute", "Orgrimmar: Shenthul and The Shattered Salute -- accept, early salute, salute in the window, a second accept, the lapse (W2, SH1-SH5, SH7, SH8)",
        finish(setup(), [s1, s2, s3, s4, s5, s6]), 150,
        ["Measures W2, SH1-SH5, SH7, SH8 (SHEET 5). The C++ run (i2 / w2) is expected green on every step. The rows run (i3 / w1) is green only once the rows "
         "package og-rows (R1) is applied and the world restarted; before it the W2 premise fails (a ReactorAI) and nothing is judged. The salute window is 60 s "
         "from his salute, so the card waits it out (the Lapse reads at 54 s and 63 s by its own Lua clock from his second salute, and the judge reads "
         "them against that salute's wire stamp: 52-59 s not failed, 61-67 s failed); there is no scaling. "
         "Quest 2460 is never turned in (not repeatable, and a reward would lock the seat out of the next run). The first-run points are SHEET 7: the dialog "
         "(point 2), the salute's target (point 3), the failed flag (point 4), the abandon of a failed quest (point 7). The judge never lets a window leave "
         "the step that sets its mark, so a moment of an earlier step is taken again by a wait_for whose mark takes the matched line's own stamp: the "
         "accept's `og accept` line as `a1` in Early (his salute 4-9 s after it, none before 4 s), his second salute as `h2` in Lapse. Again judges its own "
         "accept `a2` the same way (4-9 s)."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Orgrimmar/og_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Orgrimmar/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with og-rows applied and the module not loaded.")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(SETUP_WHY))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-orgrimmar"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "og"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Orgrimmar"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-orgrimmar/",')
    L.append("]")
    L.append('dungeon = "Orgrimmar"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-orgrimmar/", "rows:20261110150000", "rows:20261117060000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["Rogo"]')
    L.append("group = false")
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
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:
                line = "  %s, %s," % (tv({"mark": d["shot"]}), tv(d))
            else:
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
    def __init__(self, cid, group, title, steps, est, header, trash_why):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.header, self.trash_why = header, trash_why
        self.timeout = timeout_of(est)


def add(cid, title, steps, est, header):
    CARDS.append(Card(cid, "Shenthul", title, steps, est, header, TRASH))


def main():
    card_salute()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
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
