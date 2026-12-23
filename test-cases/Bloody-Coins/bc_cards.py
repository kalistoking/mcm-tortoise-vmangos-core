import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Bloody-Coins/bc_cards.py"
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
    """Select a unit as a player: re-pick by name until it is the target."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False, literal=False):
    d = {"expect": text}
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
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", before=None, premise=False, any_=None):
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
    if premise:
        d["premise"] = True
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
        st.checks = list(st.checks) + ([dict(FERR(mk))] if st.ferr else [])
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True):
        self.name = name
        self.ferr = ferr
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout


# ==== the floor table (no literal teleport point here: every hop is a `.go creature`; the table is kept so the generator checks like its siblings)
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "bc_floor.tsv"), "test-cases/Bloody-Coins/bc_cards.py", check=CHECK_ONLY)

# ==== Bloody Coins pieces
COIN = 50015
TRIXY, TRIXY_GUID, TRIXY_AT = "Trixy Gollavix", 2562353, (-13239.2, 228.144)
FERGUS, FERGUS_ENTRY = "Fergus", 80927
SPECT_GUID, SPECT_AT = 2554874, (-13252.1, 265.141)  # the spawn of Arena Spectator 50017 in the stands, 50 yd from the landing point
LAND = (-13233.06, 218.71)
BUFFS = [(2379, "Speed (15 seconds): 1 Bloody Coin", 1), (12178, "Stamina (30 minutes): 3 Bloody Coin", 3), (12176, "Intellect (30 minutes): 3 Bloody Coin", 3),
         (12174, "Agility (30 minutes): 3 Bloody Coin", 3), (12179, "Strength (30 minutes): 3 Bloody Coin", 3), (12177, "Spirit (30 minutes): 3 Bloody Coin", 3)]
BUFF_NAMES = ["Speed", "Stamina", "Intellect", "Agility", "Strength", "Spirit"]

LUA_BC = (
    "trtNt = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil "
    # the record: the `.gps` parse, the replies of `.npc info` and `.npc aiinfo` (by their first field), and the notification as the client shows it
    # (a UI error, a UI info or a system message: which event benilla fires for SMSG_NOTIFICATION is unverified, so all three):
    # any "Not enough" line, and which wording it has (the item's name "Bloody Coin", or the module's "Blood Coins"), recorded
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'UI_ERROR_MESSAGE', 'UI_INFO_MESSAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end end "
    "if string.find(m, 'Not enough', 1, true) then trtNt.n = (trtNt.n or 0) + 1 trtNt.t = m "
    "if string.find(m, 'Bloody Coin', 1, true) then trtNt.fx = (trtNt.fx or 0) + 1 end "
    "if string.find(m, 'Blood Coins', 1, true) then trtNt.old = (trtNt.old or 0) + 1 end end end) end "
    "trtNt = {} return 'bc watch' end "
    "function trtntr(tag) local n = trtNt.n or 0 return 'bc ' .. tag .. ' got=' .. (n > 0 and 'yes' or 'no') .. ' bloody=' .. ((trtNt.fx or 0) > 0 and 'yes' or 'no') "
    ".. ' old=' .. ((trtNt.old or 0) > 0 and 'yes' or 'no') .. ' n=' .. n .. ' text=' .. tostring(trtNt.t) .. ' end' end "
    # a unit as One sees it: the selected unit is the name, alive, near
    "function trtunit(n) if UnitName('target') ~= n then return 'bc unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'bc unit=dead' end return 'bc unit=ok ' .. (CheckInteractDistance('target', 2) and 'near' or 'far') end "
        # the target as it stands a second after a TargetByName (the target comes a frame late, so the pick and the read are two chunks)
    "function trtgone(n) if UnitExists('target') and UnitName('target') == n then return 'bc gone=no' end return 'bc gone=yes' end "
    # the count of an item in the bags (benilla's 1.12 API has no GetItemCount), a bag scan with a trailing delimiter
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbag(tag) return 'bc bag ' .. tag .. ' 50015=' .. trtcount(50015) .. ' end' end "
    # an open gossip frame: the options and the page text (its first 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'bc ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'bc ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) end "
        # the pick of option n as a player clicks it: only an option the frame shows is picked (a rows default page shows none), so a
    # missing option is said (`sel=open none`) and never sent; the premise is the open dialog (`sel=open`)
    "function trtsel(n) if not (GossipFrame and GossipFrame:IsVisible()) then return 'bc sel=closed' end "
    "local o = { GetGossipOptions() } if n > table.getn(o) / 2 then return 'bc sel=open none' end SelectGossipOption(n) return 'bc sel=open picked' end "
    "function trtfr(tag) return 'bc ' .. tag .. ' frame=' .. ((GossipFrame and GossipFrame:IsVisible()) and 'open' or 'closed') end "
    "return 'bc helpers'")

GM_OFF = [say(".gm off", "One is a player again: the dialogs, the picks and the teleport are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.additem`, `.unaura`, `.list auras` and `.gps` take the server's selection, One")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; the player selects himself first (`.gps` reads the selection). A plain wait, not a wait_for."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid, or by its exact name (a summon has no guid)."""
    return A({"click": guid}, c)


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'bc ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def aiinfo_read(what, tag="ai"):
    """The class of the selected unit, recorded only: neither script has a GetAI, so the class does not tell the worlds apart (no in-card world proof)."""
    return [lua("trtAi = nil return 'bc ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: the AI class of %s, recorded" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def self_gps(tag, why):
    """The player's own place: he selects himself, `.gps` answers, waited for by an `until` (a plain clock, never a wait_for)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'bc %s armed'" % tag, "the player's own place: the `.gps` reads the selection"), w(0.5),
            mark(tag), say(".gps", why), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def unit_gps(tag, name, why):
    """The place of the named unit: One picks it, `.gps` answers."""
    return [pick(name, every=0.5, mx=16), w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'bc %s armed'" % tag), mark(tag), say(".gps", why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def dist_read(tag, x, y, hi):
    """The distance of the last `.gps` place from (x, y): `bc <tag> ok d=..` within `hi` yd, else `bc <tag> off d=..`."""
    return [lua("if not (trtGX and trtGY) then return 'bc %s noread' end local d = math.sqrt((trtGX - (%.3f)) ^ 2 + (trtGY - (%.3f)) ^ 2) "
                "if d <= %g then return 'bc %s ok d=' .. string.format('%%.1f', d) end return 'bc %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, hi, tag, tag),
                "the distance of the read place from (%g, %g)" % (x, y)), w(1), mark(tag + "e")]


def bagread(tag, what):
    return lread(tag, "return trtbag('%s')" % tag, what)


def auras(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def dialog(tag, name, target, what):
    """The click on the NPC (a player's), its dialog waited for up to 3 s, its page recorded (a substring is read, never the whole text)."""
    return pick_unit(name) + [click(target, "the click on %s opens %s" % (name, what)),
                              until("if GossipFrame and GossipFrame:IsVisible() then return true end return false", every=0.5, mx=6, c="the dialog opens within 3 s"),
                              w(0.5)] + lread("g_" + tag, "return trtgossip('%s')" % tag, "a record, not judged: the gossip page's options and text (benilla's, unverified)", wait=0.5)


def clean_coins(tag, why):
    """The coin scan `tag`, a Lua-built `.additem 50015 -<n>` when it is not 0 (the command needs the full count), and the scan again."""
    return [SELF, w(0.5)] + bagread(tag, "the coins in the bags before the clean-up") + [
        lua("local n = trtcount(50015) if n > 0 then SendChatMessage('.additem 50015 -' .. n, 'SAY') return 'bc %s cleaned ' .. n end return 'bc %s clean'" % (tag, tag),
            "FALLBACK, %s: the coins in the bags go (`.additem` with the negative of the full count)" % why), w(1.5)] + bagread(tag + "b", "the coins in the bags after the clean-up")


def unaura_all():
    out = [SELF, w(0.5)]
    for sp, _, _ in BUFFS:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by a buy)" % sp), w(0.5)]
    return out


def start_acts():
    return [mark("s0"), say(".gm on"), w(1),
            lua(LUA_BC, "the card's Lua helpers: the record of `.gps`, `.npc info`, `.npc aiinfo` and the notification, the bag scan, the gossip page and the pick"),
            lua("return trtwatch()", "the record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]


def gm_hop(guid, why):
    return [say(".go creature %d" % guid, why), w(8)]


# ---------------------------------------------------------------------------------------------------------------------------------------- bc-vendor
BANNED_AURAS = [sp for sp, _, _ in BUFFS]


def card_vendor():
    # Setup
    acts = start_acts() + gm_hop(TRIXY_GUID, "FALLBACK, setup: the hop to Trixy Gollavix in the arena's south-west gallery (no game_tele names the place)")
    acts += pick_unit(TRIXY) + lread("v0", "return trtunit('%s')" % esc(TRIXY), "Trixy Gollavix: alive, near")
    acts += self_gps("p0", "FALLBACK, a GM read: One's place, the hop's landing") + dist_read("p0", TRIXY_AT[0], TRIXY_AT[1], 6)
    acts += pick_unit(TRIXY) + npcinfo("ni0", "FALLBACK, a GM read: Trixy's flags and faction before the dialog")
    acts += aiinfo_read("the selected Trixy Gollavix")
    acts += clean_coins("c0", "setup: a leftover of an aborted run")
    acts += unaura_all() + auras("a0", "One's own auras: none of the buffs before the run")
    acts += [lua("trtNt = {} return 'bc nt armed'", "the record of notifications is armed"), clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("bc unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Trixy is alive and selected after the hop; otherwise cannot judge"),
           E("bc p0 ok", "lua", after="p0", before="p0e", mn=1, premise=True,
             quote="the hop put One within 6 yd of Trixy's spot (%g, %g; she stands still, wander 0 and movement 0): the click reaches her; otherwise cannot judge" % TRIXY_AT),
           E("Faction: 1690.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="Trixy is faction 1690 (neutral to both factions) before the dialog"),
           E("npcFlags: 1.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="Trixy stands with the gossip flag (`npcFlags: 1.`) before the dialog"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came; neither script has a GetAI, so the class does not tell the worlds apart and no clause reads it: recorded in the chat log"),
           E("bc bag c0b 50015=0 end", "lua", after="c0b", before="c0be", mn=1, premise=True, quote="One holds no Bloody Coin before the run (a leftover is removed); otherwise cannot judge"),
           aura_premise("a0")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True, quote="One has no aura %d before the run (`.unaura` first); otherwise a buy's aura cannot be told from a leftover" % sp)
            for sp in BANNED_AURAS]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: the hop to Trixy, god mode, the premises, the AI class recorded, no coins, no buff", acts, chk, control=True)

    # Broke / Short: a buy of Stamina with too few coins. The notification (V9's client text) is read in a step of its own after
    # each: the rows send it as a TALK chat type 11 (a notification), the module as `SendNotification`.
    def fail_step(name, text, coins, n, quote_cost):
        t = "f%d" % n
        pre = []
        if coins:
            pre += [SELF, w(0.5), say(".additem %d %d" % (COIN, coins), "FALLBACK, setup: %d coins by `.additem` (the coin source is a PvP kill in the arena, the core's, not this module's)" % coins), w(1)]
            pre += bagread("bp%d" % n, "the coins in the bags after the `.additem`")
        a = pre + dialog("h%d" % n, TRIXY, TRIXY_GUID, "her dialog")
        a += [lua("trtNt = {} return 'bc nt armed'", "the record of notifications is armed afresh")]
        a += lread(t, "return trtsel(2)", "One picks option 2, Stamina (a player's click on it): %s" % quote_cost, wait=1.0)
        a += lread("fr%d" % n, "return trtfr('fr%d')" % n, "the dialog after the failed buy: open or closed (item 1), at about %s+1" % t, wait=1.0)
        a += bagread("bg%d" % n, "the coins in the bags at about %s+2" % t)
        a += auras("a%d" % n, "One's own auras at about %s+3: no Stamina" % t)
        a += gps_probe("fg%d" % n) + [mark("fe%d" % n), lua("CloseGossip() return 'closed'", "the dialog is closed, whatever state it was left in"), w(1)]
        c = []
        if coins:
            c.append(E("bc bag bp%d 50015=%d end" % (n, coins), "lua", after="bp%d" % n, before="bp%de" % n, mn=1, premise=True,
                       quote="the `.additem` put %d coins in the bags; otherwise cannot judge" % coins))
        c.append(E("bc h%d options=" % n, "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1, premise=True,
                   quote="a gossip frame opens within 3 s of the click (the record carries the page line, not `closed`); otherwise the click missed and the step cannot be judged"))
        if n == 1:
            # V1 is judged once, here; the rows' Trixy page shows the same six options
            c += [E("options=6 ", "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1,
                    quote="V1: the hello shows six options (`bc:25-35`: actions 1001-1006, page 90316); the rows' default page shows none (D1)"),
                  E("Peace is bad for business", "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1,
                    quote="V1: the page is 90316 \"Peace is bad for business.\" (benilla's text, a tolerant substring, unverified)"),
                  E("[Speed (15 seconds): 1 Bloody Coin", "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1,
                    quote="V1: the first option is \"Speed (15 seconds): 1 Bloody Coin\" (`bc:27`, benilla's text, unverified)"),
                  E("[Stamina (30 minutes): 3 Bloody Coin", "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1,
                    quote="V1: the second option is \"Stamina (30 minutes): 3 Bloody Coins\" (`bc:28`, benilla's text, unverified)")]
        else:
            # V1 was judged in Broke: here the six options are the premise, so a rows world with no option leaves Short cannot-judge
            c.append(E("bc h%d options=6 " % n, "lua", after="g_h%d" % n, before="g_h%de" % n, mn=1, premise=True,
                       quote="the dialog shows the six options (V1, judged in Broke); otherwise there is no Stamina to pick and the step cannot be judged (the rows' default page shows none)"))
        c += [E("bc sel=open", "lua", after=t, before=t + "e", mn=1, premise=True, quote="the dialog is open for the pick of option 2; otherwise cannot judge"),
              E("bc fr%d frame=closed" % n, "lua", after="fr%d" % n, before="fr%de" % n, mn=1,
                quote="V10 / item 1 (the module fix is on the line): a failed buy closes the window. The module returned false and the window "
                      "stayed open with six options that no longer existed (`bc:51`, `SM:4825-4941`); the fix closes it as a buy does, and the rows close it too (the options close the window)"),
              E("bc bag bg%d 50015=%d end" % (n, coins), "lua", after="bg%d" % n, before="bg%de" % n, mn=1,
                quote="V9: no coin is taken: the bags still hold %d (`bc:48-51`; a failed buy returns before `DestroyItemCount`)" % coins),
              aura_premise("a%d" % n),
              F("id: 12178 ", "chat", after="a%d" % n, before="a%de" % n, quote="V9: no Stamina 12178 on One after the failed buy (`bc:48-51`)"),
              F("spell 14867 by 50015", "wire", after=t, before="fe%d" % n,
                quote="V9: Trixy's visual 14867 is not cast on a failed buy (`bc:43-46` is under the coin check); the window ends on a `.gps` read")]
        return Step(name, text, a, c, timeout=120)

    def notice_step(name, of, n, quote_cost):
        a = lread("nt%d" % n, "return trtntr('nt%d')" % n, "the notification of %s's failed buy as the client showed it (a UI error, a UI info or a system message), a record kept since f%d" % (of, n), wait=1.0)
        c = [E("got=yes", "lua", after="nt%d" % n, before="nt%de" % n, mn=1,
               quote="V9: with %s the failed buy of %s shows the notification \"Not enough Bloody Coins.\" (`bc:50`, `SendNotification`): the record kept since f%d holds a "
                     "\"Not enough\" line (a client text, benilla's, unverified). The rows send it as a TALK chat type 11 (a notification)" % (quote_cost, of, n))]
        return Step(name, "%s: the failed buy of %s showed the notification \"Not enough ...\" (V9)" % (name, of), a, c, timeout=60)

    broke = fail_step("Broke", "Broke: no coin: Trixy's dialog shows six options; the pick of Stamina takes nothing, casts nothing and closes the window (V1, V9, V10)", 0, 1, "0 coins")
    broke_nt = notice_step("Broke notice", "Broke", 1, "0 coins")
    short = fail_step("Short", "Short: two coins, the threshold of the price of 3: the same failure, nothing taken, the window closed (V9, V10)", 2, 2, "2 coins")
    short_nt = notice_step("Short notice", "Short", 2, "2 coins")

    # Buys: six rounds
    a = [SELF, w(0.5), say(".additem %d 14" % COIN, "FALLBACK, setup: 14 coins by `.additem` (the coin source is a PvP kill in the arena, the core's), 16 with the 2 left"), w(1)]
    a += bagread("bb0", "the coins in the bags before the buys: 16")
    c = [E("bc bag bb0 50015=16 end", "lua", after="bb0", before="bb0e", mn=1, premise=True,
           quote="One holds 16 coins (the 2 left by Short and 14 added); otherwise the buys' counts cannot be judged")]
    left = 16
    for k, (sp, label, cost) in enumerate(BUFFS, 1):
        left -= cost
        nm = BUFF_NAMES[k - 1]
        v = "V%d" % (k + 1)
        a += dialog("hb%d" % k, TRIXY, TRIXY_GUID, "her dialog")
        a += lread("b%d" % k, "return trtsel(%d)" % k, "One picks option %d, %s (a player's click on it): %d coin%s" % (k, nm, cost, "" if cost == 1 else "s"), wait=1.0)
        a += lread("fb%d" % k, "return trtfr('fb%d')" % k, "the dialog after the buy, at about b%d+1" % k, wait=1.0)
        a += bagread("bgb%d" % k, "the coins in the bags at about b%d+2" % k)
        a += auras("ab%d" % k, "One's own auras at about b%d+3: %s %d" % (k, nm, sp))
        c += [E("bc hb%d options=6 " % k, "lua", after="g_hb%d" % k, before="g_hb%de" % k, mn=1, premise=True,
                quote="the dialog opens within 3 s of the click with six options (V1); otherwise the buys cannot be judged (the rows' default page shows none)"),
              E("bc sel=open", "lua", after="b%d" % k, before="b%de" % k, mn=1, premise=True, quote="the dialog is open for the pick of option %d; otherwise cannot judge" % k),
              E("spell 14867 by 50015", "wire", after="b%d" % k, within=3, mn=1,
                quote="V14: Trixy casts the visual 14867 on herself at the buy (`bc:45`, `st:11429`): the wire line `spell 14867 by 50015` within b%d..b%d+3 (the wire form is recorded)" % (k, k)),
              E("bc fb%d frame=closed" % k, "lua", after="fb%d" % k, before="fb%de" % k, mn=1,
                quote="V8: a buy closes the window (`bc:135`): the dialog is closed at about b%d+1" % k),
              E("bc bag bgb%d 50015=%d end" % (k, left), "lua", after="bgb%d" % k, before="bgb%de" % k, mn=1,
                quote="%s: %s costs %d coin%s: the bags hold %d at about b%d+2 (`bc:%s`)" % (v, nm, cost, "" if cost == 1 else "s", left, k, ["39-53", "55-69", "71-85", "87-101", "103-117", "119-133"][k - 1])),
              aura_premise("ab%d" % k),
              E("id: %d " % sp, "chat", after="ab%d" % k, before="ab%de" % k, mn=1,
                quote="%s: One has %s %d after the buy (`.list auras`; `bc:46`; %s)" % (v, nm, sp, "Speed's 15 s aura is read in the first round, in time" if k == 1 else "the buffs last 30 minutes"))]
    buys = Step("Buys", "Buys: 16 coins spent on the six options in order, Speed first: the coins go, the buff arrives, Trixy casts her visual, the window closes (V2-V8, V14)", a, c, timeout=300)

    # Restore
    a = [lua("CloseGossip() return 'closed'", "the dialog is closed")] + unaura_all() + auras("ar", "One's own auras after the `.unaura`s")
    a += clean_coins("cr", "cleanup: no coin is left in the bags")
    c = [E("bc bag crb 50015=0 end", "lua", after="crb", before="crbe", mn=1, quote="Restore: One holds no Bloody Coin again (the clean-up's scan)"), aura_premise("ar")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in BANNED_AURAS]
    restore = Step("Restore", "Restore: the coins and the six buffs are taken off One again", a, c, timeout=90)

    steps = finish(setup, [broke, broke_nt, short, short_nt, buys, restore])
    add("bc-vendor", "Trixy-Gollavix",
        "Bloody Coins: the lead buys the six buffs from Trixy Gollavix with Bloody Coins, and two buys with too few coins fail (V1-V9, V14)",
        steps, 120, SETUP_WHY, TRASH["bc-vendor"], {}, [
            "Lead faction: One (Alliance): Trixy is neutral to both factions (faction 1690), so the lead is One by default. "
            "RUN ORDER ON ONE WORLD: bc-vendor first, then bc-ambassador. The two cards share the arena but no unit (bc-ambassador's landing point is 11.3 yd from Trixy and the card never talks to her). "
            "Measures V1-V9 and V14 (SHEET 5.1: Setup; Broke; Short; Buys; Restore); V10 is judged as FIXED (item 1 below). The notification of V9 is read in a step of its own after each failure "
            "(Broke notice, Short notice), so a red notice names that one clause and nothing else. "
            "WHAT THE RESTORE UNDOES: the coins (every `.additem 50015` of Short and Buys, a leftover of an aborted run, by a Lua-built `.additem 50015 -<n>` of the full count), the six auras (`.unaura` 2379, 12178, 12176, 12174, 12179, 12177) and the open dialog. "
            "Nothing else is changed: no summon, no event start, no item but the coins; One stays at Trixy's spot (the Setup's hop is the card's start, as in every card; god mode stays). "
            "FALLBACKs: the hop to Trixy, god mode, `.additem 50015 <n>` (the coin source is a PvP kill in the arena, the core's and not this module's: C1), `.unaura`, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). "
            "The dialogs and the picks are One's own, GM off. A coin is spent only by a buy. A pick is made only of an option the dialog shows, so a rows default page is never picked from and the run goes on. "
            "NO KNOWN FAILS: the rows (update 20261118720000) hold Trixy's page 90316 with the six buys and the coin check; a too-few-coins buy sends the notice as a TALK chat type 11 (a notification) and closes the window, as the module does. "
            "THE MODULE FIX is on the line (item 1: a failed buy closes the window after the notification, as a buy does; the notification reads \"Not enough Bloody Coins.\"): Broke and Short read the dialog closed at about f+1 on every world. "
            "NOT JUDGED: item 3 (the old notification said \"Blood Coins\", the item is \"Bloody Coin\"; fixed on the module) is trivial, a note: the record keeps the wording (`bloody=` / `old=`) and no clause reads it. "
            "Item 2 (the coins are destroyed before the self-buff cast, whose result is not checked): no player way meets it. The buffs are triggered self-casts of the top rank of their scroll and potion, "
            "so no stronger aura refuses one, and a triggered cast skips the caster's state checks (stun, silence; a stunned or dead player cannot open the dialog anyway); no step judges it. Items 6 and 7 (code shape, README) are notes. About 2 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- bc-ambassador
def card_ambassador():
    acts = start_acts() + gm_hop(SPECT_GUID, "FALLBACK, setup: the hop to the spawn of Arena Spectator 50017 in the stands, 50 yd from the landing point: open and hostile-free")
    acts += [lua("trtFc = 0 return 'bc sweep armed'"),
             until("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') ClearTarget() trtFc = 0 return false end "
                   "trtFc = trtFc + 1 if trtFc >= 3 then return true end TargetByName('%s', true) return false" % (FERGUS, FERGUS), every=1, mx=12,
                   c="FALLBACK, setup: a Fergus left by an aborted run is unsummoned first (the delete is sent only while the target is Fergus; three empty picks end the sweep)"),
             clear_target(), w(0.5)]
    acts += [say(".npc summon %d" % FERGUS_ENTRY, "FALLBACK, setup: no Fight Promoter is spawned in any world row, so a temporary Fergus is summoned at the lead's spot (no DB write)"), w(2)]
    acts += pick_unit(FERGUS) + lread("v0", "return trtunit('%s')" % FERGUS, "Fergus: alive, near")
    acts += unit_gps("fp0", FERGUS, "FALLBACK, a GM read: Fergus's place") + dist_read("fp0", SPECT_AT[0], SPECT_AT[1], 3)
    acts += pick_unit(FERGUS) + npcinfo("ni0", "FALLBACK, a GM read: Fergus's flags and faction before the dialog")
    acts += aiinfo_read("the selected Fergus")
    acts += self_gps("s0g", "FALLBACK, a GM read: One's place, the hop's landing") + dist_read("s0g", SPECT_AT[0], SPECT_AT[1], 3)
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("bc unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Fergus is alive and selected after the summon; otherwise cannot judge"),
           E("bc fp0 ok", "lua", after="fp0", before="fp0e", mn=1, premise=True,
             quote="Fergus stands within 3 yd of the spectator's spot (-13252.1, 265.141), where the summon was made; otherwise cannot judge"),
           E("Faction: 12.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="Fergus is faction 12 (Stormwind, the Alliance Fight Promoter) before the dialog"),
           E("npcFlags: 1.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="Fergus stands with the gossip flag (`npcFlags: 1.`) before the dialog"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came; neither script has a GetAI, so the class does not tell the worlds apart and no clause reads it: recorded in the chat log"),
           E("bc s0g ok", "lua", after="s0g", before="s0ge", mn=1, premise=True,
             quote="the start is One's place within 3 yd of (-13252.1, 265.141), so 50 yd from the landing point (-13233.06, 218.71): the arrival is unmistakable; otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the stands, a summoned Fergus, god mode, the premises", acts, chk, control=True)

    a = dialog("ha", FERGUS, FERGUS, "Fergus's dialog (the summon has no database guid: the click is by his name)")
    a += lread("t", "return trtsel(1)", "One picks the one option, \"Take me to the arena!\" (a player's click on it)", wait=1.5)
    a += lread("tf", "return trtfr('tf')", "the dialog after the pick, at about t+2", wait=0.5)
    a += self_gps("ta", "FALLBACK, a GM read: One's place at about t+3 (the arrival, judged by the server's own place and not by a client zone text)") + dist_read("ta", LAND[0], LAND[1], 3)
    c = [E("bc ha options=", "lua", after="g_ha", before="g_hae", mn=1, premise=True,
           quote="a gossip frame opens within 3 s of the click (the record carries the page line, not `closed`); otherwise the click missed and the step cannot be judged"),
         E("options=1 ", "lua", after="g_ha", before="g_hae", mn=1,
           quote="A1: Fergus's hello shows exactly one option (`bc:10-15`); the rows' default page shows none (D6)"),
         E("[Take me to the arena!]", "lua", after="g_ha", before="g_hae", mn=1,
           quote="A1: the option is \"Take me to the arena!\" (`bc:12`, benilla's text, unverified)"),
         E("Even the best blade will rust", "lua", after="g_ha", before="g_hae", mn=1,
           quote="A1: the page is 90004 \"Even the best blade will rust and grow dull ...\" (benilla's text, a tolerant substring, unverified)"),
         E("bc sel=open", "lua", after="t", before="te", mn=1, premise=True, quote="the dialog is open for the pick; otherwise cannot judge"),
         E("bc tf frame=closed", "lua", after="tf", before="tfe", mn=1, quote="A2: the pick closes the window (`bc:22`)"),
         E("Map: 0 (", "chat", after="ta", before="tae", mn=1,
           quote="A2: the `.gps` read after the pick says map 0 (`bc:19-21`: `TeleportTo(0, -13233.06, 218.71, 31.87)`)"),
         E("bc ta ok", "lua", after="ta", before="tae", mn=1,
           quote="A2: the lead stands within 3 yd of (-13233.06, 218.71) at about t+3, the arena's landing point (the server's own `.gps` place; the rows have no teleport: D6)")]
    ask = Step("Ask", "Ask: Fergus's dialog shows one option on page 90004; the pick teleports the lead to the arena (A1, A2)", a, c, timeout=120)

    a = [say(".gm on", "FALLBACK: the lead is a GM for the clean-up"), w(1)] + gm_hop(SPECT_GUID, "FALLBACK, cleanup: back to the stands, where Fergus was summoned")
    a += [clear_target(), w(0.5)] + pick_unit(FERGUS) + lread("rv", "return trtunit('%s')" % FERGUS, "Fergus is still at the stands, selected")
    a += [mark("rd"), lua("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') return 'bc delete sent' end return 'bc delete skipped'" % FERGUS,
                          "FALLBACK, cleanup: the summon is unsummoned (a temporary summon, no DB row); the delete is sent only while the target is Fergus"),
          w(2), clear_target(), w(0.5)] + list(GM_OFF) + [w(2)]
    a += [lua("TargetByName('%s', true) return 'bc pick tried'" % FERGUS, "a player's pick by name: nothing to pick once Fergus is gone"), w(1)]
    a += lread("rg", "return trtgone('%s')" % FERGUS, "Fergus is gone: the pick by name selected nothing (GM off, 2 s after, the visibility pass done)", wait=1.0)
    c = [E("bc unit=ok", "lua", after="rv", before="rve", mn=1, premise=True, quote="Fergus is still there before the delete (the Ask left him standing); otherwise cannot judge"),
         E("bc gone=yes", "lua", after="rg", before="rge", mn=1, quote="Restore: Fergus is gone after `.npc delete` (a pick by name selects nothing)"),
         E("bc delete sent", "lua", after="rd", before="rg", mn=1, premise=True, quote="the delete went to the selected Fergus and to no other unit; otherwise cannot judge"),
         E("gone 80927", "wire", after="rd", within=4, mn=1,
           quote="Restore: the client is told Fergus 80927 is destroyed within 4 s of the delete (the summon is unsummoned)")]
    restore = Step("Restore", "Restore: Fergus is unsummoned and gone", a, c, timeout=90)

    steps = finish(setup, [ask, restore])
    add("bc-ambassador", "Fight-Promoter",
        "Bloody Coins: the lead talks to a summoned Fergus, the Fight Promoter, and is taken to the arena (A1, A2)",
        steps, 60, SETUP_WHY + "; the summon of Fergus (no Promoter is spawned in any world row)", TRASH["bc-ambassador"], {}, [
            "Lead faction: One (Alliance): Fergus is the Alliance Fight Promoter (faction 12); Goroth, the Horde twin (faction 29), runs the same code and the same rows, so no Horde card is planned. "
            "RUN ORDER ON ONE WORLD: after bc-vendor (the cards share the arena but no unit; the landing point is 11.3 yd from Trixy and this card never talks to her). "
            "Measures A1 and A2 (SHEET 5.1: Setup; Ask; Restore). "
            "WHAT THE RESTORE UNDOES: the summoned Fergus (`.npc delete` at the stands, sent only while the target is Fergus: the summon is unsummoned and the wire says `gone 80927`; "
            "the Setup first unsummons a Fergus that an aborted run left) and the teleport's change of place (the Restore hops back to the stands where the summon was made). "
            "Nothing else is changed: no coin, no item, no aura, no event start; god mode stays. "
            "FALLBACKs: the hop to the stands, `.npc summon 80927` (neither Promoter is spawned in any world row: A5, so no player can reach the script in the world as shipped), god mode, the reads (`.npc info`, `.gps`), and the clean-up's `.npc delete`. "
            "A PARITY CARD, NOT A SHIPPED PLAYER PATH: the script is registered and the rows must copy it (R1), so the card proves the summoned Promoter's dialog and teleport on both modes. "
            "If the module spawns the Promoters (item 4), the summon becomes a `.go creature` to the spawn; if the module drops the script, the card retires. "
            "The dialog, the pick and the teleport are One's own, GM off. The arrival is judged by the server's own `.gps` place (map 0, within 3 yd of the landing point), never by a client zone text alone. "
            "NO KNOWN FAILS: the rows (update 20261118720000) hold the Promoters' page 90004 with the teleport option, so Ask is judged and green on both modes (A1 and A2 both judged). "
            "MODULE DEFECTS: item 4 (no Promoter is spawned) is a content question, a note: the card keeps the summon for parity. "
            "Item 5 (the teleport has no combat gate: a lead in combat is moved to the arena at once; the core lets a player in combat open a gossip, it checks only the creature's combat) "
            "is met by a player only where a Promoter stands, and none is spawned, so no player way meets it in the world as shipped and no step judges it; "
            "it becomes a judged step if the module spawns the Promoters. About 1 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- the cards' shared prose, render, main
SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH = {
    "bc-vendor": ("n/a", "no hostile spawn stands within 90 yd of the landing point or Trixy: every unit there is faction 1690 or 35 (SHEET 1.1); nothing is cleared"),
    "bc-ambassador": ("n/a", "no hostile spawn stands within 90 yd of the stands or the landing point: every unit there is faction 1690 or 35 (SHEET 1.1); nothing is cleared"),
}
FIX = "the module fix of SHEET 8.2 item 1 is on the line"
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-event-bloody-coins loaded: Trixy's and the Fight Promoters' gossip scripts) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the rows update 20261118720000 holds the gossip). The world picks the mode; the card neither cleans nor switches it. There is no in-card world proof (W2): neither script has a GetAI, so the AI class does not tell the worlds apart "
    "and every clause expects the C++ value; a red rows run is a rows defect. The module hooks no game event and event 33 never starts by itself, so no card starts or stops an event. "
    "`depends` holds the module and the harness crate. "
    "Quote keys: V / A / W / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. A module defect a player can see gets a module fix and the rows copy it; the cards judge the FIXED behaviour, "
    "so a step that meets such a defect is judged against the fixed behaviour (" + FIX + "), with no `expect_fail` on any world. "
    "Where no player way meets a defect the card says so. "
    "Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the dialogs, the picks and the teleport are a player's, GM off. "
    "The client's gossip pages, option texts and the notification are benilla's and unverified until a first run records them, so every text is a tolerant substring and every gossip page is recorded. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). Every window hangs on a mark or a clock set inside its own step; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Every Setup change (the coins, the summon, the buffs, the hop) is undone in the Restore, said in each card's header. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.trash, self.trash_why = trash_why
        self.party = "One"
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Bloody-Coins/bc_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Bloody-Coins/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-event-bloody-coins loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the dialog, the picks, the click on the option; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append('family = "bc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Bloody-Coins"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-event-bloody-coins/",')
    L.append("]")
    L.append('dungeon = "Bloody-Coins"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-bloody-coins/", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-event-bloody-coins"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.party)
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
    card_vendor()
    card_ambassador()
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
