import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Easter/eg_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []
# The core's read-only GM view of a character's loot ledger is not filed yet. Off: no card sends `.shop ledger`, the Ledger steps
# are not emitted (a premise that never lands would leave its step "cannot be judged" and the card never green), and eg-death
# predicts its total from the lab pre-step's known ledger. On: the Ledger steps come back and eg-death reads N and R itself.
C1 = False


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


CHECK_ORDER = ["expect", "forbid", "any", "without", "forbid_err", "log", "after", "within", "before", "min", "max", "premise", "quote"]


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


def until(code, every=1, mx=10, mk=None, c=None):
    d = {"until": code, "every": every, "max": mx}
    if mk:
        d["mark"] = mk
    return A(d, c)


def click(name, c=None):
    return A({"click": name}, c)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="chat", after=None, within=None, before=None, quote="", mn=None, mx=None, premise=False):
    d = {"expect": text, "log": log}
    if after:
        d["after"] = after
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
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="chat", after=None, within=None, before=None, quote=""):
    d = {"forbid": text, "log": log}
    if after:
        d["after"] = after
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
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


class Step:
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control, self.timeout, self.ferr = control, timeout, ferr


def finish(setup, steps):
    """Every step after the Setup opens with a mark sN and closes its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        if st.ferr:
            st.checks = list(st.checks) + [FERR(mk)]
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


# ==== the module's pool: the 56 items of `ees:104-112` (`git show fork/1181dev:modules/mod-event-easter/src/event_easter.cpp`);
# the SEA pool's two extra items (81239, 81240) are not on the lab (SHEET D1, open check 6.4)
POOL = [12303, 13582, 13584, 18768, 23193, 23705, 50003, 50004, 50005, 50007, 50009, 50011, 50081, 50399, 50400, 50407, 50602,
        51421, 51700, 51715, 51891, 60982, 69001, 69002, 69004, 69006, 80430, 80449, 81081, 81082, 81085, 81091, 81102, 81152,
        81153, 81155, 81158, 81207, 81231, 81232, 81234, 81235, 81236, 81258, 83150, 83300, 83301, 83302, 92011, 92012, 92013,
        92014, 92016, 92017, 92018, 92019]
assert len(POOL) == 56 and len(set(POOL)) == 56

SPOT = ".go xyz -4708 -3727 54.86 1"      # open Dustwallow ground, the old cards' spot (map last)
GIZBERT = "Gizbert Eggwell"

# ==== the client's Lua (1.12: Lua 5.0, no `#`, no `%` operator, no string.match). Three chunks, installed by every card's Setup.
LUA_BAGS = (
    "function egcount(e) local c = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. e .. ':', 1, true) then local _, n = GetContainerItemInfo(b, s) c = c + (n or 1) end end end return c end "
    "function egname(e) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. e .. ':', 1, true) then local _, _, nm = string.find(l, '%[(.-)%]') return nm end end end return nil end "
    "EGP = {" + ",".join(str(i) for i in POOL) + "} EGC = {} "
    "function egsnap() for i = 1, table.getn(EGP) do EGC[EGP[i]] = egcount(EGP[i]) end end "
    "function egdiff() local n, x = 0, 0 for i = 1, table.getn(EGP) do local e = EGP[i] if egcount(e) ~= EGC[e] then n = n + 1 x = e end end return n, x end "
    "function egfree() local f = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do if not GetContainerItemLink(b, s) then f = f + 1 end end end return f end "
    "function egpool() local p = 0 for i = 1, table.getn(EGP) do p = p + egcount(EGP[i]) end return p end "
    "function egegg() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:92010:', 1, true) then UseContainerItem(b, s) return 'egg=used' end end end return 'egg=none' end "
    "egsnap() return 'eg bags ready eggs=' .. egcount(92010)"
)
LUA_GOSSIP = (
    "function egn() local o = { GetGossipOptions() } return table.getn(o) / 2 end "
    "function eghas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then n = n + 1 end end return n end "
    "function egpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked' end end return 'none' end "
    "function egopts() local o = { GetGossipOptions() } local a = '' for i = 1, table.getn(o), 2 do a = a .. ';' .. o[i] end return a end "
    "return 'eg gossip ready'"
)
# The recorder: the replies of `.balance`, `.shop log`, `.shop ledger` (C1), the refund line, the TW_SHOP answers and GOSSIP_CLOSED.
# The `.shop log` row is "<date> | (ID n) | <name> (GUID:g) spent p tokens on item e ..." (Commands.cpp); the pattern takes one or more
# pipes, in case the chat doubles them.
# ASSUMPTION (C1 is not filed): C1's reply form is "Loot ledger of <name>: N records, R refunded" and one
# "Record <id> | item <entry> | guid <g> | refunded <0|1>" per record. If the filed request prints another form, change the two
# patterns below before C1 is set True; while C1 is False nothing sends `.shop ledger` and the patterns never match.
LUA_EVENTS = (
    "EGBN = 0 EGGC = 0 EGRN = 0 EGL = {} EGREC = {} "
    "function egev() "
    "if event == 'GOSSIP_CLOSED' then EGGC = EGGC + 1 return end "
    "if event == 'CHAT_MSG_ADDON' then if arg1 == 'TW_SHOP' and arg2 and string.find(arg2, 'BuyResult', 1, true) then "
    "EGBR = arg2 EGBN = EGBN + 1 end return end "
    "local t = arg1 if not t then return end "
    "local _, _, a, n = string.find(t, 'Current coins on account (%S+) is : (%-?%d+)') "
    "if a then EGA = a EGB = tonumber(n) EGBX = 1 return end "
    "_, _, a, n = string.find(t, 'Account (%S+) now has (%-?%d+) coins') "
    "if a then EGA = a EGB = tonumber(n) EGBX = 1 return end "
    "_, _, a = string.find(t, 'Current tokens on accouns (%S+) :') "
    "if a then EGA = a return end "
    "_, _, a = string.find(t, 'Inferno mode is now (%u+)') "
    "if a then EGINF = a return end "
    "local _, _, i, c, g, p, e = string.find(t, '%(ID (%d+)%) |+ (%S+) %(GUID:(%d+)%) spent (%d+) tokens on item (%d+)') "
    "if i then table.insert(EGL, { id = tonumber(i), who = c, guid = tonumber(g), price = tonumber(p), item = tonumber(e), "
    "done = (string.find(t, '[REFUNDED]', 1, true) ~= nil) }) return end "
    "_, _, n = string.find(t, '(%d+) tokens have been refunded to your account') "
    "if n then EGR = tonumber(n) EGRN = EGRN + 1 return end "
    "_, _, a, n = string.find(t, 'Loot ledger.-: (%d+) records, (%d+) refunded') "
    "if a then EGN = tonumber(a) EGRF = tonumber(n) return end "
    "_, _, i, e, g, n = string.find(t, 'Record (%d+) | item (%d+) | guid (%d+) | refunded (%d)') "
    "if i then table.insert(EGREC, { id = tonumber(i), item = tonumber(e), guid = tonumber(g), done = (n == '1') }) end "
    "end "
    "if not EGF then EGF = CreateFrame('Frame') EGF:RegisterEvent('CHAT_MSG_SYSTEM') EGF:RegisterEvent('CHAT_MSG_ADDON') "
    "EGF:RegisterEvent('GOSSIP_CLOSED') EGF:SetScript('OnEvent', egev) end "
    "function egnewest() local b = nil for i = 1, table.getn(EGREC) do if (not b) or EGREC[i].id > b.id then b = EGREC[i] end end return b end "
    "function egrows() local n = 0 for i = 1, table.getn(EGL) do local x = EGL[i] if x.who == UnitName('player') and not x.done then n = n + 1 end end return n end "
    "function egunref1() for i = 1, table.getn(EGL) do local x = EGL[i] if x.who == UnitName('player') and not x.done and not x.sent then "
    "x.sent = true SendChatMessage('.shop refund ' .. x.id, 'SAY') return false end end return true end "
    "function egpred(n, r) local t, rr, nn = 0, r, n for i = 1, table.getn(EGL) do local x = EGL[i] "
    "if x.who == UnitName('player') and not x.done then "
    "if x.item == 92010 then if rr > 0 and nn > 0 then rr = rr - 1 nn = nn - 1 elseif nn > 0 then t = t + 40 nn = nn - 1 else t = t + x.price end "
    "else t = t + x.price end end end return t end "
    "return 'eg recorder ready'"
)
SELF = lua("TargetUnit('player') return 'self'", "the GM commands name One: `.shop log`, `.toggleinferno` and `.modify hp` take the server's selection")


def setup_step(extra_actions, extra_checks, text, gizbert=False, secs=60):
    a = [mark("s0"), say(".gm on"), w(1), say(".god on", "setup: god mode on in every card but the one that judges One's death"), w(1),
         say(SPOT), w(6),
         mark("ai", "the lab proof is the mark alone: the card has no knob boss, so no `.npc aiinfo` (`lab = false`: the release build)"),
         lua(LUA_BAGS, "the bag helpers and the pool snapshot"), w(0.5),
         lua(LUA_GOSSIP, "the gossip helpers"), w(0.5),
         lua(LUA_EVENTS, "the recorder: the replies of `.balance`, `.shop log` and `.shop ledger`, the refund line, TW_SHOP, GOSSIP_CLOSED"), w(0.5),
         SELF, w(0.5),
         lua("EGL = {} return 'eg log armed'"), mark("sl0"), say(".shop log", "a GM read: the account's name (the first line) and One's shop rows"), w(3),
         lua("return 'eg ' .. 'account=' .. tostring(EGA) .. ' rows=' .. egrows()"), w(0.5),
         ]
    if C1:
        a += [lua("EGN = nil EGREC = {} return 'eg ledger armed'"), mark("l0"),
              say(".shop ledger", "a GM read (the core's C1): One's loot ledger before the card"), w(2),
              lua("EGN0 = EGN EGRF0 = EGRF return 'eg l0 n=' .. tostring(EGN0) .. ' r=' .. tostring(EGRF0)"), w(0.5)]
    if gizbert:
        a += [say(".npc summon 60150", "a GM act: Gizbert has no spawn on any world (SHEET G1); the only module prerequisite"), w(3)]
    a += list(extra_actions)
    chk = [E("eg bags ready eggs=", "lua", after="s0", within=20, mn=1, premise=True, quote="Setup: the bag helpers are installed (the Lua chunk compiled and ran)"),
           E("eg account=", "lua", after="sl0", within=8, mn=1, premise=True, quote="Setup: `.shop log` named the slot's account (its first line, the account's tokens)"),
           ] + list(extra_checks) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, a, chk, control=True, timeout=secs + 120)


def egg_use(tag, who, wait_s=3.5):
    """Uses the Holiday Cache from the bag and reads the bag diff after `wait_s` seconds."""
    return [lua("egsnap() return '%s snap'" % who), w(0.5),
            mark(tag), lua("return '%s use ' .. egegg()" % who), w(wait_s),
            lua("local n, x = egdiff() EGX = x return '%s changed=' .. n .. ' x=' .. x .. ' eggs=' .. egcount(92010)" % who), w(1)]


def ledger_read(tag):
    return [lua("EGN = nil EGRF = nil EGREC = {} return 'eg ledger armed'"), mark(tag),
            say(".shop ledger", "a GM read (the core's C1)"), until("return EGN ~= nil", every=1, mx=8, c="the ledger reply, up to 8 s"), w(0.5),
            mark(tag + "e")]


def open_checks(tag, who):
    return [E("%s use egg=used" % who, "lua", after=tag, within=3, mn=1, premise=True, quote="the egg was found in the bags and used; otherwise this step cannot be judged"),
            E("You receive item:", "chat", after=tag, within=3, mn=1, mx=1, quote="O2: exactly one loot line within 3 s of the use (C++ rolls in the use packet, rows one map pass later, D4)"),
            E("%s changed=1 " % who, "lua", after=tag, within=5, mn=1, quote="O2: exactly one of the 56 pool items changed by the use (the bag diff of the pool's ids)"),
            E("eggs=0", "lua", after=tag, within=5, mn=1, quote="O5: the used egg is consumed (one egg before, none after)"),
            F("Try again!", "chat", after=tag, within=5, quote="O2: the failure text when the bags have room")]


def ledger_premise(tag, what):
    return E("Loot ledger", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s: the GM ledger view answers (the core's C1); until it lands this step is not judged" % what)


# ================================================================== eg-open
def eg_open():
    setup = setup_step([say(".additem 92010 1", "a GM act: the egg (the shop way belongs to eg-death)"), w(1),
                        lua("egsnap() return 'eg-open setup eggs=' .. egcount(92010)")],
                       [E("eg-open setup eggs=1", "lua", after="sl0", within=40, mn=1, premise=True, quote="Setup: One holds one Holiday Cache")],
                       "Setup: god mode, the spot, the helpers, the account, " + ("One's ledger before, " if C1 else "") + "one Holiday Cache")
    steps = []
    a = [say(".gm off", "judged as a player"), w(2)] + egg_use("o", "eg-open")
    steps.append(Step("Open", "Open: One uses the Holiday Cache: one loot line, one pool item more, the egg consumed (O2, O5)", a, open_checks("o", "eg-open")))
    if not C1:
        return setup, steps
    a = [say(".gm on", "a GM again for the read"), w(1), SELF, w(0.5)] + ledger_read("l1") + [
        lua("local r = egnewest() local ok = (EGN0 ~= nil and EGN == EGN0 + 1 and r ~= nil and r.item == EGX and (not r.done)) "
            "return 'eg-open ledger ok=' .. tostring(ok) .. ' n=' .. tostring(EGN) .. ' x=' .. tostring(EGX)"), w(1)]
    steps.append(Step("Ledger (C1)", "Ledger: one new record, the new item's entry, unrefunded (O6, the core's C1 view)", a, [
        ledger_premise("l1", "O6"),
        E("eg-open ledger ok=true", "lua", after="l1", within=14, mn=1, quote="O6: one new record, the roll's entry, unrefunded (`ees:188-193`; rows: RecordLootLedger, the same fields)")]))
    return setup, steps


# ================================================================== eg-refund
def eg_refund():
    setup = setup_step([
        lua("EGBX = nil SendChatMessage('.balance ' .. tostring(EGA), 'SAY') return 'eg-refund balance asked'"), mark("b0"), w(3),
        lua("EGB0 = EGB return 'eg-refund b0=' .. tostring(EGB0)"),
        say(".additem 92010 1", "a GM act: the egg"), w(1),
        lua("egsnap() return 'eg-refund setup eggs=' .. egcount(92010)")],
        [E("Current coins on account ", "chat", after="b0", within=5, mn=1, premise=True, quote="Setup: the balance before is printed"),
         E("eg-refund setup eggs=1", "lua", after="sl0", within=40, mn=1, premise=True, quote="Setup: One holds one Holiday Cache")],
        "Setup: god mode, the spot, the helpers, the account and its balance, Gizbert, one Holiday Cache", gizbert=True, secs=90)
    steps = []
    a = [say(".gm off", "judged as a player"), w(2), lua("CloseGossip() return 'eg-refund closed'"), w(0.5),
         click(GIZBERT), until("return GossipFrame:IsVisible()", every=1, mx=8, c="the gossip frame opens"),
         lua("EGL0 = egn() return 'eg-refund h0 n=' .. EGL0 .. ' text=' .. string.sub(tostring(GetGossipText()), 1, 30) .. ' opts=' .. egopts()"), w(1),
         lua("CloseGossip() return 'eg-refund h0 closed'"), w(1)]
    steps.append(Step("Before", "Before: Gizbert greets One with his own text and lists the options he has now (G2)", a, [
        E("eg-refund h0 n=", "lua", after="s1", within=14, mn=1, premise=True, quote="G2: the gossip frame opened on a click on Gizbert Eggwell; otherwise this step cannot be judged"),
        E("text=Finding eggs", "lua", after="s1", within=14, mn=1, quote="G2: the menu text is npc_text 64000 (`ees:56`, rows `asr:26-30`): it starts \"Finding eggs\"")]))
    steps.append(Step("Open", "Open: One uses the Holiday Cache: one loot line, one pool item (O2)", egg_use("o", "eg-refund"), open_checks("o", "eg-refund")))
    a = [click(GIZBERT), until("return GossipFrame:IsVisible()", every=1, mx=8, c="the gossip frame opens"),
         lua("EGLB = tostring(egname(EGX)) .. ' -> 40 tokens' return 'eg-refund h1 ok=' .. tostring(eghas(EGLB) == 1 and egn() >= EGL0 + 1) .. ' n=' .. egn() .. ' n0=' .. EGL0 .. ' label=' .. EGLB .. ' opts=' .. egopts()"), w(1)]
    steps.append(Step("Offer", "Offer: Gizbert's list is the old list plus \"<the new item> -> 40 tokens\" (G3, O6)", a, [
        E("eg-refund h1 ok=true", "lua", after="s3", within=14, mn=1, quote="G3: one more option than before and it reads \"<X> -> 40 tokens\" (`ees:34-49`; rows `P:24229-24266`); an extra option beyond it is a stale record, read in `opts=`, never judged")]))
    a = [lua("EGGC = 0 return 'eg-refund pick ' .. egpick(EGLB)"), w(3),
         lua("return 'eg-refund closed=' .. tostring(not GossipFrame:IsVisible()) .. ' ev=' .. tostring(EGGC >= 1) .. ' gone=' .. tostring(egcount(EGX) == EGC[EGX]) .. ' events=' .. EGGC"), w(0.5),
         lua("EGBX = nil SendChatMessage('.balance ' .. tostring(EGA), 'SAY') return 'eg-refund balance asked'"), until("return EGBX ~= nil", every=1, mx=8, c="the balance reply"), w(0.5),
         lua("return 'eg-refund bal ok=' .. tostring(EGB0 ~= nil and EGB == EGB0 + 40) .. ' b0=' .. tostring(EGB0) .. ' b1=' .. tostring(EGB)"), w(1)]
    steps.append(Step("Refund", "Refund: One picks the option: the frame closes, the item is gone, the account holds 40 tokens more (G7)", a, [
        E("eg-refund pick picked", "lua", after="s4", within=2, mn=1, premise=True, quote="G7: the option was in the frame; otherwise this step cannot be judged"),
        E("eg-refund closed=true ev=true gone=true", "lua", after="s4", within=6, mn=1, quote="G7: GOSSIP_CLOSED (once or more: the client may fire it twice) within 3 s of the pick, the frame closed, the item gone from the bags (`ees:80-90`; rows `P:14416-14420`)"),
        E("eg-refund bal ok=true", "lua", after="s4", within=20, mn=1, quote="G7: `.balance` after = before + 40 (`ees:84`, `P:24207-24227`)")]))
    a = [click(GIZBERT), until("return GossipFrame:IsVisible()", every=1, mx=8, c="the gossip frame opens"),
         lua("return 'eg-refund h2 ok=' .. tostring(egn() == EGL0 and eghas(EGLB) == 0) .. ' n=' .. egn() .. ' n0=' .. EGL0"), w(1),
         lua("CloseGossip() return 'eg-refund h2 closed'"), w(1)]
    steps.append(Step("Gone", "Gone: the refunded item's option is gone: the list is the old list (G8)", a, [
        E("eg-refund h2 ok=true", "lua", after="s5", within=14, mn=1, quote="G8: a refunded record's option is gone (`ees:32`, `P:24241`): the list equals the list before the open")]))
    if C1:
        a = [say(".gm on", "a GM again for the read"), w(1), SELF, w(0.5)] + ledger_read("l1") + [
            lua("local r = egnewest() local ok = (EGN0 ~= nil and EGN == EGN0 + 1 and EGRF == EGRF0 + 1 and r ~= nil and r.item == EGX and r.done) "
                "return 'eg-refund ledger ok=' .. tostring(ok) .. ' n=' .. tostring(EGN) .. ' r=' .. tostring(EGRF)"), w(1)]
        steps.append(Step("Ledger (C1)", "Ledger: the new record is there and refunded (O6, the core's C1 view)", a, [
            ledger_premise("l1", "O6"),
            E("eg-refund ledger ok=true", "lua", after="l1", within=14, mn=1, quote="O6: one new record of X's entry, refunded (`P:24207-24227`)")]))
    steps.append(Step("Restore", "Restore: Gizbert's temporary summon removed", [
        lua("TargetByName('%s', true) return 'eg-refund target gizbert'" % GIZBERT), w(1), say(".npc delete", "a GM act: the temporary Gizbert goes (the tokens stay: the account's, harmless)"), w(2),
        lua("ClearTarget() return 'eg-refund cleared'", "the GM pick goes"), w(0.5)], []))
    return setup, steps


# ================================================================== eg-bags
def eg_bags():
    setup = setup_step([say(".additem 92010 1", "a GM act: the egg"), w(1),
                        lua("EGF0 = egcount(6256) return 'eg-bags poles before=' .. EGF0"), w(0.5),
                        mark("fill"), say(".additem 6256 120", "a GM act: Fishing Pole, not stackable, fills every free slot (the old card's filler)"), w(3),
                        lua("return 'eg-bags free=' .. egfree() .. ' eggs=' .. egcount(92010) .. ' pool=' .. egpool()")],
                       [E("eg-bags free=0 eggs=1 pool=0", "lua", after="fill", within=10, mn=1, premise=True, quote="Setup: no free slot, one egg and no pool item before the use (a pool item already held could take the roll on its stack with no free slot); otherwise the full-bags path is not reached")],
                       "Setup: god mode, the spot, the helpers, the account, one Holiday Cache, every free slot filled", secs=70)
    steps = []
    a = [say(".gm off", "judged as a player"), w(2), mark("f"), lua("return 'eg-bags use ' .. egegg()"), w(4),
         lua("return 'eg-bags after eggs=' .. egcount(92010)"), w(1)]
    steps.append(Step("Full", "Full: One uses the egg with full bags: the no-space line, \"Try again!\", the egg kept (O7)", a, [
        E("eg-bags use egg=used", "lua", after="f", within=3, mn=1, premise=True, quote="the egg was found in the full bags and used; otherwise this step cannot be judged"),
        E("You don't have any space in your bags.", "chat", after="f", within=5, mn=1, mx=1, quote="O7: the no-space line once (`P:24158-24180`, `ees:184`; rows: ADD_ITEM, the same AddItem, D8)"),
        E("Try again!", "chat", after="f", within=5, mn=1, mx=1, quote="O7: the fail text once (`ees:195-196`; rows: broadcast text 6471, D5)"),
        E("eg-bags after eggs=1", "lua", after="f", within=6, mn=1, quote="O7: the egg is kept (`SC:1406-1418`: the consume comes after the add)"),
        F("You receive item:", "chat", after="f", within=6, quote="O7: no loot line with no room")]))
    if C1:
        a = [say(".gm on", "a GM again for the read"), w(1), SELF, w(0.5)] + ledger_read("l1") + [
            lua("return 'eg-bags ledger ok=' .. tostring(EGN0 ~= nil and EGN == EGN0) .. ' n=' .. tostring(EGN) .. ' n0=' .. tostring(EGN0)"), w(1)]
        steps.append(Step("Ledger (C1)", "Ledger: no new record (O7, the core's C1 view)", a, [
            ledger_premise("l1", "O7"),
            E("eg-bags ledger ok=true", "lua", after="l1", within=14, mn=1, quote="O7: no new ledger record after a failed open (`ees:188`: the push follows the add)")]))
    steps.append(Step("Restore", "Restore: the filler poles taken away", [
        lua("local n = egcount(6256) - EGF0 if n > 0 then SendChatMessage('.additem 6256 -' .. n, 'SAY') end return 'eg-bags freed ' .. n", "exactly the poles added (a bigger negative count removes nothing)"), w(2)], []))
    return setup, steps


# ================================================================== eg-death
def eg_death():
    clean = [lua("EGBX = nil return 'eg-death neutralise armed'"),
             until("return egunref1()", every=1.5, mx=14, c="`.shop refund <id>` for every unrefunded row of One's, one per tick"), w(2),
             lua("EGL = {} return 'eg-death log armed'"), mark("sl1"), say(".shop log", "a GM read: no unrefunded row of One's is left"), w(3),
             lua("return 'eg-death clean=' .. tostring(egrows() == 0)"), w(0.5),
             lua("EGBX = nil SendChatMessage('.balance ' .. tostring(EGA) .. ' 600', 'SAY') return 'eg-death balance asked'", "a GM act: 600 tokens for the two purchases"),
             mark("b"), until("return EGBX ~= nil", every=1, mx=8, c="the balance reply"), w(0.5),
             lua("EGBASE = EGB return 'eg-death base=' .. tostring(EGBASE)")]
    setup = setup_step(clean, [
        E("eg-death clean=true", "lua", after="sl1", within=12, mn=1, premise=True, quote="Setup: no unrefunded shop row of One's is left (the earlier runs' rows were marked by `.shop refund`); otherwise the total cannot be predicted"),
        E("now has ", "chat", after="b", within=12, mn=1, premise=True, quote="Setup: 600 tokens added to the account (`.balance <acct> 600`, \"Account ... now has\")")],
        "Setup: god mode, the spot, the helpers, the account, One's old shop rows refunded, 600 tokens", secs=110)
    steps = []
    a = [say(".gm off", "judged as a player"), w(2),
         lua("EGBN = 0 SendAddonMessage('TW_SHOP', 'Buy:92010', 'GUILD') return 'eg-death buy 1 sent'", "the shop addon's own request: the player buys 92010 (the lab shop row, price 300)"),
         until("return EGBN >= 1", every=1, mx=10, c="BuyResult from the first purchase"),
         lua("SendAddonMessage('TW_SHOP', 'Buy:92010', 'GUILD') return 'eg-death buy 2 sent'"),
         until("return EGBN >= 2", every=1, mx=10, c="BuyResult from the second purchase"), w(1),
         lua("return 'eg-death buy n=' .. EGBN .. ' last=' .. tostring(EGBR) .. ' eggs=' .. egcount(92010)"), w(0.5),
         SELF, w(0.5), lua("EGL = {} return 'eg-death log armed'"), mark("sl2"), say(".shop log", "a GM read: the two new rows"), w(3),
         lua("local n, p, q = 0, 0, 0 for i = 1, table.getn(EGL) do local x = EGL[i] if x.who == UnitName('player') and not x.done and x.item == 92010 then n = n + 1 if p == 0 then p = x.price end if x.price ~= p then q = 1 end end end "
             "EGP1 = p return 'eg-death rows unrefunded=' .. n .. ' price=' .. p .. ' same=' .. tostring(q == 0)"), w(1)]
    steps.append(Step("Buy", "Buy: One buys two Holiday Caches as a player: two eggs, two new unrefunded shop rows (H1 setup)", a, [
        E("eg-death buy n=2 ", "lua", after="s1", within=40, mn=1, premise=True, quote="the shop sold both eggs (the lab `shop_items` row for 92010, SHEET DECISIONS 2, and \"BuyResult:ok\" twice); otherwise the refund cannot be judged"),
        E("eggs=2", "lua", after="s1", within=40, mn=1, premise=True, quote="One holds both purchased eggs"),
        E("eg-death rows unrefunded=2 ", "lua", after="sl2", within=8, mn=1, quote="H1: `.shop log` holds exactly two unrefunded rows of One's for 92010 after the buys"),
        E("same=true", "lua", after="sl2", within=8, mn=1, quote="H1: both rows carry the same price (the lab row's)")]))
    a = egg_use("o", "eg-death")
    if not C1:
        a += [lua("EGT = nil if EGP1 ~= nil and EGP1 > 0 then EGT = egpred(1, 0) end return 'eg-death want=' .. tostring(EGT) .. ' (n=1 r=0: the pre-step emptied the ledger, this open wrote its one record)'",
                  "the total the death must refund (`P:5984-6022`): the `.shop log` rows in order against the known ledger, N = 1, R = 0"), w(0.5)]
    steps.append(Step("Open", "Open: One opens one egg: one loot line, one ledger record (O2)", a, [
        E("eg-death use egg=used", "lua", after="o", within=3, mn=1, premise=True, quote="the egg was found in the bags and used; otherwise the ledger holds no record"),
        E("You receive item:", "chat", after="o", within=3, mn=1, mx=1, quote="O2: exactly one loot line within 3 s of the use"),
        E("eg-death changed=1 ", "lua", after="o", within=5, mn=1, quote="O2: exactly one pool item changed"),
        E("eggs=1", "lua", after="o", within=5, mn=1, quote="O5: one egg left of the two")]))
    if C1:
        a = [SELF, w(0.5)] + ledger_read("l1") + [
            lua("EGT = nil if EGN ~= nil then EGT = egpred(EGN, EGRF) end return 'eg-death ledger n=' .. tostring(EGN) .. ' r=' .. tostring(EGRF) .. ' want=' .. tostring(EGT)", "the total the death must refund, from the log rows in order and the ledger's N and R (`P:5984-6022`)"), w(1)]
        steps.append(Step("Ledger (C1)", "Ledger: One's N and R, and the total the death must refund (H1, the core's C1 view)", a, [
            ledger_premise("l1", "H1"),
            E("eg-death ledger n=", "lua", after="l1", within=14, mn=1, quote="H1: the ledger counts N and R and the predicted total are read")]))
    a = [SELF, w(0.5), lua("EGR = nil EGRN = 0 return 'eg-death refund armed'"), mark("hc"),
         say(".toggleinferno", "a GM act: One is hardcore (HC60); only a hardcore death refunds"), w(2),
         say(".modify hp 50", "a GM act: one hit kills (the command sets the maximum too)"), w(1),
         say(".npc summon 16125", "a GM act: an Unrelenting Deathknight (hostile, level 61) beside One; no GM kill command may touch a hardcore character"), w(1),
         say(".gm off", "judged as a player"), w(1),
         say(".gm visible on", "an invisible GM draws no aggro (the old card's order: off, visible, then mortal)"), w(1),
         mark("dg"), say(".god off", "the death card: One must be mortal"), wait_for("chat", "Mode GOD : ", 20, after="dg"), w(0.5),
         until("return UnitIsDeadOrGhost('player')", every=2, mx=30, mk="dead", c="the mob kills One, at most 60 s"),
         w(6),
         lua("return 'eg-death dead=' .. tostring(UnitIsDeadOrGhost('player') and true or false)"), w(0.5),
         lua("return 'eg-death refund got=' .. tostring(EGR) .. ' lines=' .. EGRN .. ' want=' .. tostring(EGT) .. ' ok=' .. tostring(EGR ~= nil and EGT ~= nil and EGR == EGT)",
             "H1: the line's N against the prediction"), w(1),
         lua("local d = '' if EGR ~= nil and EGP1 ~= nil then for f = 0, 2 do for p = 0, 2 - f do if 40 * f + EGP1 * p == EGR then "
             "d = d .. ' forties=' .. f .. ' fulls=' .. p .. ' zeros=' .. (2 - f - p) end end end end return 'eg-death refund read' .. d",
             "not judged: the line's N split into the two rows' parts (0 = paired with a refunded record, 40 = with an unrefunded one, the price = no record); "
             "one forty and one full is the expected split, two forties or a zero mean the ledger was not empty at the start"), w(0.5),
         mark("dz"), w(0.5)]
    steps.append(Step("Death", "Death: One, hardcore, dies to a mob: the refund line carries the predicted total (H1, H2)", a, [
        E("Inferno mode is now ON", "chat", after="hc", within=5, mn=1, premise=True, quote="One is hardcore; otherwise the death refunds nothing"),
        E("Mode GOD : [OFF]", "chat", after="dg", within=22, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise his death cannot be judged"),
        E("YOU HAVE DIED.", "chat", after="hc", before="dz", mn=1, premise=True, quote="H2: the mob killed One (`P:5937-5938`); otherwise this step cannot be judged"),
        E("eg-death dead=true", "lua", after="hc", before="dz", mn=1, premise=True, quote="One is dead or a ghost"),
        E("tokens have been refunded to your account.", "chat", after="hc", before="dz", mn=1, mx=1, quote="H1: exactly one refund line within the death (`P:6039`)"),
        E("eg-death refund got=", "lua", after="hc", before="dz", mn=1, premise=True, quote="H1: the refund line's number was read"),
        E(" ok=true", "lua", after="hc", before="dz", mn=1, quote="H1: the line's N = the prediction from the rows and the ledger (an unopened egg refunds its price, an opened one 40, a refunded one 0)" + ("" if C1 else "; the ledger is the 230 pre-step's: empty at the start, so N = 1, R = 0 and the total is 40 + the price"))]))
    a = [SELF, w(1),
         lua("EGINF = nil SendChatMessage('.toggleinferno', 'WHISPER', nil, UnitName('player')) return 'eg-death unhc 1 sent'",
             "a GM act, whispered to himself: the hardcore death left One HARDCORE DEAD, which `.revive` refuses (ResurrectPlayer skips a hardcore player) and which logs him out after 120 s; "
             "the first toggle sets HC60 again"), w(2),
         lua("SendChatMessage('.toggleinferno', 'WHISPER', nil, UnitName('player')) return 'eg-death unhc 2 sent'",
             "a GM act, whispered: the second toggle leaves HC60; at level 60 One is IMMORTAL, not hardcore, so the revive works and the logout timer stops"), w(2),
         lua("return 'eg-death unhc inferno=' .. tostring(EGINF) .. ' end'"), mark("un"), w(0.5),
         lua("SendChatMessage('.gm on', 'WHISPER', nil, UnitName('player')) return 'eg-death gm sent'",
             "a GM act, whispered to himself: the dead client sends no SAY; a GM first, so the killer beside the body cannot take him up again"), w(1),
         lua("SendChatMessage('.revive', 'WHISPER', nil, UnitName('player')) return 'eg-death revive sent'",
             "a GM act, whispered to himself: One lives again for the reads (a dead client sends no SAY, so no `.shop log` or `.balance` would reach the server)"),
         until("return not UnitIsDeadOrGhost('player')", every=0.5, mx=20, c="One lives again, at most 10 s"), w(1.5),
         lua("return 'eg-death rv alive=' .. tostring(not UnitIsDeadOrGhost('player')) .. ' end'"), mark("rv"), w(0.5),
         say(".god on", "a GM act: god mode on again"), w(0.5),
         SELF, w(0.5), lua("EGL = {} return 'eg-death log armed'"), mark("sl3"), say(".shop log", "a GM read after the death: the rows are refunded"), w(3),
         lua("return 'eg-death after unrefunded=' .. egrows()"), w(0.5),
         lua("EGBX = nil SendChatMessage('.balance ' .. tostring(EGA), 'SAY') return 'eg-death balance asked'"), mark("b2"), until("return EGBX ~= nil", every=1, mx=8, c="the balance reply"), w(0.5),
         lua("local want = nil if EGT ~= nil and EGP1 ~= nil then want = EGBASE - 2 * EGP1 + EGT end return 'eg-death bal ok=' .. tostring(want ~= nil and EGB == want) .. ' b=' .. tostring(EGB) .. ' want=' .. tostring(want)"), w(1)]
    steps.append(Step("After", "After: the rows are marked refunded and the balance is (600 - 2 prices) + the total (H1)", a, [
        E("eg-death unhc inferno=OFF end", "lua", after="un", within=2, mn=1, premise=True, quote="The two whispered toggles took One out of hardcore (the last reply \"Inferno mode is now OFF\"); otherwise the revive is refused"),
        E("eg-death rv alive=true end", "lua", after="rv", within=2, mn=1, premise=True, quote="One lives again after the whispered `.revive`; otherwise no read reaches the server"),
        E("Current tokens on accouns ", "chat", after="sl3", within=5, mn=1, premise=True, quote="The `.shop log` reply came; otherwise its rows cannot be counted"),
        E("eg-death after unrefunded=0", "lua", after="sl3", within=8, mn=1, quote="H1: no row of One's is left unrefunded (the death marked both, `P:5984-6022`)"),
        E("Current coins on account ", "chat", after="b2", within=10, mn=1, premise=True, quote="The `.balance` reply came; otherwise the balance cannot be judged"),
        E("eg-death bal ok=true", "lua", after="b2", within=14, mn=1, quote="H1: `.balance` = (600 - 2P) + T")]))
    steps.append(Step("Restore", "Restore: the summoned killer removed", [
        lua("TargetByName('Unrelenting Deathknight', true) return 'eg-death target killer ' .. tostring(UnitName('target'))"), w(1),
        say(".npc delete", "a GM act: the killer is a temporary summon that despawns only on its own death, so it would stay at the shared spot"), w(2),
        lua("ClearTarget() return 'eg-death cleared'", "the GM pick goes"), w(0.5),
        SELF, w(0.5), lua("EGINF = nil return 'eg-death inferno armed'"), say(".toggleinferno", "a GM act: One leaves hardcore again"), w(2),
        lua("if EGINF == 'ON' then SendChatMessage('.toggleinferno', 'SAY') return 'eg-death inferno toggled twice' end return 'eg-death inferno ' .. tostring(EGINF)",
            "the command toggles: if the death had already cleared the mode, the first toggle set it, so it goes once more"), w(2),
        lua("return 'eg-death inferno now ' .. tostring(EGINF)"), w(0.5)], []))
    return setup, steps


# ================================================================== render
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on the C++ world (C++ run: i1, mod-event-easter loaded: `item_easter_egg` and `npc_egg_hunter`) and on the rows world "
    "(rows run: i3, the module off, `mod-event-easter.Enable = 0`, the rows of `sql/easter_as_rows.sql` applied: gossip menu 6015000, item script 92010, "
    "reference loot 9201000; not i2 or w1, SHEET open check 6.2). The world picks the mode; the card neither cleans nor switches it. "
    "THE WORLD PROOF is the loader's line in the world log (W1, read by the lab, SHEET open check 6.2: \"[mod-event-easter] the easter eggs' scripts registered from the module\" "
    "or \"... disabled by mod-event-easter.Enable -- no script registered\"); there is no Mode step, because no trace a card can judge tells the modes apart: the loader line is printed at boot, "
    "before the run's console file starts; `.trace state` lists a built-in module as loaded whatever its Enable says, so `[preconditions] modules` cannot tell either; "
    "Gizbert answers `.npc aiinfo` with EventAI on both modes (the script has no `GetAI`, G1); and \"Try again!\" is a system line on both. Nothing is `expect_fail`: "
    "every clause expects the C++ value (D1-D14 are not visible to a card). The run's world names the mode (i1 C++, i3 rows) and the lab’s W1 read proves it. "
    "Plays like a player: the egg is used from the bag, Gizbert is clicked and picked from, the shop is bought from through its addon message. GM only for the setup "
    "(`.go`, `.additem`, a temporary Gizbert: he has no spawn, `.balance`, `.shop refund`, `.toggleinferno`, `.modify hp`, `.npc summon`, `.npc delete`) and the reads (`.shop log`, `.balance`"
    + (", `.shop ledger`" if C1 else "") + "). "
    "Every judged step runs with `.gm off`. No eyes clause: every clause is a chat line, a Lua read or a count. ")
LEAD = "Lead faction: One (Gizbert is faction 35, the egg a shop item: no faction). "
SPOT_NOTE = "The spot is open Dustwallow ground (`.go xyz -4708 -3727 54.86 1`: the old cards' spot with its z on the floor). "
C1_NOTE = ("C1 is the core's read-only GM view of a character's loot ledger, not filed yet. ASSUMPTION, not a core fact: it is a `.shop ledger` on the selected player that prints "
           "\"Loot ledger of <name>: N records, R refunded\" and one \"Record <id> | item <entry> | guid <g> | refunded <0|1>\" per record; if the filed form differs, the recorder's two patterns "
           "change with it. " + ("C1 is ON in the generator: the Ledger steps read it. " if C1 else
           "C1 is OFF in the generator: no step sends `.shop ledger` and no Ledger step is emitted, so nothing in the card waits on it (a premise that never lands would leave "
           "its step \"cannot be judged\" and the card never green). "))

KILLER_NOTE = ("eg-death on the same world: its summoned killer, a hostile elite, stands at this same spot from its Death step to its Restore, and every judged step here runs with `.gm off`. ")
LEDGER_SPOIL = ("eg-death on the same slot after the lab’s ledger reset and before eg-death runs: this card's open writes a ledger record that eg-death's prediction does not count. ")


def ledger_line(what):
    return ("The Ledger step (%s) is emitted only with C1 on. " % what) if C1 else ("WHAT WAITS FOR C1: the Ledger step (%s), not emitted until C1 is filed and the generator's C1 is set. " % what)


CARDS = []


class Card:
    def __init__(self, cid, title, steps, est, header):
        self.cid, self.title, self.steps, self.est, self.header = cid, title, steps, est, header
        self.timeout = timeout_of(est)
        self.god_off = None


def render(c):
    L = ["# GENERATED by test-cases/Easter/eg_cards.py -- edit the script and run it again (python -I), never this file.",
         "# Spec: test-cases/Easter/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan; DECISIONS 1 and 2)."]
    for h in [HEADER_WORLD] + c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = "open Dustwallow ground; nothing is fought except the death card\'s own summoned killer"')
    L.append('setup_reason = "the Setup installs the Lua recorder and helpers (three chunks), reads the account%s, and prepares the subject: the preamble is the measure itself"' % (" and the ledger" if C1 else ""))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L.append("[needs]")
    if c.cid != "eg-death":
        L.append("map = 1")
        L.append("instanced = false")
    L.append('module = "mod-event-easter"')
    L.append("exclusive_world = %s" % ("true" if c.cid == "eg-death" else "false"))
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "eg"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Easter"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for x in ["modules/mod-event-easter/", "sql:world.item_scripts:92010", "sql:world.gossip_menu:6015000", "sql:world.reference_loot_template:9201000"]:
        L.append("  %s," % jstr(x))
    L.append("]")
    L.append('dungeon = "Easter"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-easter/", "core:src/game/Objects/Player.cpp", "core:src/game/Maps/ScriptCommands.cpp", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    for st in c.steps:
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


def build_cards():
    s, st = eg_open()
    CARDS.append(Card("eg-open", "Easter: open the Holiday Cache", finish(s, st), 120,
                      [LEAD + "Measures O2, O5 and O6 (SHEET 5.1: Setup; Open; Restore = the slot reset). " + SPOT_NOTE + C1_NOTE + ledger_line("O6: one new record, unrefunded"),
                       "NOT WITH: a second run of this card on the same slot (One, its bags and its ledger are the slot's); " + KILLER_NOTE + "NOT WITH " + LEDGER_SPOIL + "It is not alone on its world: no global state. "
                       "WHAT THE RESTORE UNDOES: nothing by hand; the slot reset restores the bags; the ledger record stays, as on live. "]))
    s, st = eg_refund()
    CARDS.append(Card("eg-refund", "Easter: the refund at Gizbert Eggwell", finish(s, st), 180,
                      [LEAD + "Measures O2, O6, G2, G3, G7 and G8 (SHEET 5.1). The card opens its own egg (the slot reset restores the bags, so it cannot rely on eg-open's item). " + SPOT_NOTE + C1_NOTE + ledger_line("the record refunded") + "O6 is also read through Gizbert's new option (Offer). ",
                       "NOT WITH: eg-death or itself on the same slot account on another world while the worlds share a logon DB (`shop_coins` and `shop_logs` are the account's, SHEET open check 6.5); eg-open is apart (no tokens); "
                       + KILLER_NOTE + "NOT WITH " + LEDGER_SPOIL + "No global state. "
                       "WHAT THE RESTORE UNDOES: Gizbert's temporary summon removed (`.npc delete`); the tokens stay (the account's, harmless). An extra option beyond the new one is a stale record (SHEET module defect 1, a reused item guid): read, never judged. "]))
    s, st = eg_bags()
    CARDS.append(Card("eg-bags", "Easter: full bags keep the egg", finish(s, st), 120,
                      [LEAD + "Measures O7 (SHEET 5.1; O6 with C1). The filler is the old card's Fishing Pole 6256 (not stackable, fills every free slot). " + SPOT_NOTE + C1_NOTE + ledger_line("no new record"),
                       "NOT WITH: a second run of this card on the same slot; " + KILLER_NOTE + "No global state. WHAT THE RESTORE UNDOES: exactly the poles added are taken away (`.additem 6256 -n`); the slot reset restores the rest. "]))
    s, st = eg_death()
    c = Card("eg-death", "Easter: the hardcore death refund", finish(s, st), 330,
             [LEAD + "Measures H1 (the core's hardcore death refund, SHEET 1.5; H2 is the state). The two eggs are bought as a player through the shop addon's own request (\"TW_SHOP\" \"Buy:92010\" on the GUILD channel, SHEET 7 note 1), "
              "which needs the LAB `shop_items` ROW for 92010 (SHEET DECISIONS 2, default: price 300, region 0): `test-cases/Easter/lab-overlay/shop_items_92010.sql`, applied once per lab world, with `shop_items_92010_undo.sql` to take it away; "
              "it is not a card step, and `.reload shop` or a restart reads it in (world-wide, so not while other cards play). " + SPOT_NOTE,
              C1_NOTE + (
                  "With C1 the Ledger step reads N and R, and the Lua predicts the total T of `P:5984-6022` from the `.shop log` rows in order and N, R; no pre-step is needed. " if C1 else
                  "THE BRIDGE (SHEET DECISIONS 1, its alternative; a card a lab can make green now): the ledger is known by construction instead of read. "
                  "230 PRE-STEP before every run: the world stopped, `test-cases/Easter/lab-overlay/eg_death_ledger_reset.sql` on its characters DB (the slot One's `character_egg_loot` deleted), "
                  "the world started (the ledger is read into memory only at start, and the slot reset does not touch it). Then N = 1 and R = 0 at the death (this card's own open is the one record), "
                  "and the Lua predicts T from the `.shop log` rows in order against them: one 92010 row paired with the record (40), the other at its price (300 on the lab row), T = 340. "
                  "Without a known ledger T cannot be predicted from the `.shop log` rows and the refund line alone: R refunded records zero out the first rows and nothing a player or GM can read shows R "
                  "(Gizbert lists only unrefunded records whose items are carried). The Death step prints the line's N split into zeros, forties and fulls (not judged): a zero or two forties mean the pre-step was skipped. "
                  "WHAT WAITS FOR C1: the direct read of N and R that replaces the pre-step (the Ledger step); the clauses themselves are the same. "),
              "ALONE ON ITS WORLD for the pre-step's restart only (the global state is the world's in-memory ledger, reloaded by the restart); after it NOT WITH any other egg card on the same slot before this card "
              "(an open writes a record the prediction does not count), and NOT WITH any egg card on the same world (its summoned killer, a hostile elite, stands at the shared spot until the Restore). "
              "NOT WITH: eg-refund or itself on the same slot account on another world while the worlds share a logon DB (`shop_coins` and `shop_logs` are the account's, SHEET open check 6.5). "
              "WHAT THE RESTORE UNDOES: the killer (`.npc summon` makes a temporary summon that despawns only on its own death) is removed by `.npc delete`; "
              "the slot reset restores `mortality_status` and the character (as the old card relied on); the ledger record of the open stays (the next run's pre-step clears it); "
              "the gravestone \"Grave of One (level 60)\" stays in memory until a restart "
              "(7200 min, harmless, SHEET note 3). The Death, After and Restore steps run before the kick (the line says 120 s, the timer is 300 s, SHEET note 2). "])
    c.god_off = "the card judges the lead's hardcore death: a mob kills the character in the Death step (no GM kill command may touch a hardcore character); the slot reset restores the character"
    CARDS.append(c)


def main():
    build_cards()
    for c in CARDS:
        put(os.path.join(HERE, "Alliance", c.cid, "card.toml"), render(c))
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
