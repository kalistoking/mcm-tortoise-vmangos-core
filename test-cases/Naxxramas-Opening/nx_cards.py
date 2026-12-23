import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Naxxramas-Opening/nx_cards.py"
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True, ferr_before=None, bridge=False):
        self.name = name
        self.bridge = bridge
        self.ferr = ferr
        self.ferr_before = ferr_before
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout

# ==== the floor table: every literal teleport takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "nx_floor.tsv"), "test-cases/Naxxramas-Opening/nx_cards.py", check=CHECK_ONLY)

# ==== the module's names and places (SHEET 1.1, 1.2)
SHARD, DSHARD, ENG, DOOM = 16136, 16172, 16230, 16143
GHOUL, SOLD, SHOCK = 16141, 16298, 16299
TROOP, SPIRIT, APPAR = 16438, 16437, 16423
GIVER_A, GIVER_H = 16395, 16384
N_SHARD, N_DSHARD, N_ENG, N_DOOM = "Necrotic Shard", "Damaged Necrotic Shard", "Cultist Engineer", "Shadow of Doom"
N_GHOUL, N_SOLD, N_SHOCK = "Ghoul Berserker", "Spectral Soldier", "Skeletal Shocktrooper"
N_TROOP, N_SPIRIT, N_APPAR = "Skeletal Trooper", "Spectral Spirit", "Spectral Apparition"
N_PAL, N_EMIS, N_INIT, N_MESS = "Argent Dawn Paladin", "Argent Emissary", "Argent Dawn Initiate", "Argent Messenger"
SOLDIERS = [GHOUL, SOLD, SHOCK]
MISS_WORDS = ["Miss", "Resist", "Dodge", "Parry", "Block", "Evade", "Immune", "Deflect", "Absorb", "Reflect"]  # wire.rs miss_word
CPP_WORLDS = ["i1", "i2", "w2", "local"]  # a C++ world: the module on
ROWS_WORLDS = ["i3", "w1"]  # a rows world: the module off
MODE_CPP, MODE_ROWS = "Mode C++", "Mode rows"
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]

CAMP = (0, -11023.10, -2783.82, 4.45)       # SHEET 1.2: the Blasted Lands west necropolis' shard point
CAMP_E = (0, -11023.10, -2791.82, 4.45)     # 8 yd east of it (east is -y): the GM stands off the circle
CAMP2 = (0, -11209.70, -2996.59, 3.60)      # the next core shard point, 283 yd from the first (no circle within 50 yd)
CAMP2_W = (0, -11209.70, -2916.59, 18.50)    # 80 yd west of it (west is +y), 81.4 yd in 3D: out of its soldiers' reach, inside the zap's 100 yd
TROOP_AT = (1, 1297.80, -4428.09, 26.77)    # outside Orgrimmar's gate (SHEET 1.2)
APPAR_AT = (1, 1371.48, -4423.58, 29.92)


def go(p, what):
    return FLOOR.go(p[0], p[1], p[2], p[3], what)


GM_OFF = [say(".gm off", "the lead is a player from here on: the picks, the clicks and the walks are a player's (a GM sees what a player does not)"), w(1),
          say(".gm visible on", "the lead is visible first: a unit sees, pulls and touches him as it does any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.list auras`, `.unaura` and `.gps` take the server's selection, the lead")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def pick_any(a_, b_=None, every=0.5, mx=16):
    """Select the first of two names that is alive, as a player; one tick per pick, so the server has the selection before a command."""
    b2 = "nil" if b_ is None else "'%s'" % esc(b_)
    return [until("return trtpk('%s', %s)" % (esc(a_), b2), every=every, mx=mx, c="the pick: %s%s, alive" % (a_, (" or " + b_) if b_ else "")), w(0.5)]


def pick_shard():
    return pick_any(N_SHARD, N_DSHARD)


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'nx ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit: the entry line and the health line; the reply waited for by an `until` (20 s)."""
    return [lua("trtHc = nil trtHx = nil trtEnt = nil return 'nx %s armed'" % tag), mark(tag), say(".npc info", c),
            until("return trtHc ~= nil", every=0.25, mx=80, c="the `.npc info` health line, up to 20 s"), w(0.5), mark(tag + "e")]


def auras_of_target(tag, what):
    """`.list auras` on the selected unit (no self-pick): marks `tag` .. `tag`e."""
    return [mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def auras_of_one(tag, what):
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def aura_premise(tag, who):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on %s answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged" % who)


def swing_off(mk_):
    """A `.damage` push starts the lead's swing on the server: 0.4 s later the swing is stopped again, before his first swing lands."""
    return [w(0.4), lua("if trtSwing then AttackTarget() return 'nx %s sw stop' end return 'nx %s sw none'" % (mk_, mk_),
                        "the push started the lead's swing on the server; it goes off again before his first swing lands")]


def near_click(name, click_c, alt=None, guid=None):
    """The player's way to a click on a unit: selected, followed into the client's 9.9 yd and on for 2 s more, then the click by
    name. A unit that may change its entry (`alt` = its other name) is clicked by its spawn's guid, which both entries keep."""
    b2 = "" if alt is None else ", '%s'" % esc(alt)
    return (pick_unit(name) if alt is None else pick_any(name, alt)) + [
        lua("trtNc = 0 return 'nx near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s'%s)" % (esc(name), b2), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of it for five ticks in a row, at most 40 s" % (name, (" or " + alt) if alt else "")),
        A({"click": guid if guid is not None else name}, click_c), w(1.5)]


def gread(tag, what, wait=1.0):
    """The gossip frame as the lead sees it, two lines: `nx opt<tag> n=<options> [<option>|...]` and `nx txt<tag> text=<page>`."""
    return [mark(tag), lua("return trtopt('%s')" % tag, what), lua("return trttxt('%s')" % tag, "the page text of the same frame"), w(wait), mark(tag + "e")]


def gsel(sub, what, wait=1.5):
    return [lua("return trtsel('%s')" % sub, what), w(wait)]


def wire(am, anchor, text, plus, hi, quote, mn=1, mx=None, per_unit=False, any_=None):
    return E(text, "wire", anchor=anchor, after=am, plus=plus, within=round(hi - plus, 2), mn=mn, mx=mx, per_unit=per_unit, any_=any_, quote=quote)


def on_player(sid, entry):
    """A spell launch on the lead whatever its result: the wire says the miss word in place of `hit`."""
    return "spell %d by %d hit on player" % (sid, entry), ["spell %d by %d %s on player" % (sid, entry, wd) for wd in MISS_WORDS]


def gone_soldiers(am, within, quote, mn=30):
    return E("gone %d" % SOLDIERS[0], "wire", any_=["gone %d" % e for e in SOLDIERS[1:]], per_unit=True, after=am, within=within, mn=mn, quote=quote)


def near_read(tag, radius, ids, what):
    """`.npc near <radius>` from where the lead stands, counted per entry by the record: marks `tag` .. `tag`e, the line
    `nx nr<tag> e<id>=<n> ... kinds=<k> sum=<s> end`."""
    ids_l = ", ".join(str(i) for i in ids)
    return [lua("trtNr = {} return 'nx nr armed'", "the `.npc near` count starts afresh"), mark(tag),
            say(".npc near %d" % radius, "FALLBACK, a GM read: %s (every creature within %d yd of the lead, one line each)" % (what, radius)), w(2.5),
            lua("return trtnr('%s', { %s })" % (tag, ids_l), "the count per entry"), w(0.5), mark(tag + "e")]


def event_read(tag, ev):
    return [mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: the event as the server holds it"), w(1.5), mark(tag + "e")]


def aiinfo_class_steps(cls, who):
    """W2 as two steps, each expect-failed on the other mode's worlds: the C++ class, or the EventAI of the rows.
    The reply prints the class as the compiler's `typeid` names it: GCC (the Linux worlds) mangled, `AIName:  -  (N19mod_event_naxxramas18npc_necrotic_shardE)
    ScriptName: npc_necrotic_shard`, MSVC (the Windows w2 / local) spelled out, `AIName: EventAI (struct mod_event_naxxramas::npc_necrotic_shard)
    ScriptName: npc_necrotic_shard` (w2-20261123-040509). So the class is matched with the character before it and the `) ScriptName` after it,
    in all three shapes; a bare class spelled like its script name (the shard's `npc_necrotic_shard`) would otherwise match the ScriptName the
    rows world keeps."""
    pat, alts = cls + "E) ScriptName", ["::" + cls + ") ScriptName", " " + cls + ") ScriptName"]
    cpp = Step(MODE_CPP, "Mode C++: on a C++ world %s runs the module's script (W2)" % who, [],
               [E(pat, "chat", any_=alts, after="ai", before="aie", mn=1,
                  quote="W2: %s answers `.npc aiinfo` with the script's class %s (GetAI, `en:` the registration): the C++ world i1 / i2 / w2 / local; on the rows worlds i3 / w1 this step is the expected red" % (who, cls))], ferr=False)
    rows = Step(MODE_ROWS, "Mode rows: on a rows world %s runs the EventAI rows (W2)" % who, [],
                [E("CreatureEventAI", "chat", after="ai", before="aie", mn=1,
                   quote="W2: %s answers `.npc aiinfo` with CreatureEventAI (the module not loaded, the rows' `ai_name` EventAI of the nc-rows package): the rows world i3 / w1; on the C++ worlds this step is the expected red" % who),
                 F(pat, "chat", any_=alts, after="ai", before="aie", quote="W2: and not with the script's class %s (the module loaded, so the rows are never read)" % cls)], ferr=False)
    return [cpp, rows]


def expect_fail_for(steps):
    """The mode steps by world: Mode rows on the C++ worlds, Mode C++ on the rows worlds. A behaviour step is never
    expect-failed for one mode: a rows run is red where the rows are not built yet (D1 / D5 / D6 / D7), and that red is
    the finding. The one exception is a bridge step (`bridge=True`): a clause that no world can hold until the core
    changes, the same on both modes; it is expect-failed on every world, and a pass stays green."""
    bridged = [st.name for st in steps if getattr(st, "bridge", False)]
    ef = {w_: [MODE_ROWS] + bridged for w_ in CPP_WORLDS}
    ef.update({w_: [MODE_CPP] + bridged for w_ in ROWS_WORLDS})
    return ef


SOUL_REV = "Soul Revival"


def soul_revival_step():
    """S11's aura on the lead, read at the end of the Kill (`ka`..`kae`); its own step, so the bridge names this clause alone."""
    return Step(SOUL_REV, "Soul Revival: 28681 is on the lead after the shard's death, read at the end of the Kill (S11; expect-failed on every world until the core can aim it at a player)", [],
                [aura_premise("ka", "the lead"),
                 E("id: 28681 ", "chat", after="ka", before="kae", mn=1,
                   quote="S11: Soul Revival 28681 is on the lead (`.list auras`). Core gap of SHEET 8.2 item 11 (D16), the core need NX-SOULREV: 28681's area 22 / 7 with positive effects picks only units that `spell_script_target` names, and that table names creatures only, so every cast logs `no targets` on both modes alike (the C++ JustDied `en:317`, the rows' death script 5503611). Expect-failed on every world as the bridge until the core lands it; a pass stays green")],
                ferr=False, bridge=True)


# ==== the card's Lua: the record (chat, say, swing, combat clock), the gossip, the bag scan, the picks
LUA_NX = (
    "trtNi = nil trtAi = nil trtHc = nil trtHx = nil trtEnt = nil trtSwing = nil trtEA = {} trtV14 = nil trtSY = nil trtSYs = nil trtR = nil trtD = nil trtA = nil trtArm = false "
    "trtB0 = nil trtP1 = nil trtPt = nil trtHt = nil trtN = 0 trtNc = 0 trtKs = 0 trtT = nil trtNr = {} "
    # the record: the system lines (npc info, aiinfo, the exact health, `.event N`, `.variable 14`), the Shadow's say, the swing, the combat clock
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
    "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "local _, _, en = string.find(m, 'Entry: (%d+)') if en then trtEnt = tonumber(en) end "
    # anchored on `Health`: the `Mana (base) ... (max) ... (current)` line right after it would overwrite the read
    "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) trtHt = GetTime() end "
    # `.npc near <r>`: one `Creature: GuidLow ..., entry <e>, name ...` line per creature in range, counted per entry
    "if string.find(m, 'Creature: GuidLow', 1, true) then local _, _, ne = string.find(m, ', entry (%d+), name') if ne then ne = tonumber(ne) trtNr[ne] = (trtNr[ne] or 0) + 1 end end "
    "local _, _, ev = string.find(m, 'Event (%d+): ') if ev then trtEA[tonumber(ev)] = (string.find(m, '[active]', 1, true) ~= nil) end "
    "local _, _, v = string.find(m, 'Variable 14 value is (%d+)') if v then trtV14 = tonumber(v) end "
    # a variable never saved reads 0 in the core (GetSavedVariable's default), so the module's count is 0 then
    "if string.find(m, 'Not found variable 14', 1, true) then trtV14 = 0 end "
    "else local lm = string.lower(m) if (string.find(lm, 'dark master has noticed your trifling', 1, true) or string.find(lm, 'smallest mote', 1, true)) and not trtSY then "
    "trtSY = GetTime() trtSYs = tostring(arg2) end end end end) end return 'nx watch' end "
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # the pick: one tick selects (the server has the selection by the next), the next tick says yes; a name alive
    "function trtpk(a, b) local u = UnitName('target') if u and (u == a or u == b) and UnitHealth('target') > 0 then return true end "
    "TargetByName(a, true) if b and UnitName('target') ~= a then TargetByName(b, true) end return false end "
    # the kill loop: pick by name one tick, act the next, one idle tick after; a living one gets `.die` (counted), a corpse
    # of that name gets `.npc delete` (a temporary summon is unsummoned): TargetByName takes the nearest of the name,
    # corpses included, so a corpse left in place would be picked again and again
    "function trtkill(nm, n) if trtN >= n then return true end if trtKs < 0 then trtKs = 0 return false end if trtKs == 1 then trtKs = -1 "
    "if UnitExists('target') and UnitName('target') == nm then if UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtN = trtN + 1 return trtN >= n end "
    "SendChatMessage('.npc delete', 'SAY') end return false end "
    "TargetByName(nm, true) trtKs = 1 return false end "
    # the `.npc near` count: `nx nr<t> e<id>=<n> ... kinds=<ids seen> sum=<all> end`
    "function trtnr(t, ids) local s, k, o = 0, 0, '' for _, id in ipairs(ids) do local n = trtNr[id] or 0 s = s + n if n > 0 then k = k + 1 end "
    "o = o .. ' e' .. id .. '=' .. n end return 'nx nr' .. t .. o .. ' kinds=' .. k .. ' sum=' .. s .. ' end' end "
    # the follow into reach for a click
    # (a second name `b`: a unit that may have changed its entry and so its name, the Initiate turned Paladin)
    "function trtfd(n, r, b) local u = UnitName('target') if u ~= n and (not b or u ~= b) then TargetByName(n, true) if b and UnitName('target') ~= n then TargetByName(b, true) end return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    "function trtnear(n, nm, b) if trtfd(nm, 3, b) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # the heal-back poll: `.npc info` on the selected shard every tick until its entry is 16136 again
    "function trtpoll() if trtEnt == 16136 then return true end trtEnt = nil SendChatMessage('.npc info', 'SAY') return false end "
    # the bag scan (benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the gossip as One sees it: `nx opt<t> n=<options> [<first>|<second>|]`; no frame is n=0 (GetGossipOptions gives two
    # values per option); the page apart, `nx txt<t> text=<the page>`: one line of seven long options and a page is cut
    # short in the record
    "function trtopt(t) local n = 0 local s = '' if GossipFrame and GossipFrame:IsShown() then local a = { GetGossipOptions() } n = table.getn(a) / 2 "
    "for i = 1, table.getn(a), 2 do s = s .. tostring(a[i]) .. '|' end end return 'nx opt' .. t .. ' n=' .. n .. ' [' .. s .. ']' end "
    "function trttxt(t) local tx = '' if GetGossipText then tx = tostring(GetGossipText()) end return 'nx txt' .. t .. ' text=' .. tx end "
    "function trtsel(sub) if not (GossipFrame and GossipFrame:IsShown()) then return 'nx sel=noframe ' .. sub end local a = { GetGossipOptions() } "
    "for i = 1, table.getn(a), 2 do if string.find(tostring(a[i]), sub, 1, true) then SelectGossipOption((i + 1) / 2) return 'nx sel=ok ' .. sub end end return 'nx sel=none ' .. sub end "
    "return 'nx helpers'")


def setup_lua():
    return [lua(LUA_NX, "the card's Lua: the record of the system lines, the Shadow's say, the swing and the combat clock; the pick, the kill loop, the follow, the bag scan and the gossip reads"),
            lua("return trtwatch()", "the record is armed")]


# ==== the camp: the shared acts of nx-camp, nx-doom and nx-adds
def camp_setup_acts():
    return [mark("s0"), say(".gm on"), w(1)] + setup_lua() + [SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on in every camp card (a hit stops at 1 hp)"), w(1),
            say(go(CAMP, "the camp's spot: the Blasted Lands west necropolis' shard point (SHEET 1.2)"), "FALLBACK, setup: the hop to the camp's spot (no game_tele names it)"), w(4),
            say(".gobject tmpadd 181227 900", "FALLBACK, setup: the circle of summoning the engineers appear at (a temporary spawn, 900 s)"), w(1.5),
            say(go(CAMP_E, "the stand 8 yd east of the circle"), "FALLBACK, setup: the GM stands off the circle"), w(3)]


def summon_shard_acts(settle=3.5):
    return [lua("trtN = 0 trtKs = 0 return 'nx kill armed'"), mark("sm"), say(".npc summon 16136", "FALLBACK, setup: a Necrotic Shard at the GM; its constructor brings the 30 soldiers (S1)"), w(settle), mark("sme")]


def damage_acts(tag, d_mark="d"):
    """The two pushes (S7): 3356 leaves the shard at 1 hp, the second is lethal and is turned into 0. The first push starts
    the lead's swing on the server and that swing can land in the same tick, before `swing_off`: then it is the lethal hit,
    1.4 s before the second push. So `d` and the clock trtD sit right before the first push, and every window from `d`
    holds both pushes."""
    return (pick_shard() + [lua("trtD = GetTime() return 'nx d clock'", "the heal-back's clock starts at the pushes"), mark(d_mark),
                            say(".damage 3356", "FALLBACK, S7: a push to 1 hp (the damage is on the shard alone, never an area); the swing it starts may be the lethal hit")] + swing_off(tag + "1") +
            [w(1), say(".damage 100", "FALLBACK, S7: the lethal push (the module turns it into 0 and swaps the shard)")] + swing_off(tag + "2") + [w(2.5)])


def damage_checks(d_mark="d"):
    return [E("seen %d hp" % ENG, "wire", after=d_mark, within=3.5, mn=4, mx=4, per_unit=True,
              quote="S7: four Cultist Engineers 16230 are seen in d..d+3.5, d = right before the push to 1 hp, the lethal hit 0-1.5 s later (the first push's swing or the second push) (`en:330-355`: four engineers 7 yd around the circle; their 10 yd place is read in the lab from the wire's positions, a substring clause cannot say a distance)")]


def tagged(step, sfx, names=("p", "ga", "gae", "k", "ke", "p19", "pc", "pce")):
    """A step's own mark names: the marks of a card are global, so the three soldiers' steps carry a suffix."""
    for i, (d, cm) in enumerate(step.actions):
        d = dict(d)
        if d.get("mark") in names:
            d["mark"] = d["mark"] + sfx
        step.actions[i] = (d, cm)
    for d in step.checks:
        for key in ("after", "before"):
            if d.get(key) in names:
                d[key] = d[key] + sfx
    return step


# X2's rate: the rise per second between two `.npc info` reads, each timed at its reply (trtHt); the 1 s heal ticks of four
# engineers make a 10 s span exact to 6 a second, so the band is the SHEET's 50-70
RISE = ("local dt = (trtHt or 0) - (trtPt or 0) local r = 0 if dt > 0 then r = ((trtHc or 0) - (trtP1 or 0)) / dt end trtP1 = trtHc trtPt = trtHt "
        "return 'nx %s ' .. ((r >= 50 and r <= 70) and 'ok' or 'bad') .. ' r=' .. string.format('%%.1f', r) .. ' dt=' .. string.format('%%.1f', dt) .. ' end'")


# ==== nx-camp
def card_camp():
    setup = Step("Setup", "Setup: god mode, the hop to the camp's spot, the circle, the stand 8 yd east, the record armed", camp_setup_acts() + [mark("su")],
                 [FERR("s0", "a console error while the Setup plays")], control=True, timeout=120)
    camp = Step("Camp", "Camp: a shard is summoned, its 30 soldiers come, the AI class is read (S1, W2)",
                summon_shard_acts(1.0) + near_read("n1", 35, SOLDIERS, "S1, the soldiers within 35 yd of the shard (the shard stands at the lead's feet)") + [w(0.5)] +
                pick_shard() + aiinfo_read("the summoned Necrotic Shard") + npcinfo("ni0", "FALLBACK, a GM read: the shard's entry and health"),
                [E("Entry: %d" % SHARD, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is the Necrotic Shard 16136 (`.npc info`)"),
                 E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the Mode steps)"),
                 E("seen %d hp" % SOLDIERS[0], "wire", any_=["seen %d hp" % e for e in SOLDIERS[1:]], per_unit=True, after="sm", within=3.5, mn=30, mx=30,
                   quote="S1: within 3 s of the summon thirty soldiers (Ghoul Berserker 16141, Spectral Soldier 16298, Skeletal Shocktrooper 16299) are seen (`en:264-283`: 30, a random pair of the three entries, 10-30 yd out)"),
                 E(" kinds=2 sum=30 end", "lua", after="n1", before="n1e", mn=1,
                   quote="S1: `.npc near 35` at sm+1, the lead at the shard's spot, lists thirty soldiers, all of exactly two of the three entries (`en:264-283`: the random pair, 10-30 yd out; read 1 s after the summon, before the wander of 20 yd carries one far)")])
    dmg = Step("Damage", "Damage: a push to 1 hp and a lethal push: the shard becomes the Damaged Necrotic Shard, Veil of Darkness, four engineers (S7)",
               list(GM_OFF) + damage_acts("dm") + npcinfo("ni1", "FALLBACK, a GM read: the shard's entry and health after the lethal push") +
               [lua("return 'nx dm nm=' .. tostring(UnitName('target')) .. ' alive=' .. ((trtHc and trtHc > 0) and 'yes' or 'no') .. ' hc=' .. tostring(trtHc) .. ' end'", "S7: the name the lead sees and the exact health")] + [w(0.5)] +
               auras_of_target("da", "the damaged shard's auras: Veil of Darkness 28350") +
               [say(go(CAMP, "the circle itself: the centre of the engineers' ring"), "FALLBACK, S7: the lead hops onto the circle to count the engineers around it (the selection stays on the shard)"), w(3)] +
               near_read("n7", 10, [ENG], "S7, the Cultist Engineers within 10 yd of the circle"),
               damage_checks() +
               [E(" e%d=4 kinds=1 sum=4 end" % ENG, "lua", after="n7", before="n7e", mn=1,
                  quote="S7: `.npc near 10` on the circle lists the four Cultist Engineers (`en:330-355`: 7 yd around the circle and 5 yd up, 8.6 yd at most)")] +
               [E("Entry: %d" % DSHARD, "chat", after="ni1", before="ni1e", mn=1, quote="S7: the shard is entry 16172 after the lethal push (UpdateEntry, `en:330-355`)"),
                E("nx dm nm=Damaged Necrotic Shard alive=yes", "lua", after="ni1e", before="da", mn=1, quote="S7: the name is \"Damaged Necrotic Shard\" and the shard is alive (the damage became 0)"),
                aura_premise("da", "the damaged shard"),
                E("id: 28350 ", "chat", after="da", before="dae", mn=1, quote="S7: Veil of Darkness 28350 is on the damaged shard (`.list auras`)")], timeout=90)
    heal = Step("Heal back", "Heal back: the engineers heal the shard 15 a second each, it is the Necrotic Shard again, the engineers go (X2, S10)",
                [lua("trtP1 = trtHc trtPt = trtHt return 'nx p0=' .. tostring(trtP1)", "the health read after the lethal push and its time are kept"), hold_until("trtD", 14, c="d+14 s")] + pick_shard() +
                npcinfo("h1", "FALLBACK, a GM read: X2, the shard's exact health at d+14") +
                [lua(RISE % "rise1", "X2: the rise per second since the read after the lethal push")] + [w(0.5), mark("r1"), w(0.5), mark("r1e"),
                 hold_until("trtD", 24, c="d+24 s")] + npcinfo("h2", "FALLBACK, a GM read: X2, the shard's exact health at d+24") +
                [lua(RISE % "rise2", "X2: the rise per second since d+14")] + [w(0.5), mark("r2"), w(0.5), mark("r2e"),
                 mark("hp"), until("return trtpoll()", every=2, mx=30, c="S10: `.npc info` every 2 s until the shard is entry 16136 again (the heal is 56 s with four engineers), at most 60 s"), mark("hpe")] +
                lread("hf", "local t = GetTime() - (trtD or 0) return 'nx full ' .. (t <= 72 and 'in' or 'late') .. ' t=' .. string.format('%.0f', t) .. ' end'",
                      "S10: the time from the lethal push to the entry read 16136 (the poll's 2 s are the margin over 70)", wait=0.5) +
                auras_of_target("ha", "S10: the shard after the heal: Veil of Darkness 28350 is gone") + [w(4), mark("hg")],
                [E("nx rise1 ok", "lua", after="h1e", before="r1e", mn=1, quote="X2: the shard's health rose 50 to 70 a second from the read after the lethal push to d+14 (four engineers, 15 a second each, `en:468-484`; the line prints the rate r and the span dt)"),
                 E("nx rise2 ok", "lua", after="h2e", before="r2e", mn=1, quote="X2: and 50 to 70 a second again from d+14 to d+24"),
                 E("Entry: %d" % SHARD, "chat", after="hp", before="hpe", mn=1, quote="S10: the damaged shard is at full health and entry 16136 again (`en:392-397`)"),
                 E("nx full in ", "lua", after="hf", before="hfe", mn=1, quote="S10: within 70 s of the lethal push (the read every 2 s: 72)"),
                 aura_premise("ha", "the healed shard"),
                 F("id: 28350 ", "chat", after="ha", before="hae", quote="S10: Veil of Darkness 28350 is off the shard again"),
                 E("gone %d" % ENG, "wire", after="hp", before="hg", per_unit=True, mn=4, quote="X2 / S10: the four engineers are gone within 3 s after the shard is whole (each removes itself, `en:468-484`)")], timeout=180)
    rest = Step("Restore", "Restore: the shard is deleted, its soldiers go with it (S2)",
                pick_shard() + [mark("rs"), say(".npc delete", "FALLBACK, restore: the selected unit is the summoned shard (a temporary summon is unsummoned, never a DB creature)"), w(4.5), mark("rse")],
                [gone_soldiers("rs", 4.5, "S2: the thirty soldiers go within 4 s when the shard leaves the world (`en:246-257`, `en:321`)"),
                 E("gone %d" % SHARD, "wire", after="rs", within=4.5, mn=1, quote="Restore: the shard itself is gone"),
                 F("seen %d hp" % SOLDIERS[0], "wire", any_=["seen %d hp" % e for e in SOLDIERS[1:]], after="rs", within=8, quote="S2: no soldier is seen after the shard is deleted")], timeout=60)
    return setup, [camp] + aiinfo_class_steps("npc_necrotic_shard", "the shard") + [dmg, heal, rest]


CAMP2_E = (0, -11209.70, -2996.59 - 7.0, 3.60)  # 7 yd east of the second shard point: the GM stands off it again for the Kill


# ==== nx-doom
def card_doom():
    acts = camp_setup_acts() + summon_shard_acts() + pick_shard() + aiinfo_read("the summoned Necrotic Shard") + npcinfo("ni0", "FALLBACK, a GM read: the shard's entry and health")
    acts += [lua("trtHP0 = UnitHealthMax('player') return 'nx hp0=' .. trtHP0"), CLEAR, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    setup = Step("Setup", "Setup: god mode, the camp's spot, the circle, a shard and its soldiers, the AI class read, GM off (god mode stays: the soldiers attack)", acts,
                 [E("Entry: %d" % SHARD, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is the Necrotic Shard 16136 (`.npc info`)"),
                  E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the Mode steps)"),
                  FERR("s0", "a console error while the Setup plays")], control=True, timeout=160)
    dmg = Step("Damage", "Damage: a push to 1 hp and a lethal push: the shard is the Damaged Necrotic Shard with four engineers (S7)",
               damage_acts("dm") + npcinfo("ni1", "FALLBACK, a GM read: the shard's entry after the lethal push"),
               damage_checks() + [E("Entry: %d" % DSHARD, "chat", after="ni1", before="ni1e", mn=1, quote="S7: the shard is entry 16172 after the lethal push (UpdateEntry, `en:330-355`)")], timeout=90)
    # ---- Runes and Fight: one step, because a window counted from the Shadow's own `seen` cannot be read from a mark another step set
    a = near_click(N_ENG, "One right-clicks a Cultist Engineer: the page without the option (X1)")
    a += gread("g1", "X1: the engineer's page without the runes: no option, the page text") + [lua("CloseGossip() return 'nx close'", "the frame is closed"), w(1), SELF, w(0.5),
          say(".additem 22484 8", "FALLBACK, X1: the eight Necrotic Runes the option needs (an item for the lead)"), w(1.5),
          lua("trtB0 = trtcount(22484) return 'nx runes before=' .. trtB0", "the rune count is read: eight")] + near_click(N_ENG, "One right-clicks the engineer again: the option is there (X1)")
    a += gread("g2", "X1: the engineer's page with eight runes: the option") + [lua("trtR = GetTime() trtSY = nil return 'nx r clock'", "the clock of the runes and the Shadow's say starts at the selection"), mark("r")]
    a += gsel("Use 8", "X4: the lead selects \"Use 8 necrotic runes and disrupt his ritual.\"", wait=3.5) + [mark("re")]
    a += lread("rb", "return 'nx runes=' .. trtcount(22484) .. ' end'", "X4: the runes are taken: the bag scan", wait=0.5)
    a += lread("sy", "local ok = trtSY and trtR and trtSY - trtR >= 0 and trtSY - trtR <= 3.5 and string.find(tostring(trtSYs), 'Shadow of Doom', 1, true) return 'nx say=' .. (ok and 'yes' or 'no') .. ' end'",
               "X8: the Shadow's say, heard from the monster-say chat event within 3.5 s of the selection", wait=0.5)
    # the Shadow's Fear (every 10 s) runs the lead about 25 yd away each time and the Shadow follows, so the pair drifts:
    # past 100 yd from the Shadow's combat start (the core's ThreatRadius 100, `Creature::IsOutOfThreatArea`) the Shadow
    # evades and its Scourge Strike at 120 s never comes. The lead is put back at the stand every 5 s from r+25 (after
    # the judged Mind Flay and Fear windows) to r+110, so he never strays more than one Fear's run from the circle; the
    # last hop leaves 10 s for the Shadow to be on him again before the Scourge Strike window opens
    for t in range(25, 111, 5):
        a += [hold_until("trtR", t, c="r+%d s: the next hop back to the stand" % t),
              say(go(CAMP_E, "the stand 8 yd east of the circle"), "FALLBACK, X7: the lead is back at the stand, inside the Shadow's 100 yd threat area (the Fear carried him off)")]
    a += [hold_until("trtR", 130, c="r+130 s: the whole fight, the Scourge Strike window ends at a+124 and a is at most r+3"), mark("fe")]
    SD = "seen %d hp" % DOOM
    c = [E("nx optg1 n=0", "lua", after="g1", before="g1e", mn=1, quote="X1: without the runes the engineer shows no option (`gossip_menu_id 0`, the menu is the module's: `en:505-512`)"),
         E("This cultist is in a deep trance", "lua", after="g1", before="g1e", mn=1, quote="X1: the page 8436 \"This cultist is in a deep trance...\" (12111)"),
         E("nx runes before=8", "lua", after="g1e", before="g2", mn=1, premise=True, quote="X1: the lead holds eight Necrotic Runes after `.additem` (the premise of the option)"),
         E("Use 8 necrotic runes and disrupt his ritual.", "lua", after="g2", before="g2e", mn=1, quote="X1: with eight runes the option \"Use 8 necrotic runes and disrupt his ritual.\" (12112) is shown"),
         E(SD, "wire", after="r", within=3, mn=1, quote="X4: a Shadow of Doom 16143 is seen within 3 s of the selection (`en:445-466`; \"within 5 yd of the engineer\" is read from the wire's position in the lab, a substring clause cannot say a distance)"),
         E("hp- %d 0/" % ENG, "wire", after="r", within=3, mn=1, quote="X4: the engineer dies within 3 s of the selection"),
         E("target %d -> player" % DOOM, "wire", any_=["attack start by %d on player" % DOOM], after="r", within=3.5, mn=1,
           quote="X4: the Shadow attacks the lead within 3 s (its target on the lead, or its attack start; `en:493-503`)"),
         E("nx runes=0 end", "lua", after="rb", before="rbe", mn=1, quote="X4: the eight runes are taken (the bag scan: 0 of 22484)"),
         E("nx say=yes end", "lua", after="sy", before="sye", mn=1,
           quote="X8: the Shadow says \"Our dark master has noticed your trifling...\" or \"Your battle here is but the smallest mote...\" (12420 / 12422) within 3.5 s of the selection. Module defect 2 of SHEET 8.2: the say sits in JustSummoned, which never fires for the Shadow, so this clause is red on the C++ until the module is fixed")]
    # a = the Shadow's first `seen`, which follows its summon by 0-1 s; its timers run from the summon (it has a victim at
    # once). Mind Flay is instant; Fear has a 1.5 s cast and the wire's `spell` line is its launch, so its window is 1.5 s
    # later; every window keeps 0.5 s for the tick and the line's own lag
    for t, lo, hi, nm in [(16568, 4.5, 7.5, "Mind Flay"), (16568, 14.5, 17.5, "Mind Flay"), (12542, 9.5, 13, "Fear"), (12542, 19.5, 23.5, "Fear"), (28265, 117, 124, "Scourge Strike")]:
        c.append(wire("r", SD, "spell %d by %d" % (t, DOOM), lo, hi, "X7: %s %d by the Shadow launched in a+%g..a+%g, a = the Shadow's first sight, 0-1 s after its summon (`en:529-584`: Mind Flay at 6 s then 10 s after a cast, Fear at 10 s then 10 s after a cast with its 1.5 s cast, Scourge Strike at 120 s)" % (nm, t, lo, hi)))
    fight = Step("Runes and Fight", "Runes and Fight: the engineer's page, the runes, the option, the Shadow of Doom, its say and its casts for two minutes (X1, X4, X7, X8)", a, c, timeout=330)
    # ---- Kill: the shard is damaged again (its first engineers healed it), the defenders are killed one by one, the shard dies and its soldiers go
    # the Shadow's Fear runs the lead up to 90 yd from the shard, past the wire's 60 yd health range: the Shadow dies
    # first, Fear goes off the lead and he hops back to the stand east of the circle before the push
    k = pick_unit(N_DOOM) + [mark("kh"), say(".die", "FALLBACK, S11: the Shadow of Doom is killed first (one unit; no area damage), so its Fear no longer carries the lead off"), w(1.0),
                             SELF, w(0.5), say(".unaura 12542", "FALLBACK, S11: Fear 12542 goes off the lead"), w(0.5), CLEAR, w(0.5),
                             say(go(CAMP_E, "the stand 8 yd east of the circle"), "FALLBACK, S11: the lead is back at the shard, inside the wire's 60 yd health range"), w(3)]
    k += pick_shard() + npcinfo("kn", "FALLBACK, a GM read: the shard's entry before the second lethal push (its first engineers healed it back)")
    k += damage_acts("kd", "kd") + [lua("trtN = 0 trtKs = 0 return 'nx kill armed'")]
    k += [mark("ks"), until("return trtkill('%s', 4)" % N_ENG, every=0.5, mx=80, c="S11: each Cultist Engineer is picked by name one tick and killed the next, four in all (a corpse picked is deleted, so the next pick finds the next one)"), w(3.5), mark("kk")]
    k += auras_of_one("ka", "S11: the lead's auras: Soul Revival 28681 from the shard's death")
    kc = [E("Entry: %d" % SHARD, "chat", after="kn", before="kne", mn=1, premise=True,
            quote="S10 / S11: the shard is the Necrotic Shard 16136 again before the second push (the engineers healed it in the Fight, about 75 s with three); otherwise the push brings no engineer and the Kill cannot be judged"),
          E("seen %d hp" % ENG, "wire", after="kd", within=3.5, mn=4, per_unit=True, quote="S7: four new Cultist Engineers are seen after the second lethal push (the first four healed the shard and went)"),
          F("hp- %d 0/" % DSHARD, "wire", after="kd", before="ks", quote="S11: the damaged shard stays alive while a defender lives (`en:399-407`)"),
          E("hp- %d 0/" % DSHARD, "wire", after="ks", before="kk", mn=1, quote="S11: the shard dies when the last engineer and the Shadow are gone (Soul Revival, then death, `en:399-407`, `en:312-322`)"),
          E("spell 28681 by %d" % DSHARD, "wire", after="ks", before="kk", mn=1, mx=1,
            quote="S11: Soul Revival 28681 is cast by the damaged shard once, at its death (JustDied `en:317`; the no-defender rule `en:400-404` only kills; the rows' death script 5503611). The wire line ends `no targets` until the core need of the Soul Revival step lands; the cast is still one line"),
          E("gone %d" % SOLDIERS[0], "wire", any_=["gone %d" % e for e in SOLDIERS[1:]], per_unit=True, after="ks", anchor="spell 28681 by %d" % DSHARD, plus=0, within=5, mn=30,
            quote="S2: the thirty soldiers go within 5 s of the shard's death, its Soul Revival line (`en:246-257`, `en:312-322`; the death follows the last engineer's, so the window is counted from the death, not from the kill loop's start)")]
    kill = Step("Kill", "Kill: the shard is damaged again, the Shadow and the four engineers die one by one, the shard dies, its soldiers go (S11, S2)", k, kc, timeout=200)
    r = [SELF, w(0.5), say(".unaura 28681", "FALLBACK, restore: Soul Revival 28681 goes off the lead"), w(1)] + auras_of_one("ar", "restore: the lead's auras") + lread("rr", "return 'nx runes=' .. trtcount(22484) .. ' end'", "restore: the rune count", wait=0.5)
    rest = Step("Restore", "Restore: Soul Revival off, the runes are 0 (the option took them)", r,
                [aura_premise("ar", "the lead"), F("id: 28681 ", "chat", after="ar", before="are", quote="Restore: Soul Revival 28681 is off the lead again"),
                 E("nx runes=0 end", "lua", after="rr", before="rre", mn=1, quote="Restore: the lead holds no Necrotic Rune")], timeout=60)
    steps = [dmg] + [fight, kill, soul_revival_step(), rest]
    return setup, aiinfo_class_steps("npc_necrotic_shard", "the shard") + steps


# the combat clock: the lead's combat entry after the push; a lead already in combat (a soldier of the camp, a unit
# of the gate on him) never sends PLAYER_REGEN_DISABLED again, so the clock then starts at the arm, right before the push
ARM_A = "trtA = nil trtArm = true if UnitAffectingCombat('player') then trtA = GetTime() trtArm = false end return 'nx %s arm'"


# ==== nx-adds
ATT_S = "attack start by %d on player"


def add_step(name, entry, nm, spawn_ac, hold_to, extra, label):
    """One soldier: summoned at the lead's feet (it attacks at once), the pull anchored on its target line. A summon's
    attack start goes out before its create block, so the wire knows it only as `target <entry> -> player` at first
    sight; its timers run from that moment. `extra` = [(clause list builder)]."""
    ATTK = "target %d -> player" % entry
    a = [lua(ARM_A % label, "the combat clock is armed: it starts at the lead's combat entry"), mark("p"),
         say(".npc summon %d" % entry, "FALLBACK, %s: the soldier at the lead's feet (the pull is its own attack)" % label), w(1.0)] + pick_unit(nm)
    a += [say(".damage 1", "FALLBACK, %s: the pull" % label)] + swing_off(label) + [hold_until("trtA", 3.5, c="a+3.5 s")] + auras_of_target("ga", "%s's auras: Spirit Particles 28126 (T%s)" % (nm, label[-1]))
    a += [hold_until("trtA", hold_to, c="a+%g s" % hold_to)]
    return a, ATTK


# the stand's wildlife: a Starving Snickerfang 5984 that roams 25-30 yd from the stand attacked the Spectral Soldier and the
# Skeletal Shocktrooper the moment they were summoned, so their timers ran on it (Sunder Armor on the beast, Bone Shards 2 s
# before the lead's target line). The server's clear (`.trace clear`) refuses map 0 (not an instance: w2-20261123-030933), so
# the lead (a GM, not attacked) goes to the stand first and kills the beast by name before the shard and its soldiers exist:
# pick one tick, `.die` the next if it lives; the nearest of the name a corpse (or none) ends the loop. Never `.npc delete`
# here: the beast is a world spawn, not a summon.
WILD = "Starving Snickerfang"
WILD_N = 2
WILD_FN = ("function trtwild(nm, n) if (trtWn or 0) >= n then return true end if trtWs == 1 then trtWs = 0 "
           "if UnitExists('target') and UnitName('target') == nm and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') "
           "trtWn = (trtWn or 0) + 1 return false end return true end TargetByName(nm, true) trtWs = 1 return false end")


def stand_clear_acts():
    return [say(go(CAMP2_W, "80 yd west of the shard point: the stand, its wildlife killed before the shard exists"), "FALLBACK, setup: the stand first"), w(4),
            lua(WILD_FN + " trtWn = 0 trtWs = 0 return 'nx wild armed'"), mark("cl"),
            until("return trtwild('%s', %d)" % (WILD, WILD_N), every=0.5, mx=20,
                  c="the stand's wildlife: each %s near the stand is picked by name one tick and killed the next (`.die`), at most %d" % (WILD, WILD_N)),
            lua("return 'nx wild killed=' .. tostring(trtWn) .. ' end'"), mark("cle"), CLEAR, w(0.5)]


def card_adds():
    acts = [mark("s0"), say(".gm on"), w(1)] + setup_lua() + [SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on (a hit stops at 1 hp)"), w(1),
            ]
    acts += stand_clear_acts()
    acts += [say(go(CAMP2, "the next core shard point, 283 yd from the first (no circle within 50 yd)"), "FALLBACK, setup: the hop to the second spot"), w(4)]
    acts += summon_shard_acts() + pick_shard() + aiinfo_read("the summoned Necrotic Shard") + npcinfo("ni0", "FALLBACK, a GM read: the shard's entry")
    acts += [say(go(CAMP2_W, "80 yd west of the shard: out of its soldiers' aggro, inside the zap's 100 yd"), "FALLBACK, setup: the stand away from the soldiers"), w(4), CLEAR, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    setup = Step("Setup", "Setup: god mode, the second spot, a shard and its soldiers, the AI class read, a stand 80 yd west, GM off", acts,
                 [E("Entry: %d" % SHARD, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is the Necrotic Shard 16136 (`.npc info`)"),
                  E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the Mode steps)"),
                  FERR("s0", "a console error while the Setup plays")], control=True, timeout=160)

    def zap(entry, label):
        return [E("spell 28032 by %d" % entry, "wire", after="k", within=2.5, mn=1, quote="T4 / S5: the dying soldier casts Zap Crystal 28032 on the shard within 2 s of its death (`en:624-628`: FindNearestCreature 16136 in 100 yd; the shard stands 81.4 yd off in 3D, inside 28032's 100 yd range, so open check 6.7 is answered by this clause)"),
                E("spell 28449 by %d" % SHARD, "wire", anchor="spell 28032 by %d" % entry, after="k", plus=6, within=4, mn=1,
                  quote="S5: the shard answers with Camp Receives Communique 28449 when the zap lands (`en:324-328`, SpellHit): Zap Crystal 28032 flies at 10 yd/s over the 81.4 yd, so the hit is 8.1 s after its launch from the stand (7.0 s from a soldier that died 12 yd nearer); the window is z+6..z+10, z = the zap's launch")]

    def killend(nm):
        return [mark("k"), say(".die", "FALLBACK, T4: the soldier is killed (one unit)"), w(3.0), mark("ke"),
                w(8.0, "S5: the zap flies 8.1 s to the shard: the step holds until the answer's window z+7..z+10 is over")]

    # Ghoul
    a, ATT = add_step("Ghoul", GHOUL, N_GHOUL, None, 19.5, None, "T1")
    # the ghoul's health is not fixed (4397 and 4532 both live; the first round pushed a 4480/4532 ghoul by 3565 to 915, 20.2
    # per cent, over the threshold): the push is sized from its `.npc info` health, to 15 per cent of its maximum
    a += npcinfo("gp", "FALLBACK, a GM read: the ghoul's own health and maximum, the push's size")
    a += [mark("p19"), lua("if trtEnt ~= %d or not trtHc or not trtHx or trtHx < 2 then return 'nx gh push none' end "
                           "local n = trtHc - math.floor(trtHx * 0.15) SendChatMessage('.damage ' .. n, 'SAY') "
                           "return 'nx gh push n=' .. n .. ' from ' .. trtHc .. '/' .. trtHx" % GHOUL,
                           "FALLBACK, T1: the ghoul is pushed to 15 per cent of its maximum (the Enrage threshold is 20), one plain `.damage` on the ghoul")] + swing_off("gh") + [w(1.6)] + killend(N_GHOUL)
    c = [E(ATT, "wire", any_=[ATT_S % GHOUL], after="p", within=6, mn=1, quote="T1: the Ghoul Berserker attacks the lead: the summon's target on the lead, or its attack start (both modes' default AI attacks too)"),
         aura_premise("ga", "the ghoul"), E("id: 28126 ", "chat", after="ga", before="gae", mn=1, quote="T1: Spirit Particles 28126 is on the ghoul (`en:596-655`)"),
         wire("p", ATT, "spell 7102 by %d" % GHOUL, 9, 11.5, "T1: Contagion of Rot 7102 at 10 s in a+9..a+11.5 (`en:596-655`)"),
         wire("p", ATT, "spell 7102 by %d" % GHOUL, 17, 19.5, "T1: and again 8 s later in a+17..a+19.5"),
         E("nx gh push n=", "lua", after="p19", within=3, mn=1, premise=True, quote="the push to 15 per cent was sized and sent (the ghoul's `.npc info` health read); otherwise its Enrage cannot be judged"),
         E("spell 8599 by %d" % GHOUL, "wire", after="p19", within=1.5, mn=1, quote="T1: below 20 per cent the ghoul casts Enrage 8599 within 1.5 s of the push (`en:596-655`)")] + zap(GHOUL, "T1")
    ghoul = tagged(Step("Ghoul", "Ghoul: Spirit Particles, Contagion of Rot twice, Enrage below 20 per cent, the zap at its death (T1, T4, S5)", a, c, timeout=120), "1")
    # Soldier
    a, ATT = add_step("Soldier", SOLD, N_SOLD, None, 20.0, None, "T2")
    a += killend(N_SOLD)
    sun, sun_any = on_player(11971, SOLD)
    c = [E(ATT, "wire", any_=[ATT_S % SOLD], after="p", within=6, mn=1, quote="T2: the Spectral Soldier attacks the lead; the summon's target on the lead, or its attack start"),
         aura_premise("ga", "the soldier"), E("id: 28126 ", "chat", after="ga", before="gae", mn=1, quote="T2: Spirit Particles 28126 is on the soldier (`en:666-717`)"),
         wire("p", ATT, sun, 9, 11.5, "T2: Sunder Armor 11971 on the lead at 10 s in a+9..a+11.5, any result (`en:666-717`)", any_=sun_any),
         wire("p", ATT, sun, 17, 19.5, "T2: and again 8 s later in a+17..a+19.5", any_=sun_any),
         wire("p", ATT, "spell 27579 by %d" % SOLD, 14, 16.5,
              "T2: the shout, Demoralizing Shout 27579, at 15 s in a+14..a+16.5 (`en:698-703`). Module defect 3 of SHEET 8.2: the shout is a Sunder Armor cast on the soldier itself and 27579 is never cast, so this clause is red on the C++ until the module is fixed")] + zap(SOLD, "T2")
    sold = tagged(Step("Soldier", "Soldier: Spirit Particles, Sunder Armor twice, the shout, the zap at its death (T2, T4, S5)", a, c, timeout=120), "2")
    # Shocktrooper
    a, ATT = add_step("Shocktrooper", SHOCK, N_SHOCK, None, 24.5, None, "T3")
    a += killend(N_SHOCK)
    c = [E(ATT, "wire", any_=[ATT_S % SHOCK], after="p", within=6, mn=1, quote="T3: the Skeletal Shocktrooper attacks the lead; the summon's target on the lead, or its attack start"),
         aura_premise("ga", "the shocktrooper"), E("id: 28126 ", "chat", after="ga", before="gae", mn=1, quote="T3: Spirit Particles 28126 is on the shocktrooper (`en:728-778`)"),
         wire("p", ATT, "spell 15496 by %d" % SHOCK, 7, 9.5, "T3: Cleave 15496 at 8 s in a+7..a+9.5 (`en:728-778`)"),
         wire("p", ATT, "spell 15496 by %d" % SHOCK, 17, 19.5, "T3: and 10 s later in a+17..a+19.5"),
         wire("p", ATT, "spell 17014 by %d" % SHOCK, 9, 11.5, "T3: Bone Shards 17014 on itself at 10 s in a+9..a+11.5"),
         wire("p", ATT, "spell 17014 by %d" % SHOCK, 21, 23.5, "T3: and 12 s later in a+21..a+23.5")] + zap(SHOCK, "T3")
    shock = tagged(Step("Shocktrooper", "Shocktrooper: Spirit Particles, Cleave twice, Bone Shards twice, the zap at its death (T3, T4, S5)", a, c, timeout=120), "3")
    # Kill without a circle
    kd = [say(go(CAMP2_E, "7 yd east of the second shard point"), "FALLBACK, S8: the lead is at the shard again (god mode on; the 30 soldiers attack him)"), w(4)]
    kd += [lua("trtA = nil return 'nx k0'")] + damage_acts("ad", "d") + [w(2.5), mark("de")] + auras_of_one("ka", "S11: the lead's auras: Soul Revival 28681 from the shard's death")
    # the three zaps took 45 of the shard's health, so the push to 1 hp (3356) is already lethal: no swap is seen on the
    # wire (the swap and the death share a tick) and the lines name the shard 16136; both entries are read
    kc = [E("hp- %d 0/" % DSHARD, "wire", any_=["hp- %d 0/" % SHARD], after="d", within=3.5, mn=1,
            quote="S8: with no circle within 50 yd no engineer comes and the shard dies at the lethal hit, within 2 s of it, in d..d+3.5 (d = right before the push to 1 hp; `en:338-354`, `en:400-407`; the swap to 16172 shares the death's tick, so the wire may name it 16136)"),
          F("seen %d hp" % ENG, "wire", after="d", before="de", quote="S8: no Cultist Engineer appears (no circle in 50 yd)"),
          E("spell 28681 by %d" % DSHARD, "wire", any_=["spell 28681 by %d" % SHARD], after="d", before="de", mn=1, mx=1,
            quote="S11: Soul Revival 28681 is cast once (by either entry, as above), at the death (JustDied `en:317`; the no-defender rule `en:400-404` only kills; the rows' death script 5503611). The wire line ends `no targets` until the core need of the Soul Revival step lands; the cast is still one line"),
          gone_soldiers("d", 6, "S2: the thirty soldiers go when the shard dies (`en:246-257`)")]
    kill = Step("Kill", "Kill: with no circle the shard dies at the lethal hit, its soldiers go (S8, S11, S2)", kd, kc, timeout=120)
    r = [SELF, w(0.5), say(".unaura 28681", "FALLBACK, restore: Soul Revival 28681 goes off the lead"), w(1)] + auras_of_one("ar", "restore: the lead's auras")
    rest = Step("Restore", "Restore: Soul Revival off the lead", r, [aura_premise("ar", "the lead"), F("id: 28681 ", "chat", after="ar", before="are", quote="Restore: Soul Revival 28681 is off the lead again")], timeout=60)
    return setup, aiinfo_class_steps("npc_necrotic_shard", "the shard") + [ghoul, sold, shock, kill, soul_revival_step(), rest]


# ==== the event-80 cards: nx-paladin, nx-initiate, nx-low
def ev80_setup(first_go, seen_entries, who_cls, who_name, lead_note, who_alt=None):
    acts = [mark("s0"), say(".gm on"), w(1)] + setup_lua() + [SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on"), w(1)]
    acts += event_read("ev0", 80) + [mark("ev"), say(".event start 80", "FALLBACK, setup: event 80 is started by hand (its window never opens by itself; G2)"), w(3)] + event_read("ev1", 80)
    acts += [say(".variable 14", "FALLBACK, a GM read: the saved variable 14 (the victory count): the tier and the emissary's number"), w(1.5),
             lua("return 'nx v14 ' .. ((trtV14 or 999) < 50 and 'low' or 'high') .. ' = ' .. tostring(trtV14)", "the victory count is recorded: under 50 is tier 1")]
    acts += first_go + [w(10)] + (pick_unit(who_name) if who_alt is None else pick_any(who_name, who_alt)) + aiinfo_read(who_name) + npcinfo("ni0", "FALLBACK, a GM read: the subject's entry") + [CLEAR, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("Event 80: ", "chat", after="ev0", before="ev0e", mn=1, premise=True, quote="G2: `.event 80` answers (the premise: the event is known)"),
           F(" [active]", "chat", after="ev0", before="ev0e", premise=True, quote="G2: event 80 is not running before the card (the card holds its clock)"),
           E(" [active]", "chat", after="ev1", before="ev1e", mn=1, quote="G2: event 80 is active after `.event start 80`")]
    # an entry may come with the entries it can turn into: (entry, quote) or (entry, quote, [other entries])
    for se in seen_entries:
        alts = se[2] if len(se) > 2 else []
        chk.append(E("seen %d hp" % se[0], "wire", any_=["seen %d hp" % x for x in alts] or None, after="ev", within=25, mn=1, quote=se[1]))
    chk += [E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the Mode steps)"),
            E("nx v14 low", "lua", mn=1, premise=True, after="ev1e", before="ai", quote="R1: the victory count is under 50 (tier 1); otherwise the giver's tier is not the card's"),
            FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, event 80 started, %s" % lead_note, acts, chk, control=True, timeout=200)


def restore_80(bag):
    """The event stops (it does not stick: the core's pass starts it again, core note 2); read 150 s later, stopped again if it runs; the gift gone."""
    r = []
    if bag:
        r += [lua("local n = trtcount(23194) - (trtB0 or 0) if n > 0 then SendChatMessage('.additem 23194 -' .. n, 'SAY') end return 'nx mark back n=' .. n", "FALLBACK, restore: the Marks of the Dawn the gift gave are taken off again"), w(2)]
        r += lread("bb", "return 'nx bag ' .. (trtcount(23194) == (trtB0 or 0) and 'back' or 'left') .. ' end'", "restore: the bag count is the one before the gift", wait=0.5)
    r += [SELF, w(0.5), say(".event stop 80", "FALLBACK, restore: event 80 is stopped (the card started it)"), w(3)] + event_read("z1", 80)
    r += [hold_until("trtT", 150, c="150 s after the stop: the core's pass may have started the event again (core note 2)")]
    r += [lua("trtEA[80] = nil return 'nx ev armed'"), say(".event 80", "FALLBACK, a GM read: is event 80 running again"), until("return trtEA[80] ~= nil", every=0.25, mx=40, c="the `.event 80` reply"),
          lua("if trtEA[80] then SendChatMessage('.event stop 80', 'SAY') return 'nx ev stop again' end return 'nx ev quiet'", "stopped again if the core's pass started it"), w(3)] + event_read("z2", 80)
    c = []
    if bag:
        c += [E("nx bag back end", "lua", after="bb", before="bbe", mn=1, quote="Restore: the Mark of the Dawn count is the one before the gift")]
    c += [E("Event 80: ", "chat", after="z2", before="z2e", mn=1, premise=True, quote="G2: `.event 80` answers (the premise: the event is known)"),
          F(" [active]", "chat", after="z2", before="z2e", quote="Restore / G2: event 80 is not running after the stop and the second stop if the core's pass started it again")]
    return Step("Restore", "Restore: the gift taken off, event 80 stopped and read again 150 s later (G2)", [lua("trtT = GetTime() return 'nx t clock'")] + r, c, timeout=260)


def giver_acts(name, entry_g, ev_tag, alt=None, guid=None):
    """R1 / R3: the entry read at s, s+5, s+10; R4 / R5: the click, the option, the page, the gift. `alt` / `guid`: the
    giver that may turn into the other faction's (R3) is picked by either name and clicked by its spawn's guid."""
    a = [lua("trtT = GetTime() return 'nx t0'", "the clock of the giver's tier read")] + (pick_unit(name) if alt is None else pick_any(name, alt)) + npcinfo("n0", "FALLBACK, a GM read: R1, the giver's entry at s")
    a += [hold_until("trtT", 5, c="s+5 s")] + npcinfo("n5", "FALLBACK, a GM read: R3, the giver's entry at s+5")
    a += [hold_until("trtT", 10, c="s+10 s")] + npcinfo("n10", "FALLBACK, a GM read: R1, the giver's entry at s+10")
    a += [lua("trtB0 = trtcount(23194) return 'nx bag before=' .. trtB0", "the Mark of the Dawn count before the gift")]
    a += near_click(name, "One right-clicks %s: the gossip with the option (R4)" % name, alt, guid) + gread("g", "R4: the giver's gossip as the lead sees it")
    a += [mark("c")] + gsel("Give me one", "R5: the lead selects \"Give me one of your magic items.\"", wait=2.5) + [mark("ce")]
    a += lread("bg", "return 'nx bag up=' .. ((trtcount(23194) - (trtB0 or 0)) >= 1 and 'yes' or 'no') .. ' end'", "R5: the gift: the Lesser Mark of the Dawn 23194 is in the bag", wait=0.5)
    a += gread("gc", "R5: the frame after the gift: closed", wait=0.5)
    return a


def giver_checks(name, entry_g, cast_by, tier_note):
    c = []
    for tag in ["n0", "n5", "n10"]:
        c.append(E("Entry: %d" % entry_g, "chat", after=tag, before=tag + "e", mn=1, quote=tier_note % tag))
    c += [E("Give me one of your magic items.", "lua", after="g", before="ge", mn=1, quote="R4: the giver's option \"Give me one of your magic items.\" (12302, `en:1006-1032`)"),
          E("The battle goes well.", "lua", any_=["The first steps of our fight against the Scourge go well."], after="g", before="ge", mn=1,
            quote="R4: the page 8526 \"The battle goes well.\" or 8527 \"The first steps of our fight...\" (the zone variables are never 0, so 8525 does not show: SHEET 8.2 item 8)"),
          E("spell 28319 by %d" % cast_by, "wire", after="c", within=2.5, mn=1, quote="R5: the giver casts Lesser Mark of the Dawn 28319 on the lead within 2 s of the selection (`en:978-1004`)"),
          E("nx bag up=yes end", "lua", after="bg", before="bge", mn=1, quote="R5: the Lesser Mark of the Dawn 23194 is in the bag after the gift"),
          E("nx optgc n=0", "lua", after="gc", before="gce", mn=1, quote="R5: the gossip closes after the gift")]
    return c


def emissary_main_checks(tag, q):
    return [E("The time has come for Horde and Alliance", "lua", after=tag, before=tag + "e", mn=1, quote=q + ": the page 8434 \"The time has come for Horde and Alliance...\" (12109)"),
            E("nx opt%s n=4" % tag, "lua", after=tag, before=tag + "e", mn=1, quote=q + ": four options"),
            E("What's happening?", "lua", after=tag, before=tag + "e", mn=1, quote=q + ": the option \"What's happening?\""),
            E("What can I do?", "lua", after=tag, before=tag + "e", mn=1, quote=q + ": the option \"What can I do?\""),
            E("Where are we battling the Scourge?", "lua", after=tag, before=tag + "e", mn=1, quote=q + ": the option \"Where are we battling the Scourge?\""),
            E("How many battles have we won?", "lua", after=tag, before=tag + "e", mn=1, quote=q + ": the option \"How many battles have we won?\"")]


def v14_read():
    return [lua("trtV14 = nil return 'nx v14 armed'", "the victory count is read afresh"), mark("v6"), say(".variable 14", "FALLBACK, a GM read: A6, the saved variable 14, the number the victory page must show"),
            until("return trtV14 ~= nil", every=0.25, mx=40, c="the `.variable 14` reply, up to 10 s"), w(0.5)]


def a6_read(tag):
    """A6: the page's number against the `.variable 14` read: the client puts world state 2219 (variable 14, sent with the hello) in `$2219W`."""
    return lread(tag, "local t = '' if GetGossipText then t = tostring(GetGossipText()) end local want = 'We have won ' .. tostring(trtV14) .. ' battles' "
                      "return 'nx a6 ' .. (string.find(t, want, 1, true) and 'same' or 'other') .. ' v=' .. tostring(trtV14) .. ' end'",
                 "A6: the number on the victory page against the victory count", wait=0.5)


def a6_checks(tag):
    return [E("nx a6 same ", "lua", after=tag, before=tag + "e", mn=1,
              quote="A6: the page says \"We have won N battles\" with N the saved victory count (variable 14, 0 when never saved; world state 2219 of the hello, `en:1061-1073`; no premise: a missing `.variable` reply prints v=nil and is red, never a hidden step)")]


def card_paladin():
    setup = ev80_setup([say(".go creature 12417", "FALLBACK, setup: the hop to the Paladin's spawn in Stormwind (the event's)")],
                       [(GIVER_A, "G2: the Argent Dawn Paladin 16395 stands in Stormwind while event 80 runs (`gec`)"), (16285, "G2: the Argent Emissary 16285 stands in Stormwind while event 80 runs (`gec`)")],
                       "naxx_event_rewards_giverAI", N_PAL, "the Paladin and the Emissary seen, the AI class read, GM off")
    giver = Step("Giver", "Giver: the Paladin's entry at s, s+5 and s+10, the click, the option, the page, the gift (R1, R4, R5)", giver_acts(N_PAL, GIVER_A, "p"),
                 giver_checks(N_PAL, GIVER_A, GIVER_A, "R1: the Paladin is entry 16395 (tier 1, the victory count under 50) at the read %s (`en:958-970`)"), timeout=140)
    # the emissary's whole tree
    a = near_click(N_EMIS, "One right-clicks the Emissary: the hello page (A1)") + gread("e0", "A1: the emissary's hello")
    a += gsel("happening", "A2: the lead selects \"What's happening?\"") + gread("e1", "A2: the answer page")
    a += gsel("I have another question", "A7: the lead selects \"I have another question.\"") + gread("e2", "A7: back to the hello page")
    a += gsel("What can I do", "A3: the lead selects \"What can I do?\"") + gread("e3", "A3: the answer page")
    a += gsel("I have another question", "A7: back") + gread("e3b", "A7: back to the hello page")
    a += gsel("Where are we battling", "A4: the lead selects \"Where are we battling the Scourge?\"") + gread("e4", "A4: the zone page and its six options")
    a += gsel("Tanaris", "A5: the lead selects \"Is Tanaris currently under attack?\"") + gread("e5", "A5: the free-of-Scourge page")
    a += gsel("I have another question", "A5: the way back to the zone list") + gread("e6", "A5: the zone page again")
    a += gsel("I have another question", "A7: the way back to the hello page") + gread("e7", "A7: the hello page again")
    a += v14_read() + gsel("How many battles", "A6: the lead selects \"How many battles have we won?\"") + gread("e8", "A6: the victory page") + a6_read("a6")
    c = emissary_main_checks("e0", "A1") + [E("What's happening?", "lua", after="e0", before="e0e", mn=1, premise=True, quote="A1: the hello shows its options (the premise of the selects)")]
    c += [E("The tides of war have come again.", "lua", after="e1", before="e1e", mn=1, quote="A2: the page 8471 \"The tides of war have come again.\" (12180, `en:1042-1045`)"),
          E("I have another question.", "lua", after="e1", before="e1e", mn=1, quote="A2: and the option \"I have another question.\"")]
    c += emissary_main_checks("e2", "A7")
    c += [E("The Scourge are establishing small staging points", "lua", after="e3", before="e3e", mn=1, quote="A3: the page 8486 \"The Scourge are establishing small staging points...\" (12209, `en:1046-1049`)")]
    c += emissary_main_checks("e3b", "A7")
    c += [E("The Scourge brought only small forces", "lua", after="e4", before="e4e", mn=1, quote="A4: the page 8573 \"The Scourge brought only small forces to bear against each of Azeroth's capital cities...\" (12435, `en:1050-1060`)"),
          E("nx opte4 n=7", "lua", after="e4", before="e4e", mn=1, quote="A4: six zone options and \"I have another question.\""),
          E("Is Tanaris currently under attack?", "lua", after="e4", before="e4e", mn=1, quote="A4: the zone option \"Is Tanaris currently under attack?\" (12201)"),
          E("For the time being, that area is free of Scourge influence.", "lua", after="e5", before="e5e", mn=1, quote="A5: with no necropolis left in Tanaris, the page 8481 \"For the time being, that area is free of Scourge influence.\" (`en:1083-1124`)"),
          E("The Scourge brought only small forces", "lua", after="e6", before="e6e", mn=1, quote="A5: the way back leads to the zone page again (the option sends the page of the zone list)"),
          E("We have won", "lua", after="e8", before="e8e", mn=1, quote="A6: a page \"We have won N battles against the Scourge.\" (8551 / 8554 / 8555, `en:1061-1073`)")] + a6_checks("a6")
    c += emissary_main_checks("e7", "A7")
    emis = Step("Emissary", "Emissary: the whole tree: hello, What's happening, What can I do, the zones, Tanaris, back, How many battles (A1-A7)", a, c, timeout=200)
    rest = restore_80(True)
    steps = aiinfo_class_steps("naxx_event_rewards_giverAI", "the Paladin") + [giver, emis, rest]
    return setup, steps


def card_initiate():
    setup = ev80_setup([say(".go creature 12593", "FALLBACK, setup: the hop to the Initiate's spawn in Orgrimmar (the event's)")],
                       [(GIVER_H, "G2: the Horde giver stands in Orgrimmar while event 80 runs (`gec`): the Argent Dawn Initiate 16384, or 16395 if it turned into the Alliance Paladin (module defect 1 of SHEET 8.2, judged by R3 in the Initiate step, not here)", [GIVER_A]), (16359, "G2: the Argent Messenger 16359 stands in Orgrimmar while event 80 runs (`gec`)")],
                       "naxx_event_rewards_giverAI", N_INIT, "the Initiate and the Messenger seen, the AI class read, GM off", who_alt=N_PAL)
    giver = Step("Initiate", "Initiate: the Initiate's entry at s, s+5 and s+10, the click, the option, the page, the gift (R1, R3, R4, R5)", giver_acts(N_INIT, GIVER_H, "i", alt=N_PAL, guid=12593),
                 giver_checks(N_INIT, GIVER_H, GIVER_H, "R3: the Initiate stays entry 16384 at the read %s (the Horde giver; module defect 1 of SHEET 8.2: `_alliance` is uninitialised on every giver but 16395, so it may turn into the Alliance Paladin 16395: red on the C++ if it does)"), timeout=140)
    a = near_click(N_MESS, "One right-clicks the Messenger: the hello page (A1)") + gread("m0", "A1: the messenger's hello")
    a += v14_read() + gsel("How many battles", "A6: the lead selects \"How many battles have we won?\"") + gread("m1", "A6: the victory page") + a6_read("a6")
    c = emissary_main_checks("m0", "A1") + [E("We have won", "lua", after="m1", before="m1e", mn=1, quote="A6: a page \"We have won N battles against the Scourge.\" (the Messenger 12591 runs the emissary's script)")] + a6_checks("a6")
    mess = Step("Messenger", "Messenger: the hello page and the victory count (A1, A6)", a, c, timeout=100)
    rest = restore_80(True)
    steps = aiinfo_class_steps("naxx_event_rewards_giverAI", "the Initiate") + [giver, mess, rest]
    return setup, steps


def cast_forbid(entry, quote, without=None):
    """No cast by `entry`: its spell lines (`spell <id> by <e> hit on`, the miss words, `no targets`) and its targeted
    starts (`start <id> by <e> at`); its melee, its attack lines and its emotes are not casts."""
    return F("by %d hit on" % entry, "wire", any_=["by %d no targets" % entry, "by %d at " % entry] + ["by %d %s on" % (entry, wd) for wd in MISS_WORDS],
             after="p", before="k", without=without, quote=quote)


def low_step(name, entry, nm, label, strikes, extra_c, dur, go_acts=None, spirit=False):
    """One unit of the gate, pulled alone: the lead is a GM until the pull (a GM is no one's victim, so the pack stays
    calm and a unit that fought him before evades and resets its timers), the read that it is calm, the pool, then GM
    off and the push; its timers run from its attack start."""
    ATTK = "attack start by %d on player" % entry
    a = [say(".gm on", "FALLBACK, %s: the lead is a GM until the pull: the unit and its pack drop him and reset" % label), w(1)] + list(go_acts or []) + [w(8)]
    a += pick_unit(nm) + lread("pc", "return 'nx pre ' .. (UnitAffectingCombat('target') and 'fight' or 'calm') .. ' end'",
                               "%s: is the unit already fighting (the gate's guards, or the lead before)? Its timers would then run from that fight, not from the pull" % label, wait=0.5)
    a += [say(".modify hp 500000", "FALLBACK, %s: a 500000 pool on it so the gate's guards cannot kill it in the two minutes (it sets health and max)" % label), w(1),
          lua(ARM_A % label, "the combat clock is armed"), mark("p")] + list(GM_OFF) + [CLEAR, w(0.5)] + pick_unit(nm) + [
          say(".damage 1", "FALLBACK, %s: the pull, on the unit the lead picked as a player (the lead never swings)" % label)]
    a += swing_off(label) + [hold_until("trtA", 3.5, c="a+3.5 s")] + auras_of_target("ga", "%s's auras: Spirit Particles 28126" % nm)
    a += [hold_until("trtA", dur, c="a+%g s" % dur), mark("k"), say(".die", "FALLBACK, %s: the unit is killed (one unit)" % label), w(2)]
    c = [E(ATTK, "wire", any_=["target %d -> player" % entry], after="p", within=6, mn=1, quote="%s: %s attacks the lead: its attack start, or its target on the lead (both modes' default AI attacks too)" % (label, nm)),
         E("nx pre calm end", "lua", after="pc", before="pce", mn=1, premise=True,
           quote="%s: %s is out of combat before the pull (no guard is on it), so its timers start at the lead's pull; otherwise its windows cannot be judged" % (label, nm)),
         aura_premise("ga", nm), E("id: 28126 ", "chat", after="ga", before="gae", mn=1, quote="%s: Spirit Particles 28126 is on %s" % (label, nm))] + extra_c(ATTK)
    return a, c


def card_low():
    acts = [mark("s0"), say(".gm on"), w(1)] + setup_lua() + [SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on"), w(1)]
    acts += event_read("ev0", 80) + [mark("ev"), say(".event start 80", "FALLBACK, setup: event 80 is started by hand (G2)"), w(3)] + event_read("ev1", 80)
    acts += [say(go(TROOP_AT, "outside Orgrimmar's gate: the Skeletal Trooper's spawn (SHEET 1.2)"), "FALLBACK, setup: the hop to the gate"), w(8)] + pick_unit(N_TROOP) + aiinfo_read(N_TROOP)
    # the lead stays a GM: a player at the gate is the pack's victim at once, and a unit already fighting him would run
    # its timers from that fight; each step turns GM off right before its own pull
    acts += [CLEAR, w(0.5), mark("su")]
    chk = [E("Event 80: ", "chat", after="ev0", before="ev0e", mn=1, premise=True, quote="G2: `.event 80` answers (the premise: the event is known)"),
           F(" [active]", "chat", after="ev0", before="ev0e", premise=True, quote="G2: event 80 is not running before the card (the card holds its clock)"),
           E(" [active]", "chat", after="ev1", before="ev1e", mn=1, quote="G2: event 80 is active after `.event start 80`"),
           E("seen %d hp" % TROOP, "wire", after="ev", within=25, mn=1, quote="L4: the Skeletal Trooper 16438 stands at the gate while event 80 runs (`gec`)"),
           E("seen %d hp" % SPIRIT, "wire", after="ev", within=25, mn=1, quote="L4: the Spectral Spirit 16437 stands at the gate while event 80 runs (`gec`)"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the Mode steps)"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, event 80 started, the hop to Orgrimmar's gate, the Trooper and the Spirit seen, the AI class read, GM off", acts, chk, control=True, timeout=200)

    def trooper_c(ATTK):
        return [wire("p", ATTK, "spell 589 by %d" % TROOP, 14, 16.5, "L3: Shadow Word: Pain 589 at 15 s in a+14..a+16.5 (`en:789-840`)"),
                wire("p", ATTK, "spell 589 by %d" % TROOP, 44, 46.5, "L3: and 30 s later in a+44..a+46.5"),
                wire("p", ATTK, "spell 28265 by %d" % TROOP, 117, 124, "L3: Scourge Strike 28265 at 120 s in a+117..a+124")]

    a, c = low_step(N_TROOP, TROOP, N_TROOP, "L3", None, trooper_c, 126)
    trooper = tagged(Step("Trooper", "Trooper: Spirit Particles, Shadow Word: Pain twice, Scourge Strike at two minutes (L3)", a, c, timeout=260), "1")

    def spirit_c(ATTK):
        return [cast_forbid(SPIRIT, "L2: the Spectral Spirit casts nothing in a..a+30, melee only (`en:851-881`; its melee and its emotes are not casts)")]

    a, c = low_step(N_SPIRIT, SPIRIT, N_SPIRIT, "L2", None, spirit_c, 30)
    spirit = tagged(Step("Spirit", "Spirit: Spirit Particles and no cast in the first half minute (L2)", a, c, timeout=100), "2")

    def apparition_c(ATTK):
        return [wire("p", ATTK, "spell 28265 by %d" % APPAR, 117, 124, "L1: Scourge Strike 28265 at 120 s in a+117..a+124 (`en:892-933`)"),
                cast_forbid(APPAR, "L1: the Spectral Apparition casts nothing but Scourge Strike (its own lines are barred by `without`; its melee is not a cast)",
                            without=["spell 28265 by %d" % APPAR, "start 28265 by %d" % APPAR])]

    a, c = low_step(N_APPAR, APPAR, N_APPAR, "L1", None, apparition_c, 126,
                    go_acts=[say(go(APPAR_AT, "the Spectral Apparition's spawn (SHEET 1.2)"), "FALLBACK, L1: the hop to the apparition"), w(5)])
    appar = tagged(Step("Apparition", "Apparition: Spirit Particles, Scourge Strike at two minutes, no other cast (L1)", a, c, timeout=260), "3")
    rest = restore_80(False)
    steps = aiinfo_class_steps("SkeletalTrooperAI", "the Trooper") + [trooper, spirit, appar, rest]
    return setup, steps


# ==== the cards
TRASH_CAMP = ("n/a", "the camp's thirty soldiers are the scenery of the card, not a trash to clear: the lead is a GM or on god mode, the judged part reads the shard, the engineers, the Shadow and the soldiers' own casts by entry, and the shard's end takes every soldier with it")
TRASH_EV80 = ("n/a", "no fight on the way: the lead hops to the spot, the units of event 80 are friendly (the Argent Dawn) or are pulled one at a time by a GM push on a unit with a 500000 pool (the low-level Scourge)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2 / local, mod-event-naxxramas loaded: the module's scripts) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) is the world proof (W2), judged by two steps: Mode C++ wants the script's class and Mode rows wants CreatureEventAI (and not the script's class); each is expect-failed on the other mode's worlds. "
    "The rows are the package nc-rows (update 20261119140000: the module's behaviour as rows, its defects copied): a rows run red where the C++ run is green is a rows defect (SHEET 1.12), and that red is the finding: the two Mode steps carry an `expect_fail` by mode, no behaviour step does and no clause is softened for it. "
    "Module defects (SHEET 8.2 items 1-4) are NOT expect-failed: the card asserts the intended behaviour, and the clause quote names the defect, so a red clause on the C++ run is the finding. "
    "The one bridge: where a card reads Soul Revival 28681 on the lead, that clause stands alone in the step Soul Revival, expect-failed on every world of both modes: no world can hold it until the core can aim 28681 at a player (SHEET 8.2 item 11, D16, the core need NX-SOULREV). "
    "Setup is the shortest legal way to the subject (GM commands, a hop, god mode); the clicks, the follows and the gossip are a player's, GM off. Spawns and despawns are read after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "The `.npc info`, `.npc aiinfo`, `.list auras`, `.event` and `.variable` lines are the core's strings; the gossip is read as the client shows it (option texts, page text). A distance (\"within 10 yd of the circle\") is not a substring of the wire log: where the card can stand at the centre it is judged by `.npc near <r>` (the core lists every creature within r yd of the lead, temporary summons included), counted per entry by the card's Lua into a `nx nr<tag> e<entry>=<n> kinds=<k> sum=<s> end` line. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. ")

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party, covers, trash):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party, self.covers = setup_why, header, expect_fail, party, covers
        self.trash, self.trash_why = trash
        self.timeout = timeout_of(est)


def add(cid, group, title, built, est, setup_why, header, party, covers, trash):
    """`est` is the card's own time in seconds (the waits and holds of every step, with the reads' lags)."""
    setup, steps = built
    CARDS.append(Card(cid, group, title, finish(setup, steps), est, setup_why, header, expect_fail_for(steps), party, covers, trash))


NEEDS_KNOBS = ("clock", "trace_toggle", "timescale", "roll", "pick", "castfail", "rows_edit")


def needs_map(c):
    maps = set()
    for st in c.steps:
        for d, _ in st.actions:
            s = d.get("say")
            if isinstance(s, str) and s.startswith(".go xyz "):
                p = s.split()
                if len(p) >= 6 and p[5].isdigit():
                    maps.add(int(p[5]))
    if maps:
        return sorted(maps)[0]
    return 1 if c.cid == "nx-initiate" else 0


def needs_of(c):
    knobs, texts = set(), []
    reload = exclusive = False
    for st in c.steps:
        for d, _ in st.actions:
            for key in ("say", "lua", "console"):
                v = d.get(key)
                if isinstance(v, str):
                    texts.append(v)
    for s in texts:
        if ".debug timescale" in s:
            knobs.add("timescale")
        if ".debug clock" in s or ".lab clock" in s:
            knobs.add("clock")
        if ".lab roll force" in s:
            knobs.add("roll")
        if ".lab pick force" in s:
            knobs.add("pick")
        if ".lab castfail" in s:
            knobs.add("castfail")
        if any(x in s for x in (".trace on", ".trace off", ".trace dir", ".trace toggle")):
            knobs.add("trace_toggle")
        if ".reload" in s or s.strip().startswith("reload "):
            reload = True
        if ".event start" in s:
            knobs.add("clock")
    if knobs or reload:
        exclusive = True
    return {"map": needs_map(c), "instanced": False, "module": "mod-event-naxxramas", "exclusive": exclusive,
            "knobs": [k for k in NEEDS_KNOBS if k in knobs], "two": "Two" in (getattr(c, "companion", []) or []),
            "reload": reload}


def needs_lines(c):
    n = needs_of(c)
    return ["[needs]", "map = %d" % n["map"], "instanced = %s" % tv(n["instanced"]),
            "module = %s" % jstr(n["module"]), "exclusive_world = %s" % tv(n["exclusive"]),
            "knobs = %s" % tv(n["knobs"]), "needs_two_bot = %s" % tv(n["two"]),
            "reload = %s" % tv(n["reload"]), ""]


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Naxxramas-Opening/nx_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Naxxramas-Opening/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2 / local, the world with mod-event-naxxramas loaded. Rows run: i3 / w1, the world with the module not loaded and the nc-rows package applied.")
    L.append("# Plays like a player: the follows, the clicks and the gossip; GM only for the setup (`.gm`, `.god`, `.go` to the place, the event) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.list auras`, `.event`, `.variable`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L += needs_lines(c)
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "nx"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Naxxramas-Opening"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Naxxramas-Opening"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-naxxramas/", "trt:crates/trt/"]:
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


NOT_WITH_80 = ("NOT WITH: sx-sw-horror and sx-uc-horror (the Scourge Invasion cards that also start event 80), nor another card of this folder that holds event 80, nor a second run of this card on the same world: "
               "ALONE ON ITS WORLD (--trt-owns-world) for the event 80 clock (a global state: the Argent Dawn of three capitals and 265 low-level Scourge stand while it runs); its `.event start 80`, `.event stop 80` and `.event 80` lines are world-wide GM commands, which a run under a lease refuses at Setup. ")
NOT_WITH_CAMP = ("NOT WITH: a second run of this card, nor nx-camp / nx-doom on the same world at the same minute (they share the Blasted Lands spot, the circle lasts 900 s and the nearest circle wins). "
                 "The card changes no world-wide state (no event clock, overlay, time, restart or module switch). ")
LEAD_A = "Lead faction: One (Alliance): "
LEAD_H = "Lead faction: Orko (Horde): "
RESTORE_CAMP = ("WHAT THE RESTORE UNDOES: the summoned shard (`.npc delete` on a temporary summon only, never a DB creature) and with it its thirty soldiers; the circle ends by itself after its 900 s (a `.gobject tmpadd` spawn; no read can prove it, it is named). "
                "What stays: god mode (the linter refuses `.god off` outside a card about the lead's death). ")


def build_all():
    s, st = card_camp()
    add("nx-camp", "Alliance", "Naxxramas opening: a hand-built camp, 30 soldiers, the lethal push, the engineers' heal back (W2, S1, S2, S7, S10, X2)", (s, st), 300,
        "the fixed cost of the run: god mode, the hop to the Blasted Lands spot, the circle and the stand 8 yd off, the record armed",
        [LEAD_A + "the camp spot is the Blasted Lands (Nethergarde's), the Scourge are hostile to both factions. Measures W2, S1, S2, S7, S10 and X2 (SHEET 5.1: Setup, Camp, Mode C++, Mode rows, Damage, Heal back, Restore). ",
         NOT_WITH_CAMP + RESTORE_CAMP,
         "THE CAMP is built by hand with no database write: a temporary circle `.gobject tmpadd 181227 900` at the spot, the lead 8 yd east of it, `.npc summon 16136` (SHEET 1.2). The lead is a GM for the Camp step and goes GM off at the Damage step (god mode stays): the shard then holds the lead on its threat list from the pushes on, so it stays in combat and its out-of-combat regeneration (a third of its health every 2 s) does not run into the heal reads; the soldiers attack the lead, which nothing judged depends on. "
         "THE HEAL BACK reads the shard's exact health with `.npc info` right after the lethal push, at d+14 and at d+24, each timed at its reply, and judges the rise per second between two reads (50 to 70: four engineers at 15 a second); it polls `.npc info` every 2 s from d+26 until the shard is entry 16136 again (about 56 s), at most 60 s, and judges the time to it (70 s, 72 with the poll). ",
         "PLACES: S1's 35 yd and the pair of entries are judged by `.npc near 35` 1 s after the summon (the lead stands where the shard was summoned); S7's 10 yd by `.npc near 10` with the lead hopped onto the circle. Open check 6.6 (the damaged shard's own regeneration 3) is not separable here: a rise above 70 a second with r printed is its answer. About 3 min (the card's timeout keeps the margin). "],
        "One", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16136,16172,16230,16141,16298,16299"], TRASH_CAMP)

    s, st = card_doom()
    add("nx-doom", "Alliance", "Naxxramas opening: the engineers' runes, the Shadow of Doom, the camp's end (W2, S2, S7, S11, X1, X4, X7, X8)", (s, st), 330,
        "the fixed cost of the run: god mode, the hop to the Blasted Lands spot, the circle, a shard with its soldiers, the AI read, GM off",
        [LEAD_A + "the camp spot is the Blasted Lands (Nethergarde's), the Scourge are hostile to both factions. Measures W2, S2, S7, S11, X1, X4, X7 and X8 (SHEET 5.1: Setup, Mode C++, Mode rows, Damage, Runes and Fight, Kill, Restore). ",
         NOT_WITH_CAMP + "The soldiers attack the lead from the GM-off on: god mode stays on and the judge reads only the shard, the engineers and the Shadow. " + "WHAT THE RESTORE UNDOES: Soul Revival 28681 (`.unaura`), the eight runes (the option takes them; the Restore reads the bag scan 0); the Shadow and every engineer are dead, the shard and its soldiers are gone by the card's own kill. Nothing else: no event, no quest, no database row. ",
         "SHEET POINTS NOT FOLLOWED: (1) Runes and Fight are one step (a window counted from the Shadow's own first sight cannot be read from a mark another step set), and X7 is anchored on the Shadow's first `seen` (the Shadow attacks at once, within a second of it) instead of its first swing; "
         "(2) the Kill damages the shard AGAIN first (`.damage 3356`, `.damage 100`): in the two minutes of the Fight the remaining engineers heal the shard back to 16136 and go (SHEET gap: 5.1 does not say what the Kill finds), so four new engineers come and are the defenders to kill; "
         "(3) the Shadow and the engineers are killed with `.die` one at a time (the Shadow's 53724 hp are not worn down); an engineer's corpse the pick finds (the one the option killed, then each one killed) is removed with `.npc delete`, because TargetByName takes the nearest of the name, corpses included. The Kill's premise is the shard back at 16136 before its second push. X7 is watched to a+124. About 4.5 min. ",
         "NOT PLAYED: the Shadow's place within 5 yd of the engineer (X4): the Shadow chases the lead from its summon, so a `.npc near` read after it would count a Shadow already on the move; the lab reads the `seen` line's position against the engineer's. The loot recipient (the Shadow is killed by `.die`, no loot is judged). "],
        "One", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16136,16172,16230,16143,16141,16298,16299", "sql:world.item_template:22484"], TRASH_CAMP)

    s, st = card_adds()
    add("nx-adds", "Alliance", "Naxxramas opening: the Ghoul Berserker, the Spectral Soldier, the Skeletal Shocktrooper, the zap, the death without a circle (W2, S2, S5, S8, S11, T1-T4)", (s, st), 240,
        "the fixed cost of the run: god mode, the second Blasted Lands shard point, a shard with its soldiers, the AI read, a stand 80 yd west, GM off",
        [LEAD_A + "the camp spot is the Blasted Lands (Nethergarde's), the Scourge are hostile to both factions. Measures W2, S2, S5, S8, S11, T1, T2, T3 and T4 (SHEET 5.1: Setup, Mode C++, Mode rows, Ghoul, Soldier, Shocktrooper, Kill, Restore). ",
         "NOT WITH: a second run of this card on the same world; the card uses its own spot (a core shard point 283 yd from the first, no circle within 50 yd), so nx-camp and nx-doom may run beside it. The card changes no world-wide state. "
         "WHAT THE RESTORE UNDOES: Soul Revival 28681 (`.unaura`, read); the three summoned soldiers are killed in their steps, the shard died by the card's own Kill and took its thirty soldiers with it. ",
         "THE STAND is 80 yd west of the shard (not the SHEET's 60), 81.4 yd in 3D with the slope: the shard's soldiers stand 10-30 yd out and wander 20, so 60 yd is inside their pull; 80 yd is outside it and inside both the soldier's FindNearestCreature 100 yd and Zap Crystal's 100 yd range (open check 6.7: a red zap clause with no zap line would be its answer). "
         "THE ADDS are summoned at the lead's feet and attack at once; each window is counted from its own first `target <entry> -> player` line (a summon's attack start goes out before its create block), a = that line; the push `.damage 1` only starts the lead's combat. The ghoul is pushed to 15 per cent of its maximum (sized from its `.npc info` health) after a+19.5 and its Enrage is read in 1.5 s. The Setup clears the stand's hostile wildlife (the server's clear, r 60, before the shard is summoned): a wild beast that took a summon first ran its timers on itself. ",
         "MODULE DEFECTS named by clauses: item 3 (the soldier's shout 27579 is a Sunder Armor on itself) in the Soldier step, item 4 (Soul Revival twice) in the Kill step. NOT PLAYED: the 30 soldiers' own fight. About 2.5 min. "],
        "One", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16136,16172,16141,16298,16299"], TRASH_CAMP)

    s, st = card_paladin()
    add("nx-paladin", "Alliance", "Naxxramas opening: the Argent Dawn Paladin's gift and the emissary's whole tree in Stormwind (W2, G2, R1, R4, R5, A1-A7)", (s, st), 330,
        "the fixed cost of the run: god mode, event 80 started, the hop to the Paladin in Stormwind, the AI read, GM off",
        [LEAD_A + "the Alliance giver and emissary stand in Stormwind. Measures W2, G2, R1, R4, R5 and A1-A7 (SHEET 5.1: Setup, Mode C++, Mode rows, Giver, Emissary, Restore). ",
         NOT_WITH_80,
         "WHAT THE RESTORE UNDOES: the Lesser Mark of the Dawn (the count before the gift is kept; `.additem 23194 -N` takes the gift off; the bag read proves it), event 80 (`.event stop 80`; it does not stick: core note 2, so `.event 80` is read 150 s later and stopped again if it runs, the last read is judged). ",
         "R2 (the tiers 2 and 3) and A9 (the zone counts) are not played (SHEET 3: a characters-DB write, every zone count 0 while event 17 is off). A6's number is judged: the page's \"We have won N battles\" against a `.variable 14` read right before it (the client fills `$2219W` from world state 2219, which the hello sends as variable 14). About 4.5 min, 150 s of it the Restore's wait. "],
        "One", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16395,16285", "sql:world.game_event_creature:80", "sql:world.item_template:23194"], TRASH_EV80)

    s, st = card_initiate()
    add("nx-initiate", "Horde", "Naxxramas opening: the Argent Dawn Initiate's gift and the messenger's tree in Orgrimmar (W2, G2, R1, R3, R4, R5, A1, A6)", (s, st), 300,
        "the fixed cost of the run: god mode, event 80 started, the hop to the Initiate in Orgrimmar, the AI read, GM off",
        [LEAD_H + "the Horde giver and messenger stand in Orgrimmar. Measures W2, G2, R1, R3, R4, R5, A1 and A6 (SHEET 5.1: Setup, Mode C++, Mode rows, Initiate, Messenger, Restore). ",
         NOT_WITH_80,
         "R3 (module defect 1, `_alliance` uninitialised) is read as the Initiate's entry at s, s+5 and s+10: 16384 each time. Undefined behaviour may pass by chance, so a green run proves nothing about it; the C++ run records the three entries either way. "
         "WHAT THE RESTORE UNDOES: as nx-paladin (the Mark count, event 80 read 150 s after the stop and stopped again if it runs). R2 and A9 are not played; A6's number is judged as in nx-paladin. About 4 min, 150 s of it the Restore's wait. "],
        "Orko", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16384,16359", "sql:world.game_event_creature:80", "sql:world.item_template:23194"], TRASH_EV80)

    s, st = card_low()
    add("nx-low", "Horde", "Naxxramas opening: the low-level Scourge outside Orgrimmar, Trooper, Spirit and Apparition (W2, G2, L1-L4)", (s, st), 560,
        "the fixed cost of the run: god mode, event 80 started, the hop to Orgrimmar's gate, the AI read, GM off",
        [LEAD_H + "the low-level Scourge stand outside Orgrimmar's gate. Measures W2, G2, L1, L2, L3 and L4 (SHEET 5.1: Setup, Mode C++, Mode rows, Trooper, Spirit, Apparition, Restore). ",
         NOT_WITH_80,
         "EACH UNIT is pulled alone: it is picked by name, given a 500000 pool (the gate's guards would kill it in the two minutes) and pushed with `.damage 1`; the lead never swings. The unit's windows are counted from its own `attack start by <entry> on player` line. "
         "The Spirit's no-cast and the Apparition's only-Scourge-Strike clauses forbid any line `... by <entry> ` other than the attack lines (the spell lines of the wire carry `by <entry>`). "
         "WHAT THE RESTORE UNDOES: event 80 (read 150 s after the stop, stopped again if it runs; the three units are DB spawns of the event and go with it). About 9 min: the Trooper and the Apparition each wait the two minutes of Scourge Strike and the Restore waits 150 s, so the card asks 880 s, over the run's default cap of 600: run it with `--timeout 880`. "
         "Each unit's step has a premise that the unit is out of combat before the pull (UnitAffectingCombat): a gate guard already on it would have started its timers. "],
        "Orko", ["modules/mod-event-naxxramas/", "sql:world.creature_template:16438,16437,16423", "sql:world.game_event_creature:80"], TRASH_EV80)


def main():
    build_all()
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
