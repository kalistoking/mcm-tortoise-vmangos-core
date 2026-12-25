import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Darkmoon-Faire/df_cards.py"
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
    into the slot's name; no unit name here holds one, but the escape stays so a name never breaks the literal."""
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
    if mx is None and mn == 0:
        mx = 1000  # a recorded clause: `min = 0` needs a `max`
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


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import lead_reset  # noqa: E402


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    setup.actions = lead_reset.actions(lua, w) + setup.actions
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


def q(s):
    return "'" + s.replace(chr(92), chr(92) * 2).replace("'", chr(92) + "'") + "'"


# ==== the card's Lua: the `.event <id>` reply record, the freeze, the event keeper, the gossip, quest, item and pet-bar readers
DF_LUA = (
    "trtEA = {} trtDV = {} trtDVF = {} trtHOLD = false trtDIS = {} trtFD = {} trtLE = 0 trtFZ = false trtHEAL = false trtB = 0 trtT0 = 0 trtEXP = 0 "
    # the system lines: `Event <id>: ... [active]` (586), its `Driven by: <owner>; ...` line, `Event <id> is (already) enabled! / disabled!`
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() local m = tostring(arg1) local _, _, ev = string.find(m, 'Event (%d+): ') "
    "if ev then trtLE = tonumber(ev) trtEA[trtLE] = (string.find(m, '[active]', 1, true) ~= nil) end "
    "local _, _, dv = string.find(m, 'Driven by: ([^;]+)') if dv and trtLE > 0 then trtDV[trtLE] = dv trtDVF[trtLE] = m end "
    "local _, _, de = string.find(m, 'Event (%d+) is .*disabled!') if de then trtDIS[tonumber(de)] = true end "
    "local _, _, en = string.find(m, 'Event (%d+) is .*enabled!') if en then trtDIS[tonumber(en)] = false "
    "if string.find(m, ' is enabled!', 1, true) then trtHEAL = true end "
    # a hold left behind (the lab's saved variable 30970, set to a far time) answers `changed from <it> to 1` when it is cleared: the schedule needs a pass
    "local _, _, hv = string.find(m, 'Variable 30970 [%a ]+ (%d+)') if hv and tonumber(hv) > 3000000000 then trtHEAL = true end end end) end return 'df watch' end "
    # a scheduler drives event 4 unless its `Driven by:` line says nobody does (a build without the line: the core's)
    "function trtdriven() return trtDV[4] ~= 'window/schedule' end "
    # `window/schedule; hardcoded 0` is the faire run by schedule rows: the lab's hold variable keeps a started or stopped event as it is;
    # `window/schedule; hardcoded 1` has nobody driving; `<core>` or a module's name is frozen by `.event disable 4`
    "function trtfreeze() if trtDV[4] == 'window/schedule' then if string.find(tostring(trtDVF[4]), 'hardcoded 0', 1, true) then "
    "SendChatMessage('.variable 30970 4102444800', 'SAY') trtHOLD = true return 'df freeze hold driver=' .. tostring(trtDV[4]) end "
    "return 'df freeze none driver=' .. tostring(trtDV[4]) end "
    "SendChatMessage('.event disable 4', 'SAY') trtFZ = true return 'df freeze 4 driver=' .. tostring(trtDV[4]) end "
    # a start; 4 frozen is enabled for its start and disabled again (a disabled event refuses `.event start`)
    "function trtgo(e) if e == 4 and trtFZ then SendChatMessage('.event enable 4', 'SAY') SendChatMessage('.event start 4', 'SAY') "
    "SendChatMessage('.event disable 4', 'SAY') else SendChatMessage('.event start ' .. e, 'SAY') end trtEA[e] = true return ' start' .. e end "
    # every active event but the wanted one is stopped, the wanted one started if it is not active (nil wants none)
    "function trtfix(want) local o = '' for _, e in ipairs({ 4, 5, 23, 24 }) do if e ~= want and trtEA[e] then "
    "SendChatMessage('.event stop ' .. e, 'SAY') trtEA[e] = false o = o .. ' stop' .. e end end "
    "if want and not trtEA[want] then o = o .. trtgo(want) end return 'df fix' .. o .. ' end' end "
    "function trtstate(k) return 'df ' .. k .. ' 4=' .. tostring(trtEA[4]) .. ' 5=' .. tostring(trtEA[5]) .. ' 23=' .. tostring(trtEA[23]) "
    ".. ' 24=' .. tostring(trtEA[24]) .. ' driver=' .. tostring(trtDV[4]) .. ' frozen=' .. tostring(trtFZ) .. ' hold=' .. tostring(trtHOLD) end "
    "function trtfound() for _, e in ipairs({ 4, 5, 23, 24 }) do trtFD[e] = trtEA[e] and true or false end return trtstate('found') end "
    # the Restore: all four stopped, the freeze undone (4 is down by then, so the enable only clears the flag), the found ones started
    "function trtback() local o = '' for _, e in ipairs({ 4, 5, 23, 24 }) do if trtEA[e] then SendChatMessage('.event stop ' .. e, 'SAY') "
    "trtEA[e] = false o = o .. ' stop' .. e end end if trtFZ then SendChatMessage('.event enable 4', 'SAY') trtFZ = false o = o .. ' thaw4' end "
    "for _, e in ipairs({ 4, 5, 23, 24 }) do if trtFD[e] then SendChatMessage('.event start ' .. e, 'SAY') o = o .. ' start' .. e end end "
    "if trtHOLD then SendChatMessage('.variable 30970 1', 'SAY') trtHOLD = false o = o .. ' unhold' end "
    "return 'df back' .. o .. ' end' end "
    "function trtsame() local o = 'ok' for _, e in ipairs({ 4, 5, 23, 24 }) do if (trtEA[e] and true or false) ~= (trtFD[e] and true or false) then o = 'bad' end end "
    "if trtDIS[4] then o = 'bad' end return 'df same ' .. o .. ' ' .. trtstate('now') .. ' dis4=' .. tostring(trtDIS[4]) end "
    # the gossip as the lead sees it: the text holds one of the phrases (yes / no), the option count, the first option
    "function trtgx(k, ...) local t = '' if GetGossipText then t = tostring(GetGossipText()) end local n = 0 local f = '' "
    "if GossipFrame and GossipFrame:IsShown() then local o = { GetGossipOptions() } n = table.getn(o) / 2 f = tostring(o[1]) end "
    "local y = 'no' for i = 1, table.getn(arg) do if string.find(t, arg[i], 1, true) then y = 'yes' end end "
    "return 'df gx' .. k .. ' text=' .. y .. ' n=' .. n .. ' [' .. f .. ']' end "
    "function trtsel(n) SelectGossipOption(n) return 'df sel' .. n end "
    "function trtclose() CloseGossip() return 'df closed' end "
    # the count of an item in the bags (a bag scan: the 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbase(id) trtB = trtcount(id) return 'df base' .. id .. '=' .. trtB end "
    "function trtgain(id) return 'df gain' .. id .. '=' .. (trtcount(id) - trtB) end "
    "function trthas(id) return 'df has' .. id .. '=' .. trtcount(id) end "
    # a use of an item from the bags (the spell it casts targets the selected unit)
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) "
    "if SpellIsTargeting() then SpellTargetUnit('target') end return 'df use' .. id .. '=yes' end end end return 'df use' .. id .. '=none' end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists)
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
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'df q=complete' end return 'df q=open' end end return 'df q=absent' end "
    # the pet bar: every slot's name; a press of the slot of that name; the GM fallback has the selected tonk cast the spell when the bar lacks it
    "function trtbar() local o = '' for i = 1, 10 do local nm = GetPetActionInfo(i) o = o .. i .. '=' .. tostring(nm) .. ';' end return 'df bar ' .. o .. ' end' end "
    "function trtpet(p) for i = 1, 10 do local nm = GetPetActionInfo(i) if nm == p then CastPetAction(i) "
    "return 'df pet ' .. p .. '=slot' .. i end end return 'df pet ' .. p .. '=none' end "
    "function trtpetor(p, id) local r = trtpet(p) if string.find(r, '=none', 1, true) then SendChatMessage('.cast self ' .. id .. ' triggered', 'SAY') "
    "r = r .. ' gm' .. id end return r end "
    "function trtdrain() local r = trtpet('Activate MG Turret') if string.find(r, '=none', 1, true) then r = trtpet('Flamethrower') end "
    "if string.find(r, '=none', 1, true) then SendChatMessage('.cast self 25027 triggered', 'SAY') r = r .. ' gm25027' end return 'df drain ' .. r end "
    "function trtmana(k) return 'df mana' .. k .. '=' .. tostring(UnitMana('pet')) end "
    # the week of the faire from the client's calendar: even week Horde, odd Alliance, Wednesday the installation
    "function trtwk() local d = date('*t') local wk = math.floor((d.yday - d.wday + 7) / 7) + 1 local h = (math.mod(wk, 2) == 0) "
    "if d.wday == 4 then trtEXP = h and 24 or 23 else trtEXP = h and 5 or 4 end "
    "return 'df week=' .. wk .. ' exp=' .. trtEXP .. ' yday=' .. d.yday .. ' wday=' .. d.wday end "
    "function trtone() local o = 0 for _, e in ipairs({ 4, 5, 23, 24 }) do if trtEA[e] then o = o + 1 end end "
    "return 'df one ' .. ((o == 1 and trtEA[trtEXP]) and 'ok' or 'bad') .. ' active=' .. o .. ' exp=' .. trtEXP end "
    "function trtmark() trtT0 = GetTime() return 'df t0' end "
    "function trtsince(s) return GetTime() - trtT0 >= s end "
    "function trtpoll(e, want) SendChatMessage('.event ' .. e, 'SAY') return trtEA[e] == want end "
    "function trtdt(k) return 'df ' .. k .. ' dt=' .. string.format('%.0f', GetTime() - trtT0) end "
    "return 'df lua'")

SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.gps`, `.cooldown`, `.additem`, `.unaura` and `.quest remove` take the server's selection")
GM_OFF = [say(".gm off", "the lead is a player from here on: a GM sees what a player does not, so every hop and reading is a player's"), w(2)]
EVS = (4, 5, 23, 24)


def info_read(tag, ev):
    return [mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: the event as the server holds it (its `Driven by:` line where the build prints one)"), w(1.5), mark(tag + "e")]


def reads(tag, want, premise=True, judge=True):
    """All four events read; the replies are the premise, the wanted one is active and the others are not (`want` None: none is).
    `judge` False: only the replies are checked (the Restore compares the four with what the Setup found)."""
    a, chk = [], []
    for ev in EVS:
        t = "%s%d" % (tag, ev)
        a += info_read(t, ev)
        chk.append(E("Event %d: " % ev, "chat", after=t, before=t + "e", mn=1, premise=True, quote="`.event %d` answers (the premise: the event is known)" % ev))
        if not judge:
            continue
        if ev == want:
            chk.append(E(" [active]", "chat", after=t, before=t + "e", mn=1, premise=premise, quote="G2: the event %d is active" % ev))
        else:
            chk.append(F(" [active]", "chat", after=t, before=t + "e", premise=premise, quote="G2: the event %d is not active" % ev))
    return a, chk


HEAL = [say(".event enable 4", "FALLBACK, setup: a freeze a broken run left behind is undone (a clean world answers `Event 4 is already enabled!`)"), w(1.5)]


def setup_step(want, neutral_guid, neutral_what, ai=None, extra=None):
    """Setup: GM on, the Lua, god mode, the hop to a neutral spot far from the grounds, a leftover freeze undone, event 4 read (its driver), the scheduler
    frozen while one drives 4, the four read (what the Restore puts back), the unwanted stopped, the wanted started, all four read again, the AI class of
    `ai` (a name, a guid) read, the `extra` GM acts (the lead selected), then a player."""
    a = [mark("s0"), say(".gm on"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that)"), w(0.5),
         lua(DF_LUA, "the card's Lua: the `.event <id>` reply record, the freeze, the event keeper, the gossip, quest, bag and pet-bar readers"),
         lua("return trtwatch()", "the `.event <id>` reply record is armed"), SELF, w(0.5),
         say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
         say(".go creature %d" % neutral_guid, "FALLBACK, setup: the hop to %s, far from the grounds, so every unit of the faire is first seen in a step" % neutral_what), w(4)]
    a += HEAL + info_read("d4", 4)
    a += [mark("fz"), lua("return trtfreeze()", "FALLBACK, setup: while a scheduler drives event 4 (its `Driven by:` line; a build without the line: the core's), "
                      "`.event disable 4` freezes it, so no pass undoes the card's starts and stops; nobody driving it, nothing is frozen"), w(1.5)]
    for ev in EVS:
        a += info_read("f%d" % ev, ev)
    a += [lua("return trtfound()", "recorded: the four events as the world held them, frozen; the Restore puts exactly this back"),
          lua("return trtfix(%s)" % ("nil" if want is None else want), "FALLBACK, setup: stop each active event the card does not want, start the one it wants"), w(3.5)]
    chk = [E("Event 4: ", "chat", after="d4", before="d4e", mn=1, premise=True, quote="`.event 4` answers (the premise: the event is known)"),
           E("Driven by: ", "chat", after="d4", before="d4e", mn=0, quote="W1 (recorded): who drives event 4 (`<core>` while the scheduler is the core's, the module's name after the move)"),
           E("df freeze ", "lua", after="fz", within=5, mn=1, premise=True, quote="the freeze decided: frozen while a scheduler drives 4, untouched when nobody does")]
    ra, rc = reads("v", want)
    a += ra
    chk += rc
    if ai:
        a += [say(".go creature %d" % ai[1], "FALLBACK, setup: the hop to %s (its AI class is read as a GM)" % ai[0]), w(3), pick(ai[0], every=0.5, mx=16),
              mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % ai[0]), wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
              clear_target()]
        chk.append(E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
                     quote="W2: %s answers `.npc aiinfo` (its class, recorded in the chat log, is the mode read: the module's GetAI on C++, none on rows)" % ai[0]))
    if not ai:
        a += [mark("ai", "the lab proof is the mark alone: the card has no knob creature, so no `.npc aiinfo` (`lab = false`)")]
    if extra:
        a += [SELF, w(0.5)] + extra
    a += GM_OFF + [lua("return trtstate('begin')", "recorded: the four events once more, as a player begins")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, the hop to a far spot, the scheduler frozen, the other events stopped and %s started" % ("event %d" % want if want else "none"),
                a, chk, control=True, timeout=240, ferr=False)


def restore_step(done, extra=None):
    """Restore: the `extra` GM acts (the lead selected), the four read, all stopped, the freeze undone, the found ones started, the four read and compared
    with what the Setup found (and 4 no longer disabled)."""
    a = [mark("z")] + ([SELF, w(0.5)] + extra if extra else [])
    ra, chk = reads("q", None, judge=False)
    a += ra + [lua("return trtback()", "FALLBACK, restore: the four stopped, `.event enable 4` when the card froze the scheduler, the events the Setup found started again"), w(3.5)]
    rb, chk2 = reads("r", None, judge=False)
    a += rb + [lua("return trtsame()", "the four as the Setup found them, and event 4 not disabled"), w(1)]
    chk += chk2 + [E("df same ok", "lua", after="z", mn=1, quote="the Restore: the four events as the Setup found them and the scheduler no longer frozen"),
                   FERR("z", "a console error while the restore plays")]
    return Step("Restore", "Restore: %s; the four events put back as the Setup found them, the freeze undone" % done, a, chk,
                control=True, timeout=150, ferr=False)


class Card:
    def __init__(self, cid, group, lead, title, steps, est, header, expect_fail, covers, week=False):
        self.cid, self.group, self.lead, self.title, self.steps, self.est = cid, group, lead, title, steps, est
        self.header, self.expect_fail, self.covers, self.week = header, expect_fail, covers, week
        self.timeout = timeout_of(est)


class Marks:
    """The mark `finish` puts at each judged step's start: s1, s2, ... in the order the steps are made."""
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return "s%d" % self.n


def hopc(guid, what, settle=3):
    return [say(".go creature %d" % guid, "FALLBACK, a GM hop (one per spot): %s; `.go creature` follows a walking unit to where it stands" % what), w(settle)]


def rehop(guid):
    return say(".go creature %d" % guid, "FALLBACK, a GM hop again right before the click: a waypoint walker walks on (~2.5 yd/s) and the gossip cursor grays past 5.56 yd")


def hopo(guid, what, settle=3):
    return [say(".go object %d" % guid, "FALLBACK, a GM hop (one per spot): %s" % what), w(settle)]


def clickc(guid, c=None, cont=False):
    d = {"click": guid}
    if cont:
        d["no_service"] = "continue"
    return A(d, c)


def clicko(guid, c=None):
    return A({"click": {"object": guid}}, c)


def read_gossip(k, *phrases, c=None):
    return [w(1.5), lua("return trtgx(%s, %s)" % (q(k), ", ".join(q(p) for p in phrases)), c)]


def quest_take(title, tag):
    return [lua("return 'df acc%s=' .. trtaccept(%s)" % (tag, q(title)), "the quest is picked from the list"), w(1.5),
            lua("return 'df acc%s=' .. trtaccept(%s)" % (tag, q(title)), "and accepted in its dialog"), w(1.5)]


def quest_turn(title, tag):
    a = []
    for i in range(3):
        a += [lua("return 'df tin%s%d=' .. trtturnin(%s)" % (tag, i, q(title)), "the quest is picked, completed and the reward taken, a dialog at a time"), w(1.5)]
    return a


def tix_checks(m, within, n):
    return [E("df gain19182=%d" % n, "lua", after=m, within=within, mn=1, quote="Q1: %d Darkmoon Faire Tickets 19182 are gained (the bag count before and after)" % n)]


def qremove(*ids):
    a = []
    for i in ids:
        a += [say(".quest remove %d" % i, "FALLBACK, setup: %d is not repeatable; a past run's reward or open quest is cleared so the lead can take it again" % i), w(1)]
    return a


# the carnies' gossip texts: 7354 (the installation) and 7382 (the faire) each draw one of four broadcast texts
T7354 = ["Can't you see I've got work to do here?", "Faire's a coming!", "That's right friend! The Darkmoon Faire is going to be right here",
         "Won't be long now until the Darkmoon Faire opens"]
T7382 = ["Sure are a lot of litter bugs around here", "Having a good time?", "Don't forget to buy refreshments and souvenirs!",
         "The Darkmoon Faire is the greatest event on all of Azeroth!"]


def cannon_checks(m, prep, lead):
    return [E("aura+ player %d " % prep, "wire", any_=["spell %d by " % prep, "start %d by " % prep], after=m, within=12, mn=1,
              quote="C1: the cannon's Cannon Prep %d is on %s (or its cast is seen)" % (prep, lead)),
            E("aura+ player 24742 ", "wire", after=m, within=16, mn=0,
              quote="C2 (recorded): the wings' aura slot; the server sends none for 24742 on either mode (rounds 73-74: the hit is on the wire, the aura line never is)"),
            E("spell 24742 by 15218 hit on player", "wire", after=m, within=16, mn=1,
              quote="C1, C2: 3.2 s later Fire Cannon 24731 hit the Faire Cannon Trigger 15218 and it hit %s with the Magic Wings 24742 "
                    "(24731 is triggered and has no visual, so it is never on the wire: its hit is read through the wings' hit)" % lead),
            E(" Zone: ", "chat", after="c9", within=5, mn=1, quote="C2 (recorded): %s's landing, the `.gps` reply" % lead)]


# ==== df-elwynn
def elwynn_card():
    M = Marks()
    steps = []
    m = M()
    a = hopc(8969, "an installation carnie (event 23), 14849") + [pick("Darkmoon Faire Carnie", every=0.5, mx=16), clickc(8969, "the carnie's gossip")] + \
        read_gossip("ca", *T7354)
    chk = [E("seen 14849 ", "wire", after=m, within=10, mn=1, quote="L3: an installation carnie 14849 is streamed (event 23)"),
           E("go+ 179964 ", "wire", after=m, within=10, mn=1, quote="L3: the installation sign 179964 is created (event 23)"),
           F("seen 14822 ", "wire", after=m, within=10, quote="G10: Sayge is not there while only the installation is up"),
           F("seen 14823 ", "wire", after=m, within=10, quote="G10: Silas is not there while only the installation is up"),
           E("df gxca text=yes", "lua", after=m, within=10, mn=1, quote="L7: the carnie's text 7354 (one of its four broadcast texts)")]
    steps.append(Step("Installation", "Installation: the carnie and the sign stand, Sayge and Silas do not, the carnie says a 7354 line", a, chk, timeout=60))

    m = M()
    a = [say(".event stop 23", "FALLBACK, a GM act: the installation is stopped (the card started it)"), w(2.5), mark("a1"),
         lua("return 'df' .. trtgo(4)", "FALLBACK, a GM act: the faire is started (frozen: `.event enable 4`, `.event start 4`, `.event disable 4`)"), w(2)] + \
        hopc(56600, "Silas Darkmoon 14823", 4)
    chk = [E("gone 14849 ", "wire", after=m, within=8, mn=1, quote="G10: the installation's carnies leave with `.event stop 23`"),
           E("seen 14823 ", "wire", after="a1", within=12, mn=1, quote="G10, L1: Silas is streamed when the faire starts"),
           E("seen 14822 ", "wire", after="a1", within=12, mn=1, quote="G10, L1: Sayge is streamed"),
           E("seen 10445 ", "wire", after="a1", within=12, mn=1, quote="G10, L1: Selina Dourman is streamed"),
           E("go+ 180335 ", "wire", after="a1", within=12, mn=1, quote="G10, L1: the music doodad 180335 is created"),
           E("go+ 180515 ", "wire", after="a1", within=12, mn=1, quote="G10, L1: the cannon 180515 is created (judged in the Faire step: it comes into sight with the faire, before the Cannon step's hop)")]
    steps.append(Step("Faire", "Faire: the installation is stopped, the faire started: Silas, Sayge, Selina and the music doodad appear", a, chk, timeout=60))

    m = M()
    a = hopc(56613, "a carnie 14849 of the faire (event 4)") + [pick("Darkmoon Faire Carnie", every=0.5, mx=16), rehop(56613), clickc(56613, "the carnie's gossip")] + \
        read_gossip("cb", *T7382)
    chk = [E("df gxcb text=yes", "lua", after=m, within=10, mn=1, quote="L7: the carnie's text 7382 (one of its four broadcast texts)")]
    steps.append(Step("Carnie", "Carnie: the carnie of the faire says a 7382 line", a, chk, timeout=60))

    m = M()
    a = hopc(144028, "Melnan Darkstone 14842, the Ironforge barker") + [pick("Melnan Darkstone", every=0.5, mx=16), rehop(144028), clickc(144028, "the barker's gossip"), w(1.5)] + \
        quest_take("The Darkmoon Faire", "m") + [lua("return trtq('The Darkmoon Faire')", "the quest log")]
    chk = [E("df accm=accepted", "lua", after=m, within=20, mn=1, quote="L4: the barker offers 7905 The Darkmoon Faire and One accepts it"),
           E("df q=complete", "lua", any_=["df q=open"], after=m, within=20, mn=1, quote="L4: the quest is in the log (7905 has no objective, so the log shows it complete at once; Gelvas takes it)")]
    steps.append(Step("Barker", "Barker: Melnan in Ironforge gives the quest The Darkmoon Faire (7905)", a, chk, timeout=90))

    m = M()
    a = hopc(56342, "Yebb Neblegear 14829") + [SELF, w(0.5), say(".modify rep 909 0", "FALLBACK, setup: Yebb's quest 7899 is not offered above 500 of faction 909, which earlier runs pass"), w(1), lua("return trtbase(19182)", "the ticket count before"),
                                              say(".additem 5134 5", "FALLBACK, a GM act: the five items of 7899 Small Furry Paws are given"), w(1.5),
                                              pick("Yebb Neblegear", every=0.5, mx=16), clickc(56342, "Yebb's gossip"), w(1.5)] + \
        quest_take("Small Furry Paws", "y") + quest_turn("Small Furry Paws", "y") + [lua("return trtgain(19182)", "the ticket count after")]
    chk = [E("df gain19182=1", "lua", after=m, within=30, mn=1, quote="Q1: Yebb takes the 7899 turn-in and it gives one ticket (19182); with the five paws in the bags he offers it ready to turn in, so no accept dialog shows (`df accy=` is only recorded)")]
    steps.append(Step("Yebb", "Yebb: one repeatable turn-in with the items given by hand, one ticket", a, chk, timeout=90))

    m = M()
    a = hopc(56498, "Gelvas Grimegate 14828") + [lua("return trtbase(19182)", "the ticket count before"), pick("Gelvas Grimegate", every=0.5, mx=16),
                                                clickc(56498, "Gelvas's gossip"), w(1.5)] + quest_turn("The Darkmoon Faire", "g") + [lua("return trtgain(19182)", "the ticket count after")]
    steps.append(Step("Gelvas", "Gelvas: the quest 7905 is turned in, five tickets", a, tix_checks(m, 30, 5), timeout=90))

    m = M()
    a = hopo(8658, "the Faire Cannon 180515", 4) + [SELF, w(0.5), clicko(8658, "One uses the cannon"), w(10), mark("c9"), say(".gps", "FALLBACK, a GM read: where One landed (recorded)"), w(2.5)]
    chk = cannon_checks(m, 24832, "One")
    steps.append(Step("Cannon", "Cannon: One uses the cannon: Cannon Prep, then the wings from the trigger Fire Cannon hit", a, chk, timeout=90))

    m = M()
    a = hopo(28594, "the music doodad 180335", 3) + [wait_for("chat", "Silas Darkmoon", 160, after=m)]
    chk = [E("Silas Darkmoon ", "chat", after=m, within=160, mn=1, quote="L5: Silas speaks (says or yells) within 160 s")]
    steps.append(Step("Silas", "Silas: a line of his within 160 s", a, chk, timeout=200))

    m = M()
    a = [wait_for("wire", "sound object 8440 at ", 310, after=m)]
    chk = [E("sound object 8440 at ", "wire", after=m, within=310, mn=1, quote="M1: the doodad plays 8440 to the players near it within 310 s (every 300 s)")]
    steps.append(Step("Music", "Music: the doodad plays 8440 within 310 s", a, chk, timeout=340))

    m = M()
    a = [say(".event stop 4", "FALLBACK, a GM act: the faire is stopped (the card started it)"), w(3)]
    chk = [E("gone 14823 ", "wire", after=m, within=10, mn=1, quote="G10: Silas leaves with `.event stop 4`")]
    steps.append(Step("Stop", "Stop: the faire is stopped, Silas leaves", a, chk, timeout=60))

    setup = setup_step(23, 144028, "Melnan in Ironforge", extra=qremove(7905, 7899))
    allsteps = [setup] + steps + [restore_step("the faire was stopped by the card")]
    hdr = ["LEAD FACTION: Alliance content, so One.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler: while one drives event 4 the Setup freezes it with `.event disable 4` "
           "(a write to game_event.disabled in the world DB), so no pass undoes the card's starts and stops. Alone on its world: the events are world-wide "
           "and the freeze stops the scheduler for every player. One's quests 7905 and 7899 are cleared by `.quest remove` in the Setup.",
           "LONGEST RUN: the 160 s Silas wait and the 310 s music wait. WHAT THE RESTORE UNDOES: all four stopped, the freeze undone (`.event enable 4`), "
           "the events the Setup found started again, then compared with what it found.",
           "THE STEPS: Installation (23), Faire (4), Carnie, Barker, Yebb, Gelvas, Cannon, Silas, Music, Stop.",
           "KNOWN FAILS: none: on a rows world the faire is held through the lab hold variable and the music is the rows' spawn script."]
    return Card("df-elwynn", "Elwynn", "One", "Darkmoon Faire: the Elwynn grounds, the barker, the cannon and the music", allsteps, 1150, hdr, {},
                ["G10", "L1", "L3", "L4", "L5", "L7", "Q1", "M1", "C1", "C2"])


# ==== df-mulgore
def mulgore_card():
    M = Marks()
    steps = []
    m = M()
    a = hopc(1182163, "an installation carnie (event 24), 14849") + [pick("Darkmoon Faire Carnie", every=0.5, mx=16), rehop(1182163), clickc(1182163, "the carnie's gossip")] + \
        read_gossip("ca", *T7354)
    chk = [E("seen 14849 ", "wire", after=m, within=10, mn=1, quote="L3: an installation carnie 14849 is streamed (event 24)"),
           E("go+ 186253 ", "wire", after=m, within=10, mn=1, quote="L3: the installation sign 186253 is created (event 24)"),
           F("seen 14822 ", "wire", after=m, within=10, quote="G10: Sayge is not there while only the installation is up"),
           F("seen 14823 ", "wire", after=m, within=10, quote="G10: Silas is not there while only the installation is up"),
           E("df gxca text=yes", "lua", after=m, within=10, mn=1, quote="L7: the carnie's text 7354 (one of its four broadcast texts)")]
    steps.append(Step("Installation", "Installation: the carnie and the sign stand, Sayge and Silas do not", a, chk, timeout=60))

    m = M()
    a = [say(".event stop 24", "FALLBACK, a GM act: the installation is stopped (the card started it)"), w(2.5), mark("a1"),
         lua("return 'df' .. trtgo(5)", "FALLBACK, a GM act: the faire is started"), w(2)] + hopc(54340, "Silas Darkmoon 14823", 4)
    chk = [E("gone 14849 ", "wire", after=m, within=8, mn=1, quote="G10: the installation's carnies leave with `.event stop 24`"),
           E("seen 14823 ", "wire", after="a1", within=12, mn=1, quote="G10, L2: Silas is streamed when the faire starts"),
           E("seen 14822 ", "wire", after="a1", within=12, mn=1, quote="G10, L2: Sayge is streamed"),
           E("seen 14828 ", "wire", after="a1", within=12, mn=1, quote="G10, L2: Gelvas Grimegate is streamed"),
           E("go+ 180452 ", "wire", after="a1", within=12, mn=1, quote="G10: the cannon 180452 is created (judged in the Faire step: it comes into sight with the faire, before the Cannon step's hop)")]
    steps.append(Step("Faire", "Faire: the installation is stopped, the faire started: Silas, Sayge and Gelvas appear", a, chk, timeout=60))

    m = M()
    a = hopc(54395, "Kruban Darkblade 14843, the Orgrimmar barker") + [pick("Kruban Darkblade", every=0.5, mx=16), rehop(54395), clickc(54395, "the barker's gossip"), w(1.5)] + \
        quest_take("The Darkmoon Faire", "m") + [lua("return trtq('The Darkmoon Faire')", "the quest log")]
    chk = [E("df accm=accepted", "lua", after=m, within=20, mn=1, quote="L4: the barker offers 7926 The Darkmoon Faire and Orko accepts it"),
           E("df q=complete", "lua", any_=["df q=open"], after=m, within=20, mn=1, quote="L4: the quest is in the log (7926 has no objective, so the log shows it complete at once; Gelvas takes it)")]
    steps.append(Step("Barker", "Barker: Kruban in Orgrimmar gives the quest The Darkmoon Faire (7926)", a, chk, timeout=90))

    m = M()
    a = hopc(54384, "Gelvas Grimegate 14828") + [lua("return trtbase(19182)", "the ticket count before"), pick("Gelvas Grimegate", every=0.5, mx=16),
                                                clickc(54384, "Gelvas's gossip"), w(1.5)] + quest_turn("The Darkmoon Faire", "g") + [lua("return trtgain(19182)", "the ticket count after")]
    steps.append(Step("Gelvas", "Gelvas: the quest 7926 is turned in, five tickets", a, tix_checks(m, 30, 5), timeout=90))

    m = M()
    a = hopo(7705, "the bluff's Faire Cannon 180452 (the lift is not walked)", 4) + [SELF, w(0.5), clicko(7705, "Orko uses the cannon"), w(10), mark("c9"),
                                                                                    say(".gps", "FALLBACK, a GM read: where Orko landed (recorded)"), w(2.5)]
    chk = cannon_checks(m, 24743, "Orko")
    steps.append(Step("Cannon", "Cannon: Orko uses the bluff's cannon: Cannon Prep, then the wings from the trigger Fire Cannon hit", a, chk, timeout=90))

    m = M()
    a = [say(".event stop 5", "FALLBACK, a GM act: the Mulgore faire is stopped"), w(2.5),
         lua("return 'df' .. trtgo(4)", "FALLBACK, a GM act: the Elwynn faire is started (M3: it plays here too; frozen: enable, start, disable)"), w(2)] + \
        hopo(21, "the permanent music doodad, guid 21", 3) + [wait_for("wire", "sound object 8440 at ", 310, after=m)]
    chk = [E("sound object 8440 at ", "wire", after=m, within=310, mn=1, quote="M3: with 4 up and 5 down the permanent Mulgore doodad plays 8440 within 310 s")]
    steps.append(Step("Music", "Music: the Mulgore doodad plays while only the Elwynn faire is up", a, chk, timeout=340))

    setup = setup_step(24, 54395, "Kruban in Orgrimmar", extra=qremove(7926))
    allsteps = [setup] + steps + [restore_step("the Elwynn faire is stopped")]
    hdr = ["LEAD FACTION: Horde content, so Orko.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler, frozen by `.event disable 4` while one drives event 4 (a write to "
           "game_event.disabled). Alone on its world: the events are world-wide and the freeze stops the scheduler for every player. Orko's quest 7926 "
           "is cleared by `.quest remove` in the Setup.",
           "LONGEST RUN: the 310 s music wait. WHAT THE RESTORE UNDOES: all four stopped, the freeze undone, the events the Setup found started again "
           "and compared with what it found.",
           "THE STEPS: Installation (24), Faire (5), Barker, Gelvas, Cannon, Music (5 stopped, 4 started).",
           "KNOWN FAILS: none: on a rows world the faire is held through the lab hold variable and the music is the rows' spawn script.",
           "SHEET POINTS NOT FOLLOWED: the Thunder Bluff lift is not walked, the cannon is reached by a hop."]
    return Card("df-mulgore", "Mulgore", "Orko", "Darkmoon Faire: the Mulgore grounds, the barker, the bluff's cannon", allsteps, 950, hdr, {},
                ["G10", "L2", "L3", "L4", "M3", "C1", "C2"])


# ==== df-sayge
SAYGE = 56615
PATHS = [  # (first answer, the menu's text, second answer, buff)
    (1, "You are the sworn executioner", 1, 23768), (1, "You are the sworn executioner", 2, 23769), (1, "You are the sworn executioner", 3, 23767),
    (2, "You are on a diplomatic mission", 1, 23738), (2, "You are on a diplomatic mission", 2, 23766),
    (3, "Your brother seeks to join the ranks", 1, 23737), (3, "Your brother seeks to join the ranks", 2, 23735), (3, "Your brother seeks to join the ranks", 3, 23736),
    (4, "You alone have defeated a terrible beast", 1, 23766)]
BUFFS = {23768: "damage", 23769: "resistance", 23767: "armor", 23738: "spirit", 23766: "intellect", 23737: "stamina", 23735: "strength", 23736: "agility"}


# a use of an item whose spell is a ground cast: it only arms the cursor; the card's `ground_click = "feet"` then clicks the
# ground at the lead's feet, as a player clicks the terrain beside him (the minimap's ground cast lifts the point 8 yards, so
# what it summons hangs in the air); defined by the one card that needs it
GROUND_USE = (
    "function trtuseg(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) local g = 'no' "
    "if SpellIsTargeting() then g = 'yes' end "
    "return 'df use' .. id .. '=yes ground' .. id .. '=' .. g end end end return 'df ground' .. id .. '=none' end "
)


def sayge_card():
    M = Marks()
    steps = []
    m = M()
    a = hopc(SAYGE, "Sayge 14822", 3) + [pick("Sayge", every=0.5, mx=16), clickc(SAYGE, "Sayge's gossip")] + read_gossip("q0", "I have long known you'd seek me out") + [lua("return trtclose()")]
    chk = [E("df gxq0 text=yes n=1", "lua", after=m, within=10, mn=1, quote="S1: the hello is text 7339 with one option (\"Yes\")")]
    steps.append(Step("Hello", "Hello: Sayge's hello is the 7339 text with the one option", a, chk, timeout=60))
    seen = set()
    for k, (x, menu, y, buff) in enumerate(PATHS, 1):
        m = M()
        a = []
        if k > 1:
            a += [pick("Sayge", every=0.5, mx=16), clickc(SAYGE, "Sayge's hello again")] + read_gossip("h%d" % k, "I cannot currently give you your fortune") + [lua("return trtclose()")]
        a += [SELF, w(0.5), say(".cooldown", "FALLBACK, a GM act: One's cooldowns are cleared so the next fortune can be asked for (open check 6.7)"), w(1)]
        if buff in seen:
            a += [say(".unaura %d" % buff, "FALLBACK, a GM act: the %s buff of an earlier path is taken off, so this path's buff is seen arriving" % BUFFS[buff]), w(1)]
        seen.add(buff)
        a += [pick("Sayge", every=0.5, mx=16), clickc(SAYGE, "Sayge's hello")] + read_gossip("q%d" % k, "I have long known you'd seek me out") + \
            [lua("return trtsel(1)", "\"Yes\""), w(1.5), lua("return trtgx('w%d', 'Very well then')" % k), lua("return trtsel(%d)" % x, "the first answer"), w(1.5),
             lua("return trtgx('x%d', %s)" % (k, q(menu))), lua("return trtsel(%d)" % y, "the second answer"), w(2),
             lua("return trtgx('y%d', 'Your fortune is cast')" % k)]
        if k < len(PATHS):
            a.append(lua("return trtclose()", "the fortune window is closed so the next hello click is not swallowed"))
        chk = [E("df gxw%d text=yes n=4" % k, "lua", after=m, within=40, mn=1, quote="S2: the first question, text 7340, has four answers" if k == 1 else "S2: the first question, text 7340, again (four answers)"),
               E("df gxx%d text=yes n=3" % k, "lua", after=m, within=40, mn=1, quote="S2: the second question after answer %d (%s) has three answers" % (x, menu)),
               E("df gxy%d text=yes" % k, "lua", after=m, within=40, mn=1, quote="S2: the last answer gives text 7364"),
               E("aura+ player %d " % buff, "wire", after=m, within=40, mn=1, quote="S3: the buff %d (%s) is on One" % (buff, BUFFS[buff])),
               E("df gxq%d text=yes" % k, "lua", after=m, within=40, mn=1, quote="S1: with the cooldowns cleared the hello is 7339 again")]
        if k > 1:
            chk.append(E("df gxh%d text=yes" % k, "lua", after=m, within=40, mn=1, quote="S1: before the clear, with the last buff on cooldown, the hello is 7393"))
        steps.append(Step("Path %d" % k, "Path %d: answers %d and %d give the %s buff" % (k, x, y, BUFFS[buff]), a, chk, timeout=100))
    m = M()
    a = [lua("return trtbase(19422)"), lua("return trtsel(1)", "\"Thanks\""), w(2), lua("return trtgx('t', 'Here is your fortune')"), lua("return trtgain(19422)")]
    chk = [E("df gxt text=yes", "lua", after=m, within=15, mn=1, quote="S4: the last text is 7365"),
           E("df gain19422=1", "lua", after=m, within=15, mn=1, quote="S4: the fortune 19422 is in the bags")]
    steps.append(Step("Thanks", "Thanks: the fortune card is given", a, chk, timeout=60))
    names = [s.name for s in steps]
    setup = setup_step(4, 144028, "Melnan in Ironforge", ai=("Sayge", SAYGE),
                       extra=[say(".cooldown", "FALLBACK, setup: One's cooldowns are cleared, so a run within 2 h of the last one meets the fresh hello"), w(1),
                              say(".additem 19422 -1", "FALLBACK, setup: the unique fortune of a past run is taken, so this run's fortune fits in the bags"), w(1)])
    unbuff = []
    for b in BUFFS:
        unbuff += [say(".unaura %d" % b, "FALLBACK, restore: Sayge's %s buff is taken off One" % BUFFS[b]), w(0.5)]
    unbuff += [say(".cooldown", "FALLBACK, restore: One's fortune cooldowns are cleared"), w(1)]
    hdr = ["LEAD FACTION: Alliance content (Elwynn), so One.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler, frozen by `.event disable 4` while one drives event 4 (a write to "
           "game_event.disabled). Alone on its world: the events are world-wide and the freeze stops the scheduler for every player. One's cooldowns are "
           "cleared by `.cooldown` in the Setup and between the paths; the Restore takes the eight buffs off and clears the cooldowns again.",
           "THE STEPS: Hello, Path 1-9 (every buff once, every second question once), Thanks. KNOWN FAILS: none: the rows give Sayge's menus, buffs and fortune."]
    return Card("df-sayge", "Elwynn", "One", "Darkmoon Faire: Sayge's fortunes", [setup] + steps + [restore_step("the faire is stopped", unbuff)], 800, hdr,
                {}, ["W2", "S1", "S2", "S3", "S4"])


# ==== df-tonk
CONSOLE = 12680
PET_PICK = until("TargetUnit('pet') if UnitExists('pet') and UnitIsUnit('target', 'pet') then return true end return false", every=0.5, mx=10,
                 c="the tonk is selected (the GM fallback casts by the server's selection)")


def tonk_card():
    M = Marks()
    steps = []
    m = M()
    a = hopo(CONSOLE, "a Steam Tonk console 180524", 4) + [SELF, w(0.5), clicko(CONSOLE, "One uses the console"), w(8),
                                                           mark("bar", "the bar is read from here (the hop and the click take most of the step)"),
                                                           lua("return trtbar()", "the pet bar's slot names (the spell ids are not readable)"), w(1)]
    chk = [E("go+ 180524 ", "wire", after=m, within=10, mn=1, quote="T1: the console 180524 is created"),
           E("aura+ player 24935 ", "wire", after=m, within=12, mn=1, quote="T1: the trap's Summon RC Tank 24935 roots One (24934 and 24936 are triggered without a visual: never on the wire)"),
           E("seen 15328 ", "wire", after=m, within=14, mn=1, quote="T1: 24934 summons the Steam Tonk 15328"),
           E("aura+ 15328 24937 ", "wire", any_=["spell 24937 by player "], after=m, within=14, mn=1, quote="T2: 24936 has One possess the tonk with 24937 (the aura sits on the tonk)"),
           E("=Cannon;", "lua", after="bar", within=4, mn=1, quote="T2: the bar holds Cannon 24933"),
           E("=Mortar;", "lua", after="bar", within=4, mn=1, quote="T2: the bar holds Mortar 25003"),
           E("=Nitrous Boost;", "lua", after="bar", within=4, mn=1, quote="T2: the bar holds Nitrous Boost 27746"),
           E("=Activate MG Turret;", "lua", any_=["=Flamethrower;", "=Shield Generator;", "=Drop Mine;"], after="bar", within=4, mn=1,
             quote="T2: the bar holds one of the four drawn at random (the draw recorded in the bar line)")]
    steps.append(Step("Console", "Console: One uses a console, a Steam Tonk is summoned and possessed, its bar is read", a, chk, timeout=90))

    m = M()
    a = [A({"walk": 8}, "the tonk is driven 8 yd ahead (its facing at the summon is north, +y), as its driver drives it"), w(0.5),
         A({"walk_to": [-9572.6, 4.8]}, "then a turn and about 6 yd to the side"), w(0.5),
         A({"walk_to": [-9578.6, -3.2]}, "and back to the console's spot, where the Mine step drops its mine"), w(1)]
    chk = [E("reached X", "trt", after=m, within=25, mn=3, quote="T2: the possessed tonk drives as its driver steers it: ahead, a turn aside, back (each leg reached)")]
    steps.append(Step("Drive", "Drive: One drives the possessed tonk ahead, turns aside and comes back to the console", a, chk, timeout=40))

    m = M()
    a = [lua("return trtpet('Cannon')", "the bar's Cannon slot is pressed"), w(4)]
    chk = [E("df pet Cannon=slot", "lua", after=m, within=8, mn=1, quote="T2: the bar's Cannon is pressed"),
           E("24933 by 15328", "wire", after=m, within=8, mn=0,
             quote="T5 (recorded): the tonk casts 24933; it hits only another Steam Tonk in its front cone, so alone it fires 27766 at nothing (SHEET gap)")]
    steps.append(Step("Cannon", "Cannon: the bar's cannon is pressed (no second tonk: the shot has no target)", a, chk, timeout=60))

    m = M()
    a = [lua("return trtpet('Mortar')", "the bar's Mortar slot is pressed"), w(10)]
    chk = [E("df pet Mortar=slot", "lua", after=m, within=4, mn=1, quote="T2: the bar's Mortar is pressed"),
           E("seen 16121 ", "wire", after=m, within=12, mn=1, quote="T6: the Mortar 16121 is summoned in front of the tonk"),
           E("spell 27745 by 16121 ", "wire", after=m, within=12, mn=1, quote="T6: the Mortar casts Explosion 27745 at 1.5 s"),
           E("hp- 16121 0/", "wire", any_=["gone 16121 "], after=m, within=12, mn=1,
             quote="T6: the Mortar leaves at 5 s: 25003's 5 s duration ends the timed summon by its death (the corpse goes later)"),
           F("spell 27745 by 16121 hit on player", "wire", after=m, within=12, quote="T10: the own mortar never hits a player")]
    steps.append(Step("Mortar", "Mortar: the bar's mortar is summoned, fires 27745 and leaves", a, chk, timeout=60))

    m = M()
    a = [PET_PICK, w(1, "the selection reaches the server before the GM fallback's `.cast self` names its caster"),
         lua("return trtpetor('Drop Mine', 25024)", "the bar's Drop Mine when it was drawn; else FALLBACK, a GM act: the tonk casts 25024 itself (`.cast self 25024 triggered`)"),
         w(4, "the mine arms after 3 s"), mark("arm"),
         A({"walk": 5}, "the tonk is driven 5 yd ahead, over and off the mine, as its driver drives it"), w(0.5),
         pick("Tonk Mine"), w(0.5, "the target is read a frame after the pick"),
         A({"face": "target"}, "the driver turns the tonk to the mine, wherever the tonk stood when it dropped it (the mine lands 1.2 yd ahead of it)"),
         A({"walk": 3.8}, "and drives back onto it: the walk ends about on the mine (5 yd driven, the mine 1.2 yd ahead of the drop), and the mine looks for a tonk only when one moves near it"),
         w(4)]
    chk = [E("df pet Drop Mine=", "lua", after=m, within=10, mn=1, quote="T7 (recorded): the bar's Drop Mine slot, or the GM cast when the bar did not draw it"),
           E("spell 25024 by 15328 ", "wire", after=m, within=10, mn=1, quote="T7: the tonk itself drops the mine (the bar's slot, or the GM cast with the tonk selected)"),
           E("seen 15368 ", "wire", after=m, within=12, mn=1, quote="T7: the Mine 15368 is dropped under the tonk"),
           E("spell 25099 by 15368 ", "wire", after="arm", within=12, mn=1, quote="T7: armed after 3 s, it blows (Detonation 25099) on the Steam Tonk within 2 yd"),
           E("gone 15368 ", "wire", after="arm", within=14, mn=1, quote="T7: the mine leaves after it blows"),
           F("spell 25099 by 15368 hit on player", "wire", after=m, within=30, quote="T10: the mine's 25099 never hits a player")]
    steps.append(Step("Mine", "Mine: a mine dropped under the tonk arms and blows on it when the tonk drives back over it", a, chk, timeout=60))

    m = M()
    a = [PET_PICK, w(1, "the selection reaches the server before the GM fallback's `.cast self` names its caster"),
         lua("trtDRY = false return trtmana('a')", "the tonk's mana before"),
         lua("return trtdrain()", "the bar's MG Turret or Flamethrower when drawn; else FALLBACK, a GM act: the tonk casts 25027 itself (`.cast self 25027 triggered`)"),
         until("if UnitMana('pet') == 0 then trtDRY = true return true end return false", every=1, mx=45,
               c="the drain empties the tonk (10 a second against the passive's 10 every 3 s); the empty bar is noted the moment it is seen"),
         lua("return 'df dry=' .. tostring(trtDRY) .. ' ' .. trtmana('b')", "the empty bar seen, and the mana now (the passive refills 10 every 3 s)")]
    chk = [E("df drain ", "lua", after=m, within=8, mn=1, quote="T8 (recorded): the drawn drain slot pressed, or the GM cast"),
           E("aura+ 15328 25026 ", "wire", any_=["aura+ 15328 25027 "], after=m, within=8, mn=1, quote="T8: the drain aura (MG Turret 25026 or Flamethrower 25027) is on the tonk"),
           E("aura- 15328 25026 ", "wire", any_=["aura- 15328 25027 "], after=m, within=60, mn=1, quote="T8: at no mana the drain aura drops"),
           E("df dry=true", "lua", after=m, within=60, mn=1, quote="T8: the drain took the tonk's mana to none")]
    steps.append(Step("Drain", "Drain: the tonk's drain eats its mana and drops at none", a, chk, timeout=90))

    m = M()
    a = [PET_PICK, mark("rel"), say(".unaura 24937", "FALLBACK, a GM act: the possession is ended on the tonk (the lab's way to end it at will; a player waits out its 5 min)"), w(2)]
    chk = [E("spell 27771 by 15328 ", "wire", after="rel", within=6, mn=1, quote="T4: the tonk casts Damaged Tonk 27771 when the possession ends"),
           E("aura+ player 9179 ", "wire", after="rel", within=6, mn=1, quote="T4: One is stunned (9179)"),
           E("aura- player 24935 ", "wire", after="rel", within=6, mn=1, quote="T4: One's 24935 root is removed"),
           E("hp- 15328 0/", "wire", any_=["gone 15328 "], after="rel", within=8, mn=1,
             quote="T3: a tonk without a controller kills itself within 5 s of the release (its 3 s check starts again when the possession ends)")]
    steps.append(Step("Release", "Release: the possession ends: the tonk's 27771, One stunned and free of the root, the tonk dies", a, chk, timeout=60))

    m = M()
    a = hopo(CONSOLE, "the console again", 4) + [SELF, w(0.5),
                                                 lua("return 'df reuse combat=' .. tostring(UnitAffectingCombat('player')) .. ' dead=' .. tostring(UnitIsDeadOrGhost('player')) "
                                                     ".. ' pet=' .. tostring(UnitExists('pet'))", "recorded: One's state before the second use"),
                                                 clicko(CONSOLE, "One uses the console again"), w(8), PET_PICK,
                                                 say(".unaura 24937", "FALLBACK, a GM act: the second tonk is released, so none is left possessed"), w(6)]
    chk = [E("seen 15328 ", "wire", after=m, within=18, mn=1, quote="T4: the console is ready again after the release: a new tonk"),
           E("aura+ 15328 24937 ", "wire", any_=["spell 24937 by player "], after=m, within=18, mn=1, quote="T4: and One possesses it")]
    steps.append(Step("Reuse", "Reuse: the console works again after the release", a, chk, timeout=90))

    setup = setup_step(4, 144028, "Melnan in Ironforge")
    hdr = ["LEAD FACTION: Alliance content (Elwynn), so One.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler, frozen by `.event disable 4` while one drives event 4 (a write to "
           "game_event.disabled). Alone on its world: the events are world-wide and the freeze stops the scheduler for every player. The tonks, the "
           "mortar and the mine are temporary summons; both tonks are released by the card.",
           "THE STEPS: Console, Drive, Cannon, Mortar, Mine, Drain, Release, Reuse. KNOWN FAILS: none: the rows give the tonk trio's events.",
           "SHEET POINTS NOT FOLLOWED: T5's 27766 is recorded only (24933 hits only a second Steam Tonk in front; one lead has one tonk); the mine and "
           "the drain are cast by the tonk through a GM fallback when the bar did not draw them (the draw is random; the draw itself is read in T2); "
           "the release is a GM `.unaura` on the tonk."]
    return Card("df-tonk", "Elwynn", "One", "Darkmoon Faire: the Steam Tonks", [setup] + steps + [restore_step("the faire is stopped")], 670, hdr,
                {}, ["T1", "T2", "T3", "T4", "T6", "T7", "T8", "T10"])


# ==== df-jubjub
MORJA = 56324


def jubjub_card():
    M = Marks()
    steps = []
    m = M()
    a = hopc(MORJA, "Morja 14871") + [pick("Morja", every=0.5, mx=16), clickc(MORJA, "Morja's gossip, if she has any", cont=True)] + \
        read_gossip("b", "I'm so happy that Jubjub returned") + [lua("return trtclose()"),
        # his despawn after a turn-in leaves a 300 s respawn: a run that follows another one waits for him
        until("if UnitName('target') ~= 'Jubjub' then TargetByName('Jubjub', true) return false end return true", every=5, mx=70, c="Jubjub is at his spot again (300 s after a past run took him)")]
    chk = [E("df gxb text=no", "lua", after=m, within=10, mn=1, quote="J3: Morja's text 7401 is absent before the mug")]
    steps.append(Step("Before", "Before: Morja does not say the 7401 text", a, chk, timeout=420))

    m = M()
    a = [SELF, w(0.5), say(".additem 11325 2", "FALLBACK, a GM act: two Dark Iron Ale Mugs (one for the cast, one for the quest)"), w(1.5), pick("Morja", every=0.5, mx=16),
         lua(GROUND_USE + " return 'df ground defined'", "the ground-cast use helper"), lua("return trtuseg(11325)", "One uses the mug (a ground cast, 14814): the cursor waits for a point"), w(0.5),
         A({"ground_click": "feet"}, "One clicks the ground at her feet, beside Morja (the hop put her on Morja's spot)"), w(0.5),
         lua("if SpellIsTargeting() then return 'df mugclr=no' end return 'df mugclr=yes'", "the cursor is answered"),
         # Jubjub walks at once on Morja's cast and reaches her about 8 s later: the step holds until he is there
         wait_for("wire", "move 14867", 20, after=m), wait_for("chat", "I missed you!", 30, after=m)]
    chk = [E("df use11325=yes", "lua", after=m, within=10, mn=1, quote="J1: the mug is in the bags and used"),
           E("ground11325=yes", "lua", after=m, within=10, mn=1, quote="J1: the mug's 14814 is a ground cast: the cursor waits for a point"),
           E("ground_click spell=14814 ", "trt", after=m, within=10, mn=1, quote="J1: One clicks the ground at her feet and the point is bound for 14814 (no lift, so the mug stands on the ground beside Morja)"),
           E("df mugclr=yes", "lua", after=m, within=10, mn=1, quote="J1: the targeting is answered and cleared"),
           # the trap's 14813 is a triggered cast with no visual, which the server never sends to the client (Spell.cpp
           # IsNeedSendToClient): the mug on the ground is seen, its hit on Morja is read from her answer, 23845
           E("go+ 165578 ", "wire", after=m, within=10, mn=1, quote="J1: the mug stands on the ground beside Morja (the trap 165578 One placed)"),
           E("spell 23845 by 14871", "wire", any_=["start 23845 by 14871"], after=m, within=12, mn=1, quote="J1: Morja casts Attract Jubjub 23845"),
           E("move 14867 ", "wire", after=m, within=20, mn=1, quote="J2: Jubjub walks to Morja"),
           E("I missed you!", "chat", after=m, within=30, mn=1, quote="J2: Morja says text 10170")]
    steps.append(Step("Mug", "Mug: the mug on Morja makes her cast Attract Jubjub, and Jubjub walks to her", a, chk, timeout=60))

    m = M()
    a = [lua("return trtmark()", "the 120 s of the flag count from here: Jubjub has reached Morja (EventAI 1486701 sets her quest-giver flag at his arrival, generic_scripts 10002 clears it 120 s later)"),
         w(1), pick("Morja", every=0.5, mx=16), clickc(MORJA, "Morja's gossip and quest")] + \
        read_gossip("j", "I'm so happy that Jubjub returned") + [lua("local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do if string.find(tostring(a[i]), 'Spawn of Jubjub', 1, true) then return 'df offj=ready' end end "
             "local b = { GetGossipAvailableQuests() } for i = 1, table.getn(b), 2 do if string.find(tostring(b[i]), 'Spawn of Jubjub', 1, true) then return 'df offj=new' end end return 'df offj=none'",
             "Morja's quest in her gossip: 7946 asks only for a mug, so with the second mug in the bags she offers it ready to turn in, with no accept")]
    chk = [E("df gxj text=yes", "lua", after=m, within=60, mn=1, quote="J3: Morja's text 7401 shows while she offers the quest"),
           E("df offj=ready", "lua", after=m, within=60, mn=1, quote="J2: Morja offers 7946 Spawn of Jubjub, ready to turn in with the second mug in the bags")]
    steps.append(Step("Jubjub", "Jubjub: at his arrival Morja offers the quest", a, chk, timeout=140))

    m = M()
    a = [pick("Morja", every=0.5, mx=16), clickc(MORJA, "Morja's quest"), w(1.5)] + quest_turn("Spawn of Jubjub", "e") + [lua("return trthas(19462)", "the egg in the bags"), w(1),
         lua("return trtuse(19462)", "One tries to hatch the egg at once"), w(3),
         lua("return 'df kept ' .. trtcount(19462) .. ' hatched ' .. trtcount(19450)", "the egg is still unhatched")]
    chk = [E("df has19462=1", "lua", after=m, within=20, mn=1, quote="J4: the Unhatched Jubling Egg 19462 is the reward"),
           E("df kept 1 hatched 0", "lua", after=m, within=30, mn=1,
             quote="J4: the reward's Jubling Cooldown 23852 (no aura, no visual: not on the wire) put the egg's Hatch Egg 23851 on its 7-day cooldown, so it does not hatch now")]
    steps.append(Step("Egg", "Egg: 7946 is turned in, the egg is given and cannot be hatched yet", a, chk, timeout=90))

    m = M()
    a = [until("return trtsince(125)", every=5, mx=40, c="125 s after Jubjub's arrival: the quest-giver flag is gone"), pick("Morja", every=0.5, mx=16),
         clickc(MORJA, "Morja's gossip, if she has any", cont=True)] + read_gossip("z", "I'm so happy that Jubjub returned") + [lua("return trtclose()")]
    chk = [E("df gxz text=no", "lua", after=m, within=60, mn=1, quote="J2, J3: 120 s after Jubjub's arrival, Morja no longer offers the quest and the 7401 text is gone")]
    steps.append(Step("Flag gone", "Flag gone: 120 s after Jubjub's arrival Morja is no quest giver", a, chk, timeout=180))

    clear = [say(".additem 19462 -1", "FALLBACK: the unique egg of a past run is taken, so the reward fits in the bags"), w(1),
             say(".additem 19450 -1", "FALLBACK: a hatched egg of a past run is taken"), w(1)]
    setup = setup_step(4, 144028, "Melnan in Ironforge", extra=qremove(7946) + clear)
    hdr = ["LEAD FACTION: Alliance content (Elwynn), so One.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler, frozen by `.event disable 4` while one drives event 4 (a write to "
           "game_event.disabled). Alone on its world: the events are world-wide and the freeze stops the scheduler for every player. One's quest 7946 "
           "is cleared by `.quest remove` and the egg taken in the Setup; the Restore takes the egg again.",
           "THE STEPS: Before, Mug, Jubjub, Egg, Flag gone. The longest wait is the 120 s of the flag (measured from Jubjub's arrival, the `I missed you!` line).",
           "RELEASE: trt-0.2.1-f0595f5cd-b377f6e19b or later (the `ground_click` action); an older trt refuses the card."]
    return Card("df-jubjub", "Elwynn", "One", "Darkmoon Faire: Morja and Jubjub", [setup] + steps + [restore_step("the faire is stopped", clear)], 420, hdr, {},
                ["J1", "J2", "J3", "J4"])


# ==== df-week
def week_card():
    M = Marks()
    a = [mark("s0"), say(".gm on"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible"), w(0.5),
         lua(DF_LUA, "the card's Lua: the `.event <id>` reply record, the week, the keeper"), lua("return trtwatch()", "the `.event <id>` reply record is armed"), SELF, w(0.5),
         say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)] + HEAL + \
        [say(".variable 30970 1", "FALLBACK, setup: a hold left behind by a site card on a rows world is cleared (the faire is the schedule again)"), w(1.5),
         lua("return trtmark()"), until("return (not trtHEAL) or trtsince(130)", every=5, mx=30, c="after a heal the scheduler needs one pass to put the week's event back"),
         mark("ai", "the lab proof is the mark alone: the card has no knob creature (`lab = false`)")] + GM_OFF
    chk = [E("Event 4 is already enabled!", "chat", after="s0", within=40, mn=0, quote="recorded: a clean world (a freeze left behind answers `Event 4 is enabled!` and is undone)"),
           FERR("s0", "a console error while the Setup plays")]
    steps0 = Step("Setup", "Setup: god mode, a freeze left behind undone, then a player; no event is touched", a, chk, control=True, timeout=240, ferr=False)

    m = M()
    a = [lua("return trtwk()", "recorded: the week, the expected event (even week Horde 5, odd Alliance 4, Wednesday 24 / 23)")]
    ra, rc = reads("w", None, judge=False)
    a += ra + [lua("return trtone()", "the claim: exactly the week's event is active"), w(1)]
    chk = rc + [E("df week=", "lua", after=m, within=40, mn=1, quote="G2 (recorded): the week from the client's calendar"),
                E("df one ok", "lua", after=m, within=40, mn=1, quote="G2: exactly the week's event is active, the other three are not"),
                F("Driven by: window/schedule; hardcoded 1", "chat", after="w4", before="w4e", quote="W1: a scheduler drives event 4 (a world with neither the module nor the rows says `window/schedule; hardcoded 1`; a rows world says `hardcoded 0`)"),
                E("Driven by: ", "chat", after="w4", before="w4e", mn=0, quote="W1 (recorded): its driver: `<core>` while the scheduler is the core's, the module's name after the move")]
    st1 = Step("Week", "Week: exactly the week's event is active, a scheduler drives the faire", a, chk, timeout=90)

    m = M()
    a = [lua("SendChatMessage('.event stop ' .. trtEXP, 'SAY') trtEA[trtEXP] = false trtmark() return 'df stopped'", "FALLBACK, a GM act: the week's event is stopped by hand"),
         until("return trtpoll(trtEXP, true)", every=5, mx=120, c="the event is read every 5 s until the scheduler's pass starts it again (at most 10 min: the pass is the first other event's boundary)"),
         lua("return trtdt('back ' .. (trtEA[trtEXP] and 'ok' or 'no'))", "recorded: the seconds from the stop (G6)"), w(1)]
    chk = [E("df back ok", "lua", after=m, within=700, mn=1, quote="G3, G7: after `.event stop` the week's event is active again within one pass"),
           E("df back ", "lua", after=m, within=700, mn=1, quote="G6 (recorded): the pass time from the stop")]
    st2 = Step("Stop kept", "Stop kept: a stopped week event is back within one pass", a, chk, timeout=760)

    m = M()
    a = [lua("trtOTH = (trtEXP == 4) and 5 or 4 SendChatMessage('.event start ' .. trtOTH, 'SAY') trtEA[trtOTH] = true trtmark() return 'df started other=' .. trtOTH",
             "FALLBACK, a GM act: another of the four is started by hand"),
         until("return trtpoll(trtOTH, false)", every=5, mx=120, c="the event is read every 5 s until the scheduler's pass stops it"),
         lua("return trtdt('gone ' .. (trtEA[trtOTH] and 'no' or 'ok'))", "recorded: the seconds from the start (G6)"), w(1)]
    chk = [E("df gone ok", "lua", after=m, within=700, mn=1, quote="G3, G7: a started other event is gone within one pass"),
           E("df gone ", "lua", after=m, within=700, mn=1, quote="G6 (recorded): the pass time from the start")]
    st3 = Step("Start gone", "Start gone: another event started by hand is stopped within one pass", a, chk, timeout=760)
    steps = [st1, st2, st3]

    a = [mark("z"), lua("return trtfix(trtEXP)", "FALLBACK, restore: the week's event is on and the others are off, as the scheduler keeps it (the card never freezes it)"), w(3.5)]
    ra, rc = reads("r", None, judge=False)
    a += ra + [lua("return trtone()", "the state is read back"), w(1)]
    rc += [E("df one ok", "lua", after="z", within=40, mn=1, quote="the restore: exactly the week's event is active"), FERR("z", "a console error while the restore plays")]
    restore = Step("Restore", "Restore: the week's event is on, the other three off", a, rc, control=True, timeout=120, ferr=False)
    hdr = ["LEAD FACTION: no faction content (events only), so One.",
           "STATE IT HOLDS: game_event 4, 5, 23, 24 and the faire's scheduler, which must be running: the Setup undoes a freeze a broken site card left "
           "behind (`.event enable 4`). Alone on its world: the events are world-wide, and a site card's freeze would stop the very scheduler this card "
           "measures. The same world config as the site cards: no knob.",
           "LONGEST RUN: up to 10 min per scheduler wait (open check 6.1: the pass cadence is the first other event's boundary). WHAT THE RESTORE "
           "UNDOES: the week's event is on, the other three are off.",
           "THE STEPS: Week, Stop kept, Start gone. KNOWN FAILS: none: the scheduler is the module's, the core's or the rows'. "
           "A hold left behind by a site card on a rows world is cleared in the Setup.",
           "SHEET POINTS NOT FOLLOWED: the week is computed on the client's clock and calendar (the host's time zone is open check 6.1); W1 is the "
           "`Driven by:` line of `.event 4`, not the module's loader line."]
    return Card("df-week", "_events", "One", "Darkmoon Faire: the week's faire, kept by the scheduler", [steps0] + steps + [restore], 1250, hdr,
                {}, ["W1", "G2", "G3", "G6", "G7"], week=True)


# ==== rendering
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Darkmoon-Faire/df_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Darkmoon-Faire/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1, the world with the faire's scripts. Rows run: i3. Those are defaults: the card runs on any C++ / rows lab world, Linux or Windows (w2 / w1 included), ALONE on the world (`.event start` is world-wide).")
    L.append("# Plays like a player: %s walks to the NPCs by a hop, clicks, talks, takes and turns in quests; GM only for the hops, the events and the reads. Every other GM line is a FALLBACK, marked where it stands." % c.lead)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = "no fight: nothing is killed"')
    L.append("setup_reason = %s" % jstr("the faire's events are started and stopped by hand, the units are reached by a hop"))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-event-darkmoon-faire"')
    L.append("exclusive_world = true")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "df"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Darkmoon-Faire"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Darkmoon-Faire"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-darkmoon-faire/", "core:src/game/HardcodedEvents.cpp", "core:src/game/GameEventMgr.cpp", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = [%s]" % jstr(c.lead))
    L.append("group = false")
    L.append("")
    for st in finish(c.steps[0], c.steps[1:]):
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


def main():
    CARDS.extend([week_card(), elwynn_card(), sayge_card(), tonk_card(), jubjub_card(), mulgore_card()])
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
