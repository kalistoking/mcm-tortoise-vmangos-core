#!/usr/bin/env python3
"""Wailing Caverns cards: the generator (the Deadmines pilot's way, test-cases/README.md).

    python -I wc_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I wc_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (the audit sheet; its row ids I1.., EC1.., N1.., MU1.., CO1.., PY1.., AN1.., SE1.., SK1.., VE1.., VA1..,
ZA1.. and D1.. are cited in the card text; section 5.1 is this script's spec, section 8.1 says what was built and what was not).

World convention (2026-11-01): ONE card per mechanic, run twice by the lab, the
same file: on a C++ world (mod-wailing-caverns loaded; i1, i2) and on a rows world (the module not loaded, both as_rows files applied;
i3, w1). The world picks the mode; the card neither cleans nor switches it, has no clean/restore SQL, no `[env] d6` pin and no `c`
twin. The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect.

Every card is independent: its own setup, its own instance (out, `.instance unbind 43`, a hop by `.go creature`). A card plays like a
player: the GM commands are setup and reads only, each marked `# FALLBACK`, and none goes past a shut door (the dungeon has none on
these paths). The fixed rows behaviour of the wc-rows package (trt da18e76b, `Claude outputs/d6-wip/wc-rows/README.md`: its D1-D4,
named "wc-rows D1".. in the headers so that they do not clash with the SHEET's own D-list) is tested by the same clauses on both worlds.
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Wailing-Caverns"
GENERATED_BY = "core:test-cases/Wailing-Caverns/wc_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "wc_floor.tsv"), "test-cases/Wailing-Caverns/wc_cards.py", check=CHECK_ONLY)
DIRTY = []  # files that would change (for --check)


# ---------------------------------------------------------------- TOML writing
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
               "anchor_plus", "within", "before", "min", "max", "premise", "per_unit", "quote"]


def ordered(d):
    keys = [k for k in CHECK_ORDER if k in d] + [k for k in d if k not in CHECK_ORDER]
    return {k: d[k] for k in keys}


# ---------------------------------------------------------------- actions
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


def shot(n, c=None):
    return A({"shot": n}, c)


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


def click(guid, c=None):
    return A({"click": guid}, c)


def click_object(guid, c=None):
    return A({"click": {"object": guid}}, c)


def esc(name):
    return name.replace("'", "\\'")


def pick(name, every=1, mx=8):
    """Select a unit as a player (GM off): re-pick until it is the target."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8):
    """Select a living unit of that name as a player (GM off): a corpse of the same name is passed over."""
    n = esc(name)
    return until("TargetByName('%s', true) if UnitIsDead('target') then return false end return UnitName('target') == '%s'" % (n, n),
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def gm_pick(name):
    return lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % esc(name),
               "a GM pick, used by dot-commands only")


# ---------------------------------------------------------------- checks
def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False):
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
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, without=None,
      before=None, premise=False):
    d = {"forbid": text}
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
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def EC(spell, entry, quote, **kw):
    """A cast by a creature: the cast start, or the cast itself for an instant spell (the RFK idiom)."""
    return E("start %d by %d" % (spell, entry), any_=["spell %d by %d" % (spell, entry)], quote=quote, **kw)


def EYES(shot_name, quote):
    return {"eyes": shot_name, "quote": qt("E", quote)}


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


# ---------------------------------------------------------------- steps and cards
class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


class Card:
    def __init__(self, cid, group, title, steps, est, covers, world, header=None, timeout=None, trash=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.covers, self.world = est, covers, world  # world: "both" | "any"
        self.header = header or []
        self.timeout = timeout
        self.trash = trash  # None = "n/a" (the card plays at one spot); else the reason it clears its spot


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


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


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Wailing-Caverns/wc_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Wailing-Caverns/SHEET.md (rows of section 1 are cited in the quotes).")
    world = {"both": "ONE CARD, RUN TWICE: on a C++ world (mod-wailing-caverns loaded; i1, i2) and on a rows world "
                     "(the module not loaded, both as_rows files applied; w1, also i3). The world picks the mode and names it. "
                     "The Windows share: the rows run plays on w1, the C++ runs on i1/i2.",
             "any": "Either world: the same rows run on both (no C++ script is bound to these units), the card reads no state the module "
                    "changes. The Windows share: the rows run plays on w1, the C++ runs on i1/i2."
             }[c.world]
    for ln in wrap_comment("# ", world):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md, D-list).")
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % (c.timeout or timeout_of(c.est)))
    if c.trash:
        L.append('trash = "clear"')
        L.append("trash_why = %s" % jstr(c.trash))
    else:
        L.append('trash = "n/a"')
        L.append("trash_why = %s" % jstr("the card plays at one spot, the pack on the way is not touched (the party is god and stays out of reach of the trash)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Wailing Caverns"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append("dungeon = %s" % jstr("Wailing Caverns"))
    L.append("depends = [")
    for dp in ["core:modules/mod-wailing-caverns/", "rows:Wailing Caverns", "trt:crates/trt/"]:
        L.append("  %s," % jstr(dp))
    L.append("]")
    L.append("")
    if any(isinstance(a[0], dict) and a[0].get("mark") == "ai" for st in c.steps for a in st.actions):
        L.append("[preconditions]")
        L.append("lab = false")
        L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    needs = {"map": 43, "instanced": True}
    if any(cv.startswith("modules/") for cv in c.covers):
        needs["module"] = "mod-wailing-caverns"
    needs.update({"exclusive_world": False, "knobs": [], "reload": False, "needs_two_bot": False})
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d:  # a shot is read through the mark of the same name (`eyes` names a mark)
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
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    kept = [r for r in rows if r[0] not in mine]
    # only my rows are placed: each goes after the last row whose (dungeon, group, id) is not greater; no other row moves
    for c in sorted(cards, key=lambda c: (DUNGEON, c.group, c.cid)):
        key = (DUNGEON, c.group, c.cid)
        at = 0
        for i, r in enumerate(kept):
            if (r[1], r[2], r[0]) <= key:
                at = i + 1
        kept.insert(at, [c.cid, DUNGEON, c.group])
    text = nl.join([head] + ["\t".join(r) for r in kept]) + nl
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


# ---------------------------------------------------------------- shared play blocks
# A spell for `.damage`'s spell form: Smite (Rank 1), holy. A GM hit in that form opens no swing of One's (the RFK / Deadmines lesson:
# the plain `.damage N` is a melee hit and gives a player with no victim `Attack(target, true)`).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
GPS = "FALLBACK, a GM read: its reply lands in chat inside the windows below, so the silence there is read, not assumed"
LINE_ATT = "attack start by %d on player"
OUTSIDE = FLOOR.go(1, -4708, -3727, 54, "OUTSIDE")  # outside Wailing Caverns (a35's point on map 1, z 54 was 0.61 yd under the floor 54.61, FD2): leaves the instance
MAP_ID = 43


def pull(name, entry, mk="p0", wait=8, since=None):
    """`since`: a mark before the pull from which the attack start is looked for -- a boss One lands on takes One at `.gm off`,
    before any pull. The pull is GM_HIT, a spell hit: One does not swing unless a card holds melee."""
    return [pick(name), w(0.5),
            mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"
                if since else "FALLBACK: the pull is a GM hit; the boss comes to One"),
            wait_for("wire", LINE_ATT % entry, wait, after=since or mk)]


def kill(name, entry, mk, wait=10):
    return [pick(name), w(0.5),
            mark(mk),
            say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def hp_to(name, pct, mk_before, mk_reached, dmg=800):
    """Hit with .damage every 2 s until the unit is under pct %; the loop's mark is the moment it is (the poll AFTER the crossing
    hit: a clause that waits for an effect of the crossing reads it from the mark of the stage BEFORE, the BFD gate lesson)."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=".damage %d" % dmg)]


def gated_dmg(gate, threshold, max_hp, margin=1.0):
    """The biggest `.damage` step that, from any HP at or above `gate` %, ends above `threshold` % (by `margin` points): the
    gate's mark then always falls before the HP trigger it guards."""
    dmg = int((gate - threshold - margin) * max_hp / 100) // 50 * 50
    assert 0 < dmg * 100.0 / max_hp < gate - threshold - margin + 1e-9, (gate, threshold, dmg)
    return dmg


def gm_kill(name, mk_before=None, mk_after=None, hold=2):
    """A GM kill of a unit by name: the selection is made and waited for first (a Lua `.damage` goes to the OLD selection, the a44
    lesson), the `.damage 30000` is sent every second until the client sees the corpse. `mk_before` is set before the loop (a window
    that waits for a death's chat line starts there: the `mk_after` poll comes after the line)."""
    n = esc(name)
    acts = []
    if mk_before:
        acts.append(mark(mk_before))
    acts += [lua("ClearTarget() TargetByName('%s', true) return 'asked'" % n), w(1),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                   "return (UnitName('target') == '%s' and UnitIsDead('target')) and true or false" % (n, n, n),
                   every=1, mx=15, mk=mk_after, sayc=".damage 30000", face=True,
                   c="FALLBACK: the kill is a GM hit, the selection proven by the loop first (a Lua .damage hits the old selection)"),
             w(hold)]
    return acts


def kill_nearby(names, ticks=16, c="FALLBACK, setup: the neighbours die to GM hits, so the boss alone is pulled"):
    """GM-kill the named neighbours standing beside a boss (TargetNearestEnemy skips corpses). Two phases a tick pair apart because
    the server's selection follows the client's a frame late: pick, then read and hit."""
    cond = " or ".join("UnitName('target') == '%s'" % esc(n) for n in names)
    code = ("if trtK == 1 then trtK = 0 if (%s) and not UnitIsDead('target') then SendChatMessage('.damage 50000', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % cond)
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"), until(code, every=0.7, mx=ticks, c=c), w(1), clear_target()]


def slot_read(n, mk):
    return [mark(mk), say(".debug instancedata %d" % n), w(2)]


def slot_check(n, v, mk, quote, within=4):
    return E("Instance data %d = %d" % (n, v), "chat", after=mk, within=within, mn=1, quote=quote)


def leave_and_unbind(mk_out):
    return [say(OUTSIDE, "FALLBACK, setup: out of the instance"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk=mk_out),
            say(".instance unbind %d" % MAP_ID, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10)]


def unbind_check(mk_out, where="the entry"):
    return E("instances unbound: ", "chat", after=mk_out, within=12, mn=1, premise=True,
             quote="the unbind answered from outside the instance: %s is a new instance; otherwise the card cannot judge" % where)


# ---------------------------------------------------------------- the player's Lua (from a44 / a36k4)
WC_LUA = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtfollow(line, hop) if line and trtheard(line) then return true end "
    "if UnitName('target') ~= 'Disciple of Naralex' then ClearTarget() TargetByName('Disciple of Naralex', true) return false end "
    "if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end FollowUnit('target') return false end "
    "function trtgossip() local o = { GetGossipOptions() } local i = 1 local n = 0 while i <= table.getn(o) do n = n + 1 "
    "if string.find(tostring(o[i]), 'Let the event begin', 1, true) then SelectGossipOption(n) return 'chosen=' .. n end i = i + 2 end "
    "return 'chosen=none' end return 'helpers'")


def gossip_read(tag):
    """The options and the text of the open gossip frame (a36k4's read). The text is printed as its first 200 and its last 240 characters,
    line breaks as spaces: the Disciple's offer (broadcast 2660, about 490 characters) names the Fanglords near its end."""
    return ("local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
            "local t = string.gsub(tostring(GetGossipText()), '%%s+', ' ') "
            "return '%s options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -240)" % tag)


GOSSIP_OPEN = "return GossipFrame:IsVisible() and GetGossipText() ~= nil"


def sel_disciple():
    return lua("ClearTarget() TargetByName('Disciple of Naralex', true) return 'sel '..tostring(UnitName('target'))")


def stick(item, tag):
    return ("for b=0,4 do for s=1,GetContainerNumSlots(b) do local l=GetContainerItemLink(b,s) if l and string.find(l,'item:%d:') "
            "then UseContainerItem(b,s) return '%s=used' end end end return '%s=no item'" % (item, tag, tag))


def near_read(tag, name, key=None):
    """Is a living unit of that name within 28 yd: `<tag> <key>=alive|none` (the pick, a frame, then the read)."""
    n = esc(name)
    return [lua("ClearTarget() TargetByName('%s', true) return 'ask'" % n), w(0.5),
            lua("return '%s %s='..((UnitName('target') == '%s' and not UnitIsDead('target') and CheckInteractDistance('target', 4)) and 'alive' or 'none')"
                % (tag, key or name, n)), w(0.5)]


# ---------------------------------------------------------------- the four lords (pool 10004: Anacondra has four spawns, one exists)
ANA_SPAWNS = (27366, 1177978, 1177979, 1177980)
ANA_DRUIDS = (1177981, 26252, 18687, 27350)  # the Druid of the Fang beside each of her four spawns, in the same order
COBRAHN, PYTHAS, SERPENTIS = 27380, 87107, 38148
ANA_FIND = ("if UnitName('target') == 'Lady Anacondra' and CheckInteractDistance('target', 4) then return true end "
            "if trtAT == 0 then trtAT = 1 TargetByName('Lady Anacondra', true) return false end "
            "trtAT = 0 trtAi = trtAi + 1 if trtAi > 4 then trtAi = 1 end "
            "local g = {%d, %d, %d, %d} SendChatMessage('.go creature ' .. g[trtAi], 'SAY') return false" % ANA_SPAWNS)
ANA_GUIDS = "local g = {%d, %d, %d, %d}" % ANA_SPAWNS
DRUID_GONE = ["gone 3840 [0xf130000f00%06x]" % g for g in ANA_DRUIDS]  # the wire's form of the four Druids' guids
ANA_LINE = ["anacondra=%d" % g for g in ANA_SPAWNS]


def ana_land():
    """Anacondra's pooled landing (pool 10004, max 1; the four spawns are all hers): the spawns are tried in turn until she is picked
    within 28 yd -- a pick takes a frame, so one pass picks and the next reads it or ports on (the BFD Lorgus finder, four spawns).
    Prints `anacondra=<spawn guid>`."""
    return [lua("trtAi = 1 trtAT = 0 ClearTarget() return 'anacondra: spawn 1 of 4'", "the finder's state"),
            say(".go creature %d" % ANA_SPAWNS[0], "FALLBACK, setup: Anacondra's first spawn of four (pool 10004); no door stands between the entrance and any of them"),
            w(8),
            until(ANA_FIND, every=4, mx=14,
                  c="FALLBACK, setup: not picked near here, the next spawn of pool 10004 (a `.go creature` sent from the Lua)"),
            w(1),
            lua(ANA_GUIDS + " if UnitName('target') == 'Lady Anacondra' then return 'anacondra=' .. g[trtAi] end return 'anacondra=none'",
                "which of her four spawns she is on")]


def ana_check(after, within=80):
    return E(ANA_LINE[0], "lua", any_=ANA_LINE[1:], after=after, within=within, mn=1, premise=True,
             quote="Lady Anacondra is picked within 28 yd at one of her four spawns (pool 10004); otherwise cannot judge")


def lord_hop(guid, name, mk_before=None, mk_after=None, why=None, hold=2):
    return [say(".go creature %d" % guid, "FALLBACK, setup: %s" % (why or "the lord's room; no door stands between")), w(8)] + gm_kill(name, mk_before, mk_after, hold)


LORD_YELL = "assaulted our lair"
WAKE_YELL = "Naralex can be awakened"

# ---------------------------------------------------------------- the world: it picks the mode, the card only reads it
AI_DISC = [("A", "npc_disciple_of_naralexAI", ["CreatureEventAI"],
            "the Disciple runs the module's escort class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]
AI_ECTO = [("A", "EvolvingEctoplasmAI", ["CreatureEventAI"],
            "the Ectoplasm runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]
DISCIPLE = (".go creature 18675", 3678, "Disciple of Naralex", "into Wailing Caverns at the Disciple of Naralex")
ECTOPLASM = (".go creature 38117", 3640, "Evolving Ectoplasm", "into Wailing Caverns at an Evolving Ectoplasm")


def setup_step(hop, ai=None, pre_acts=(), more_acts=(), more_checks=(), text=None, land=(), seen_within=20):
    """Setup, a control step: out of the instance, unbound, a new instance by the hop, then (with `ai`) the world read: `.npc aiinfo` at
    the hop's unit proves which world this is. hop: (command, entry, name, why). `land`: actions right after the hop (a pooled unit
    made sure of). `pre_acts`: after `.god on`, before the way out."""
    cmd, entry, name, why = hop
    acts = [mark("s0"),
            say(".gm on"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    acts += list(pre_acts)
    acts += leave_and_unbind("out")
    acts += [mark("in"),
             say(cmd, "FALLBACK, setup: %s" % why), w(8)] + list(land)
    checks = [unbind_check("out"),
              E("seen %d hp" % entry, after="in", within=seen_within, mn=1, premise=True,
                quote="a new instance: the wire's first look at %s at the entry; otherwise cannot judge" % name)]
    if ai is not None:
        acts += [gm_pick(name), w(1),
                 mark("ai"), say(".npc aiinfo"), w(2), shot("aiinfo"), clear_target()]
        checks.append(E("AIName:", "chat", after="ai", within=3, mn=1, premise=True,
                        quote=".npc aiinfo answered for %s; otherwise the world cannot be judged" % name))
        for (k, txt, k2, why2) in ai:
            checks.append(E(txt, "chat", after="ai", within=3, mn=1, any_=k2, premise=True,
                            quote="%s; neither, and the world cannot be judged" % why2))
    acts += list(more_acts)
    checks += list(more_checks)
    t = text or ("a new Wailing Caverns instance at %s%s" % (name, "; .npc aiinfo proves which world this is" if ai else ""))
    return Step("Setup", t, acts, checks, control=True)


def finish(setup, steps):
    """Setup step first; every later step starts with a mark; the world-wide console clause per step."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks)
        st.checks.append(FERR(mk))
        out.append(st)
    return out


CARDS = []


def add(cid, group, title, steps, est, covers, world, header=None, timeout=None, trash=None):
    CARDS.append(Card(cid, group, title, steps, est, covers, world, header, timeout, trash))


COV_BOTH = ["modules/mod-wailing-caverns/", "rows:Wailing Caverns"]
COV_ANY = ["rows:Wailing Caverns (base EventAI, no module line)"]



# ================================================================ wc-warning (I1-I4)
def warning_steps():
    setup = setup_step(DISCIPLE, AI_DISC, text="a new instance at the Disciple of Naralex; .npc aiinfo proves which world this is")
    s1 = Step("First lord",
              "the first of the four lords dies (Lady Anacondra, picked at one of her four spawns): Lord Serpentis, alive, yells the warning once (I1)",
              ana_land() + gm_kill("Lady Anacondra", "k1", "d1", hold=10),
              [ana_check("s1"),
               E("hp- 3671 0/", after="k1", within=25, mn=1, premise=True, quote="Lady Anacondra is dead (the GM hit); otherwise cannot judge"),
               E(LORD_YELL, "chat", after="k1", within=14, mn=1, mx=1,
                 quote="I1: the first death of a lord with Lord Serpentis alive: he yells 'Intruders have assaulted our lair' once (C++ inst:115-152; rows generic 367850 under 10043022)")])
    s2 = Step("Second lord", "the second lord dies (Lord Cobrahn): Serpentis does not yell again (I2)",
              lord_hop(COBRAHN, "Lord Cobrahn", "k2", "d2", hold=6) + [say(".gps", GPS), w(2), mark("e2")],
              [E("hp- 3669 0/", after="k2", within=25, mn=1, premise=True, quote="Lord Cobrahn is dead (the GM hit); otherwise cannot judge"),
               F(LORD_YELL, "chat", after="k2", before="e2",
                 quote="I2: the warning comes once per instance (C++ `Assaulted`; rows slot 6 = 1, cond 10043023); a `.gps` reply lies inside the window")])
    s3 = Step("Serpentis first", "a new instance, Lord Serpentis dies first, then Lord Pythas: neither death warns (I3, I4)",
              leave_and_unbind("out3") + [mark("in3")] +
              [say(".go creature %d" % SERPENTIS, "FALLBACK, setup: Serpentis's room in the new instance"), w(8)] +
              lord_kill_only("Lord Serpentis", "s3a", "d3a", 6) + [say(".gps", GPS), w(2), mark("e3a")] +
              [say(".go creature %d" % PYTHAS, "FALLBACK, setup: Pythas's room"), w(8)] +
              lord_kill_only("Lord Pythas", "s3b", "d3b", 8) + [say(".gps", GPS), w(2), mark("e3b")],
              [unbind_check("out3", "the next entry"),
               E("hp- 3673 0/", after="s3a", within=25, mn=1, premise=True, quote="Lord Serpentis is dead (the GM hit); otherwise cannot judge"),
               F(LORD_YELL, "chat", after="s3a", before="e3a",
                 quote="I4: Serpentis's own death never warns (C++ stores only; rows 367304 calls 367851 only)"),
               E("hp- 3670 0/", after="s3b", within=25, mn=1, premise=True, quote="Lord Pythas is dead (the GM hit); otherwise cannot judge"),
               F(LORD_YELL, "chat", after="s3b", before="e3b",
                 quote="I3: with Serpentis dead no later lord's death warns (C++ `IsAlive` check; rows condition 1000 = IS_ALIVE, SHEET section 6)")])
    return finish(setup, [s1, s2, s3])


def lord_kill_only(name, mk_before, mk_after, hold):
    """The lord's GM kill, with the unit already in reach (the hop was made by the caller)."""
    return gm_kill(name, mk_before, mk_after, hold)


add("wc-warning", "_events", "Wailing Caverns: the lords' warning, once and only with Lord Serpentis alive (I1-I4) [C++ and rows, one card]",
    warning_steps(), 170, COV_BOTH, "both",
    header=["Slots 6 and 7 are not read (SHEET D14: the C++ answers 0 for them, the rows store a value). The Anacondra landing tries her four "
            "spawns (pool 10004) until she is picked; the line `anacondra=<guid>` names the spawn."])


# ================================================================ wc-offer (I5-I8)
def gossip_visit(tag, mk):
    """The player clicks the Disciple, the gossip is read and shot, then closed without choosing."""
    return [say(".gm off"), w(1), say(".gm visible on"), w(1), sel_disciple(), w(1),
            mark(mk), click(18675, "the player clicks the Disciple"),
            until(GOSSIP_OPEN, every=1, mx=10),
            lua(gossip_read(tag)), w(1), A({"face": "target"}), shot(tag), w(1),
            lua("CloseGossip() return 'closed'", "the option is not chosen: the escort is wc-disciple's"), w(2)]


def offer_steps():
    setup = setup_step(DISCIPLE, AI_DISC, text="a new instance at the Disciple of Naralex; .npc aiinfo proves which world this is")
    before = Step("Before", "the Disciple before any lord is dead: his gossip text names the Fanglords still to slay and offers no event (I7)",
                  gossip_visit("g0", "d0") + [say(".gm on", "FALLBACK, setup: the lords' kills are GM hits"), w(1)],
                  [E("g0 options=", "lua", after="d0", within=20, mn=1, premise=True, quote="the Disciple's gossip opened by a click; otherwise cannot judge"),
                   E("Fanglords, have been slain", "lua", after="d0", within=20, mn=1,
                     quote="I7: text 698 before the four are dead ('... the Fanglords, have been slain ...'; the same menu on both worlds)"),
                   F("Let the event begin", "lua", after="d0", within=20, quote="I7: no event option before the four are dead (option 201/0 hidden by condition 3678)")])
    three = Step("Three lords", "Anacondra, Cobrahn and Pythas die: no 'Naralex can be awakened' yet and the event slot stays 0 (I6)",
                 ana_land() + gm_kill("Lady Anacondra", "t1", "d1", hold=3) +
                 lord_hop(COBRAHN, "Lord Cobrahn", None, "d2", hold=3) +
                 lord_hop(PYTHAS, "Lord Pythas", "t3", "d3", hold=4) +
                 [say(".gps", GPS), w(1)] + slot_read(4, "sl3"),
                 [ana_check("s2"),
                  E("hp- 3670 0/", after="t3", within=25, mn=1, premise=True, quote="Lord Pythas, the third lord, is dead; otherwise cannot judge"),
                  F(WAKE_YELL, "chat", after="t1", before="sl3",
                    quote="I6: the Disciple does not cry out before the fourth lord is dead (C++ inst:177-186; rows 10043021); a `.gps` reply lies inside the window"),
                  slot_check(4, 0, "sl3", "I6: the event slot is still 0 with three lords dead")])
    fourth = Step("The fourth", "Lord Serpentis dies, the fourth: the Disciple cries 'Naralex can be awakened!' once and the event slot turns 4 (I5)",
                  lord_hop(SERPENTIS, "Lord Serpentis", "t4", "d4", hold=6) + slot_read(4, "sl4") + [w(4)],
                  [E("hp- 3673 0/", after="t4", within=25, mn=1, premise=True, quote="Lord Serpentis, the fourth lord, is dead; otherwise cannot judge"),
                   E(WAKE_YELL, "chat", after="t4", within=20, mn=1, mx=1,
                     quote="I5: the fourth death: the Disciple yells 'At last! Naralex can be awakened!' once (C++ inst:177-186; rows 367851 under 10043021)"),
                   slot_check(4, 4, "sl4", "I5: the event slot is 4 (SPECIAL), the event offered")])
    after = Step("After", "the Disciple after the offer: his text names the dead Fanglords and the option 'Let the event begin!' stands (not chosen) (I8)",
                 [say(".go creature 18675", "FALLBACK, setup: back at the Disciple"), w(8)] + gossip_visit("g1", "d5"),
                 [E("g1 options=", "lua", after="d5", within=20, mn=1, premise=True, quote="the Disciple's gossip opened by a click; otherwise cannot judge"),
                  E("Fanglords are dead", "lua", after="d5", within=20, mn=1,
                    quote="I8: text 699 after the offer (C++ SetDefaultGossipMenuId 202; rows: wc-rows D1 sets menu 202 on the Disciple at the offer)"),
                  E("Let the event begin", "lua", after="d5", within=20, mn=1, quote="I8: the option 'Let the event begin!' is offered after the offer"),
                  EYES("g1", "I8: the Disciple's second text and the option 'Let the event begin!'")])
    return finish(setup, [before, three, fourth, after])


add("wc-offer", "_events", "Wailing Caverns: the event offered after the fourth lord, the Disciple's gossip before and after (I5-I8) [C++ and rows, one card]",
    offer_steps(), 180, COV_BOTH, "both",
    header=["wc-rows D1 (trt da18e76b): the rows now set menu 202 on the Disciple at the offer (SET_GOSSIP_MENU, as the C++ SetDefaultGossipMenuId) and "
            "the old menu 201 rows are deleted; the client sees text and option only, never the menu id, so I7 and I8 read the same strings on both worlds. "
            "Undecided there, said here: the offer is lost on a restart after the four are dead, on both sides (neither sets menu 202 again); this card "
            "does not restart the world.",
            "The first lord's landing is Anacondra's pooled four-spawn finder (pool 10004)."])


# ================================================================ wc-nightmare (I10, wc-rows D2)
NIGHTMARE_NEAR = ("Deviate Lasher", "Druid of the Fang", "Deviate Venomwing")
FAR_DRUID = (38139, "Druid of the Fang", "far Druid of the Fang")  # 546 yd from Position[3], beyond the 533 yd search cap


PACK_SPOT = ".go xyz -206.6 58.7 -49.4 43"  # the Evolving Ectoplasm 38117's spawn spot: a `.go creature` inside the instance follows his live spot


def nightmare_steps():
    setup = setup_step(DISCIPLE, AI_DISC,
                       more_acts=[say(PACK_SPOT, "FALLBACK, setup: the Ectoplasm's pack at its spawn spot (a Venomwing 13 yd, Lashers 14-23 yd, Druids 15 and 25 yd)"), w(6)],
                       text="a new instance; .npc aiinfo at the Disciple proves the world; then One at the Ectoplasm's pack, GM on, nothing aggroes")
    pre = []
    for nm in NIGHTMARE_NEAR:
        pre += near_read("pre", nm)
    pre += [say(".go creature %d" % FAR_DRUID[0], "FALLBACK, setup: a Druid of the Fang 546 yd from Mutanus's spot (wc-rows D2: beyond the 533 yd grid search)"), w(6)]
    pre += near_read("pre", FAR_DRUID[1], FAR_DRUID[2])
    before = Step("Before", "the nightmare creatures stand: a Lasher, a Druid and a Venomwing at the pack, and a Druid of the Fang far from Mutanus's spot",
                  pre,
                  [E("pre %s=alive" % k, "lua", after="s1", within=40, mn=1, premise=True,
                     quote="a living %s stands within 28 yd of One here; otherwise the later 'none' proves nothing" % k)
                   for k in NIGHTMARE_NEAR] +
                  [E("pre %s=alive" % FAR_DRUID[2], "lua", after="s1", within=40, mn=1, premise=True,
                     quote="a living Druid of the Fang stands at guid 38139; otherwise the far read proves nothing")])
    dies = Step("Mutanus dies", "Mutanus the Devourer is summoned at his spot and dies to a GM hit (slot 5 = 3): the nightmare starts to despawn",
                [say(".go xyz 142.7 254.0 -102.2 43", "FALLBACK, setup: Mutanus's Position[3] (142.7 254.0 -102.2), the spot the escort summons him at"), w(6),
                 say(".npc summon 3654", "FALLBACK, setup: Mutanus is not spawned; the summon runs his template's EventAI (the Halmgar precedent)"), w(3)] +
                gm_kill("Mutanus the Devourer", "m", "md", hold=6),
                [E("hp- 3654 0/", after="m", within=25, mn=1, premise=True, quote="Mutanus is dead (the GM hit); otherwise cannot judge")])
    post = [say(PACK_SPOT, "FALLBACK, setup: back at the pack's spawn spot"), w(8)]
    for nm in NIGHTMARE_NEAR:
        post += near_read("post", nm)
    post += [say(".go creature %d" % FAR_DRUID[0], "FALLBACK, setup: back at the far Druid's spot"), w(6)]
    post += near_read("post", FAR_DRUID[1], FAR_DRUID[2])
    post += [say(".go creature 27368", "FALLBACK, setup: Kresh, who stays"), w(6)] + near_read("post", "Kresh")
    post += [say(".go creature 18675", "FALLBACK, setup: the Disciple, who stays"), w(6)] + near_read("post", "Disciple of Naralex")
    after = Step("After", "the nightmare is gone: the pack's creatures and the far Druid are no longer there; Kresh and the Disciple still are",
                 post,
                 [E("post %s=none" % k, "lua", after="s3", within=80, mn=1,
                    quote="I10: the death of Mutanus despawns every living creature of the nightmare (C++ inst:153-168; rows 1720976 -> 367852): no %s within 28 yd" % k)
                  for k in NIGHTMARE_NEAR] +
                 [E("post %s=none" % FAR_DRUID[2], "lua", after="s3", within=80, mn=1,
                    quote="I10 / wc-rows D2: the Druid of the Fang 546 yd from Mutanus is gone too -- only the rows' second search (from GO 35611) or the C++ map-wide loop reaches it"),
                  E("post Kresh=alive", "lua", after="s3", within=80, mn=1, quote="I10: Kresh stays (the C++ list leaves him out; rows condition 43044 spares 3653)"),
                  E("post Disciple of Naralex=alive", "lua", after="s3", within=80, mn=1, quote="I10: the Disciple stays (faction 250, not despawned)")])
    return finish(setup, [before, dies, after])


add("wc-nightmare", "_events", "Wailing Caverns: Mutanus's death despawns the nightmare, near and far (I10, wc-rows D2) [C++ and rows, one card]",
    nightmare_steps(), 140, COV_BOTH, "both",
    header=["wc-rows D2 (trt da18e76b): Mutanus's despawn search had a 533 yd cap; a second START_SCRIPT_FOR_ALL from GO 35611 (-142 -65), radius 1000, "
            "now reaches the rest, and the filter 43044 also takes corpses with no loot. The far read is the Druid of the Fang at guid 38139 (546 yd from "
            "Mutanus's spot, 8 yd from an Ectoplasm). A red far read on the rows world beside a green C++ run is D2 broken.",
            "Undecided there, said here: the anchor GO 35611 is a fixed spawn; if it were ever removed the second search is skipped (SKIP_MISSING) and "
            "D2 falls back to the 533 yd reach: this card would then be red at the far Druid. Not read: corpses (a looted but not-empty one stays in the "
            "C++ and in rows alike; SHEET I11 / D5), only the living.",
            "The 'alive' read is a name pick within 28 yd (CheckInteractDistance 4), so the read spots are the pack at 38117 and the Druid at 38139 only.",
            "The pack hops are `.go xyz` to the Ectoplasm's spawn spot (-206.6 58.7 -49.4), not `.go creature 38117` (round 1, SHEET 9.2): inside the instance "
            "the creature hop follows the wandering Ectoplasm's live spot; on w1 and w2 it landed One at -180.1 55.8 -46.2, he fell under the floor and was "
            "ported out to the Barrens 9 s later, so the Before reads ran outside the instance."])


# ================================================================ wc-dmf-chest (I9a, I9b)
CHEST_SPOT = ".go xyz -105.4 166.9 -79.0 43"
CHEST_READ = "if QuestFrame:IsVisible() or GossipFrame:IsVisible() then return 'chest=open' end return 'chest=closed'"
SELF = "TargetUnit('player') return 'self'"
INSIDE = "if IsInInstance() then return 'inside=yes' end return 'inside=no'"


def leave_only(mk_out):
    """Out of the instance and nothing more: the player stays bound, so the next entry is the same instance (no new-instance count)."""
    return [say(OUTSIDE, "FALLBACK, setup: out of the instance; no unbind, the next entry is the same instance"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk=mk_out)]


def chest_steps():
    setup = setup_step(DISCIPLE, AI_DISC, text="One without quest 7944, a new instance at the Disciple of Naralex; .npc aiinfo proves which world this is",
                       pre_acts=[lua(SELF, "the GM quest commands act on the selected player: One himself"), w(1),
                                 say(".quest remove 7944", "FALLBACK, setup: One may keep the quest from an older run; removed before the instance is made"), w(2)])
    without = Step("Without the quest", "a player without the Darkmoon quest (7944) enters: the server never sends him the chest (I9a)",
                   [say(".gm off", "a GM sees hidden objects: One enters as a player")] + leave_only("out1") +
                   [mark("c0"), say(CHEST_SPOT, "FALLBACK, setup: the chest's spot (-105.4 166.9 -79.0)"), w(10),
                    shot("chest-absent"), lua(INSIDE)],
                   [E("inside=yes", "lua", after="c0", within=16, mn=1, premise=True,
                      quote="One is back inside the Setup's new instance after the port; otherwise cannot judge"),
                    F("go+ 180055 ", after="c0", within=12,
                      quote="I9a: without quest 7944 the chest is not sent to the player (C++ SetVisible(false); rows gameobject_spawn_state despawn)"),
                    EYES("chest-absent", "I9a: the chest's spot with no chest in sight")])
    withq = Step("With the quest", "a player with 7944 complete enters: the server sends the chest (I9b)",
                 leave_only("out2") +
                 [lua(SELF, "the GM item and quest commands act on the selected player: One himself"), w(1),
                  say(".additem 19443", "FALLBACK, setup: the quest starts from this item (a36: `.quest add` refuses it)"), w(2),
                  lua(stick(19443, "fortune")), w(2),
                  lua("AcceptQuest() return 'fortune=accepted'"), w(2),
                  say(".quest complete 7944", "FALLBACK, setup: the quest is complete when the player enters"), w(1),
                  mark("c1"), say(CHEST_SPOT, "FALLBACK, setup: the chest's spot (-105.4 166.9 -79.0)"), w(10),
                  shot("chest-shown"), lua(INSIDE)],
                 [E("inside=yes", "lua", after="c1", within=16, mn=1, premise=True,
                    quote="One is back inside the same instance after the port; otherwise cannot judge"),
                  E("go+ 180055 ", after="c1", within=14, mn=1,
                    quote="I9b: with 7944 complete the chest is sent on entry (C++ OnPlayerEnter; rows map_player_script 367853 under 43028)"),
                  EYES("chest-shown", "I9b: the chest at its spot")])
    opened = Step("Open", "the player right-clicks the shown chest: its window opens (I9b)",
                  [mark("c2"), click_object(18926, "the player right-clicks the chest by its spawn guid; a chest that is not there stops the run here, "
                                                   "after 'With the quest' is judged"),
                   w(8, "the chest has lock 93: the click casts Opening (6477), a 5 s cast, before the window opens"),
                   lua(CHEST_READ), w(1),
                   lua("CloseGossip() CloseQuest() return 'closed'"), w(1)],
                  [E("spell 6477 by player hit on 180055", after="c2", within=8, mn=1, premise=True,
                     quote="the click's Opening (6477, 5 s) reached the chest; otherwise the window read proves nothing"),
                   E("chest=open", "lua", after="c2", within=12, mn=1, quote="I9b: the click on the shown chest opens its window")])
    return finish(setup, [without, withq, opened])


add("wc-dmf-chest", "_events", "Wailing Caverns: the Darkmoon Faire chest, hidden without the quest, shown with it (I9) [C++ and rows, one card]",
    chest_steps(), 130, COV_BOTH, "both",
    header=["The chest is read from the wire: `go+ 180055` is the server sending the object, so a hidden C++ chest (SetVisible(false)) and a "
            "rows chest that is not spawned both give none. One is GM-off before each entry (a GM is sent hidden objects). The GM line "
            "`.gobject info 18926` is not read (SHEET D6: it answers differently on the two worlds). The click comes last, in its own step: trt's "
            "object click stops the run when the object is not streamed, so it is only made once the chest was seen.",
            "Round 1 (SHEET 9.2): the two quest entries are re-entries of the Setup's new instance (out, no unbind), not two more new instances: a GM-off "
            "player may enter only 5 new instances an hour per account (MapManager CanPlayerEnter, TRANSFER_ABORT_TOO_MANY_INSTANCES = 3; a GM is exempt "
            "but counted), and on w2 both entries were refused that way. The instance is new from the Setup's unbind; nobody with 7944 entered it before "
            "'With the quest'. The chest has lock 93: the click casts Opening (6477, a 5 s cast); round 1 read the window 3 s after the click, before the "
            "cast ended."])


# ================================================================ wc-ectoplasm (EC1-EC7)
ECTO = "Evolving Ectoplasm"


def aura_read(mk):
    return [mark(mk), say(".list auras"), w(1.5)]


def school_step(name, text, spell, aura, quote, tag):
    """One fresh hit after the previous immunity ended: the cast, the aura read, then the wait till the 10 s immunity is over."""
    acts = [pick_alive(ECTO), mark("c" + tag), say(".cast %d triggered" % spell, "FALLBACK: the hit is a GM cast with the triggered flag"),
            w(2)] + aura_read("a" + tag) + [w(12)]
    return Step(name, text, acts, [E("id: %d eff: 0 type: " % aura, "chat", after="a" + tag, within=3, mn=1, quote=quote)])


def ectoplasm_steps():
    setup = setup_step(ECTOPLASM, AI_ECTO,
                       more_acts=[say(".gm off", "a GM gets no threat and the Ectoplasm evades at once (a36-20261004-042123)"), w(1),
                                  say(".gm visible on"), w(1), say(".god on"), w(1)],
                       text="a new instance at an Evolving Ectoplasm; .npc aiinfo proves the world; then GM off and god on, so that the Ectoplasm fights One")
    frost = Step("Frost", "a frost hit gives Immunity: Frost 7940; a second frost hit and a fire hit inside the 10 s add nothing; the immunity ends after about 10 s (EC1, EC5, EC6)",
                 [pick_alive(ECTO),
                  mark("f1"), say(".cast 116 triggered", "FALLBACK: the hit is a GM cast with the triggered flag (Frostbolt)"),
                  w(3.5, "the bolt flies about 1.6 s; the aura lands about 2.3 s after the cast")] + aura_read("a1") + [
                  mark("f2"), say(".cast 116 triggered", "the second frost hit, inside the immunity (it lands about 1.6 s later)"), w(3),
                  mark("f3"), say(".cast 133 triggered", "a fire hit (Fireball) while the frost immunity holds (it lands about 1.6 s later)"), w(2.5)] + aura_read("a3") +
                 [w(5), mark("f4"), say(".list auras", "the immunity is over by now"), w(2)],
                 [E("id: 7940 eff: 0 type: ", "chat", after="a1", within=3, mn=1,
                    quote="EC1: the first frost hit: Immunity: Frost 7940 on the Ectoplasm (C++ ecto:66-71; rows event 364001)"),
                  E("aura+ 3640 7940 ", after="f1", within=4, mn=1, quote="EC1: the aura reaches the wire"),
                  E("spell 116 by player Immune on 3640", after="f2", within=3, mn=1,
                    quote="EC5: while the frost immunity holds the second Frostbolt is immune (wire: the spell result 'Immune')"),
                  F("hp- 3640 ", after="f2", before="f3", quote="EC5: the immune school does nothing: no HP loss after the second Frostbolt (up to the fire hit)"),
                  F("id: 7942 ", "chat", after="a3", within=3, quote="EC5: a fire hit inside the frost immunity adds no second immunity (rows: phase 1 masks the events)"),
                  F("aura- 3640 7940 ", after="f1", within=8, quote="EC6: the immunity does not end before 8 s"),
                  E("aura- 3640 7940 ", after="f1", within=14, mn=1, quote="EC6: the immunity ends about 10 s after the hit (C++ timer 10000; rows generic 364050 delay 10)"),
                  F("id: 7940 ", "chat", after="f4", within=2, quote="EC6: the read after the end shows no frost immunity")])
    fire = school_step("Fire", "a fresh fire hit gives Immunity: Fire 7942 (EC2)", 133, 7942,
                       "EC2: a fire hit with no immunity on: Immunity: Fire 7942 (C++ ecto:73-78; rows event 364002)", "fi")
    nature = school_step("Nature", "a fresh nature hit gives Immunity: Nature 7941 (EC3)", 403, 7941,
                         "EC3: a nature hit with no immunity on: Immunity: Nature 7941 (C++ ecto:80-85; rows event 364003)", "na")
    shadow = school_step("Shadow", "a fresh shadow hit gives Immunity: Shadow 7743 (EC4)", 686, 7743,
                         "EC4: a shadow hit with no immunity on: Immunity: Shadow 7743 (C++ ecto:87-92; rows event 364004)", "sh")
    other = Step("Other school", "a holy hit (Smite) gives nothing (EC7)",
                 [pick_alive(ECTO), mark("c5"), say(".cast 585 triggered", "FALLBACK: the hit is a GM cast with the triggered flag (Smite, holy)"), w(2),
                  mark("a5"), say(".list auras"), w(2), say(".gm on", "FALLBACK, setup: the fight is over"), w(1)],
                 [F("id: %d " % i, "chat", after="a5", within=4, quote="EC7: a holy hit gives no immunity (only frost, fire, nature and shadow are tested)")
                  for i in (7940, 7941, 7942, 7743)] +
                 [E("hp- 3640 ", after="c5", within=4, mn=1, premise=True, quote="the Smite hit the Ectoplasm; otherwise the silence proves nothing")])
    return finish(setup, [frost, fire, nature, shadow, other])


add("wc-ectoplasm", "_trash", "Wailing Caverns: the Evolving Ectoplasm's immunities (EC1-EC7) [C++ and rows, one card]",
    ectoplasm_steps(), 150, COV_BOTH, "both",
    header=["Each hit is a `.cast <spell> triggered` by One (GM off, god on), with a re-pick before each fresh one; the hits of the different schools are "
            "16 s apart so that the previous 10 s immunity is over. The wire forms `aura+ 3640 7940`, `spell 116 by player Immune on 3640` and "
            "`aura- 3640 7940` are the ones the old a36 card read green (SHEET a36-20261005-182618). EC8 (the evade inside an immunity) is not read: a card cannot leash.",
            "Frost timing (round 1, SHEET 9.2): a Frostbolt flies about 1.6 s, so its aura and damage land after the cast line. The aura read is 3.5 s after the "
            "first bolt (it read nothing at 1.5 s, EC1), the second bolt 5 s after it, the fire hit 3 s after that (it lands about 9.6 s after the first, inside "
            "the 10 s immunity), and the EC5 no-damage window ends at the fire hit (the Fireball's own damage fell in the old 3 s window on i2)."])


# ================================================================ wc-disciple (N1-N25, wc-rows D3, D4)
SWEEP = (("-134.9", "125.4", "-77.1"), ("-109.8", "157.5", "-79.2"), ("-111.0", "219.0", "-85.5"), ("-73.4", "214.7", "-92.2"),
         ("-34.6", "221.3", "-94.8"), ("-54.0", "276.2", "-91.8"), ("-35.6", "309.0", "-88.7"), ("-1.2", "293.2", "-84.5"),
         ("31.9", "251.4", "-86.6"), ("78.7", "208.8", "-91.8"), ("114.6", "236.9", "-95"))
AOE = ".aoedamage 50000 35"
FOLLOW_HOP = ".go creature 18675"


def sweep():
    """The path swept once with the GM's `.aoedamage` (a44's 11 spots), so that the escort walks a clear way: setup, not tested."""
    acts = []
    for i, (x, y, z) in enumerate(SWEEP):
        acts += [say(".go xyz %s %s %s 43" % (x, y, z),
                     "FALLBACK, setup: the path is swept at the spot with the GM's `.aoedamage` (the trash on it is not tested here)" if i == 0 else None),
                 w(2), say(".aoedamage 50000 50"), w(2), say(".aoedamage 50000 50"), w(1)]
    return acts


def follow_to(line, mk, mx=45):
    """One follows the Disciple (FollowUnit on the target) until the client hears his line; `trtfollow` hops (one FALLBACK `.go creature`)
    when One is more than 28 yd behind."""
    return [sel_disciple(), w(1),
            until("return trtfollow('%s', '%s')" % (line, FOLLOW_HOP), every=3, mx=mx, mk=mk,
                  c="FALLBACK, setup: One follows him by FollowUnit; when he is more than 28 yd behind, one `.go creature 18675` hop")]


def pre_levelup():
    return [lua("TargetUnit('player') local l = UnitLevel('player') if l < 30 then SendChatMessage('.levelup '..(30 - l), 'SAY') end return 'level '..l",
                "FALLBACK, setup: level 30, so that the waves' damage does not decide the escort"), w(3)]


def disciple_steps():
    more = [lua(WC_LUA, "the card's chat watcher and follow helpers")]
    more += ana_land() + gm_kill("Lady Anacondra", "l1", "d1", hold=3)
    more += lord_hop(COBRAHN, "Lord Cobrahn", "l2", "d2", hold=3)
    more += lord_hop(PYTHAS, "Lord Pythas", "l3", "d3", hold=3)
    more += lord_hop(SERPENTIS, "Lord Serpentis", "l4", "d4", hold=6)
    more += [mark("dd"), say(".debug instancedata 4"), w(2)]
    more += [say(".gm off", "setup: the escort is played as a player; the waves die to the GM's `.aoedamage`, which hits what a non-GM may attack"), w(1),
             say(".god on"), w(1)]
    more += sweep()
    more += [say(".go creature 18675", "FALLBACK, setup: back at the Disciple"), w(4), say(".gm visible on"), w(1),
             until("return not UnitAffectingCombat('player')", every=3, mx=15, mk="oc", sayc=".aoedamage 50000 50",
                   c="FALLBACK, setup: the sweep's last fights end before the event starts"),
             lua("return 'combat='..tostring(UnitAffectingCombat('player'))"), w(1),
             lua("return trtwatch()", "the watcher hears the monsters' chat from here on"), w(1)]
    mchecks = [ana_check("s0", 200),
               E(WAKE_YELL, "chat", after="l4", within=40, mn=1, premise=True, quote="the fourth lord's death offered the event; otherwise cannot judge"),
               E("Instance data 4 = 4", "chat", after="dd", within=4, mn=1, premise=True, quote="the event slot is 4 (offered); otherwise cannot judge"),
               E("combat=nil", "lua", after="oc", within=6, mn=1, premise=True, quote="One is out of combat when the event starts; otherwise cannot judge")]
    setup = setup_step(DISCIPLE, AI_DISC, pre_acts=pre_levelup(), more_acts=more, more_checks=mchecks, seen_within=20,
                       text="level 30, a new instance at the Disciple (the world proof), the four lords dead by GM hits (the event offered), the path swept, One out of combat at the Disciple")

    start = Step("Start", "One chooses 'Let the event begin!': the Disciple takes the preparations line, turns neutral for the escort (faction 250, no gossip) and casts Mark of the Wild on One (N1-N3)",
                 [sel_disciple(), w(1), mark("f0"), say(".npc info", "FALLBACK, a GM read: his flags before the event"), w(2),
                  mark("g0"), click(18675, "the player clicks the Disciple"),
                  until(GOSSIP_OPEN, every=1, mx=10), w(1), A({"face": "target"}), shot("gossip"), w(1),
                  mark("go"), lua("return trtgossip()", "the player chooses 'Let the event begin!'"), w(4),
                  sel_disciple(), w(1),
                  mark("f1"), say(".npc info", "FALLBACK, a GM read: his flags after the start"), w(2), w(6),
                  lua("TargetUnit('player') return 'self'", "the aura list is read on One himself"), w(1),
                  mark("au"), say(".list auras", "FALLBACK, a GM read: One's auras as the server holds them (the client's UnitBuff said no in a44)"), w(4),
                  sel_disciple(), w(1), A({"face": "target"}), shot("started"), w(1)],
                 [E("chosen=", "lua", after="go", within=3, mn=1, premise=True, quote="the option 'Let the event begin!' was found and chosen; otherwise cannot judge"),
                  F("chosen=none", "lua", after="go", within=3, quote="the option 'Let the event begin!' is there"),
                  E("necessary preparations", "chat", after="go", within=12, mn=1,
                    quote="N2: WP0: 'I must take the necessary preparations before the awakening ritual can begin. You must protect me!' (C++ disc:167-173; rows 367802)"),
                  E("Faction Template: 250.", "chat", after="f1", within=3, mn=1,
                    quote="N1: after the start he has faction 250 (escort, neutral): C++ disc:596-607, rows 367801 (wc-rows D7 in the SHEET: the same on both)"),
                  E("npcFlags: 0.", "chat", after="f1", within=3, mn=1, quote="N1: during the escort he offers no gossip: npcFlags 0"),
                  E("spell 5232 by 3678 hit on player", after="go", within=14, mn=1,
                    quote="N3: 5 s after WP0 Mark of the Wild 5232 on the players within 30 yd (C++ disc:366-384; rows 367854)"),
                  E("id: 5232 eff: 0 type: ", "chat", after="au", within=5, mn=1,
                    quote="N3: the aura is on One as the server holds it (a party of One: the cast has one target)"),
                  EYES("started", "N1: the Disciple walking, One behind him")])

    rap = Step("Raptors", "he walks to the temple of promise; two Deviate Ravagers attack him (the Sleep, 'Attacked!'); both dead: 'We must continue' (N4-N8)",
               follow_to("temple of promise", "w7", 40) +
               [wait_for("wire", "seen 3636 hp", 14, after="w7", c="the Ravagers come 6 s after the line"), w(9, "the Sleep needs 5 s of combat with two attackers: no GM damage yet"),
                mark("rv"),
                until("return trtheard('We must continue')", every=3, mx=15, mk="kd", sayc=AOE,
                      c="FALLBACK, setup: the GM's `.aoedamage` kills the wave (not tested here)"),
                w(2), sel_disciple(), w(1)],
               [E("temple of promise", "chat", after="s2", before="w7", mn=1,
                  quote="N4: WP7: 'These caverns were once a temple of promise...' (C++ disc:174-181; rows 367803)"),
                E("seen 3636 hp", after="w7", within=14, mn=2,
                  quote="N5: 6 s after the WP7 line two Deviate Ravagers (3636) come (C++ disc:385-400; rows 367857; they run at him in the C++, SHEET D9). "
                        "Read from w7, the mark after the line was heard: the swept trash Ravagers' corpses along the path are seen again on the way, before it"),
                E("attack start by 3636 on 3678", after="w7", within=16, mn=1,
                  quote="N5: a Ravager attacks the Disciple (the creature-victim form of `attack start` is unproven: first run)"),
                E("Help get this", "chat", after="w7", anchor="seen 3636 hp", within=20, mn=1, mx=1,
                  quote="N6: 'Attacked! Help get this $N off of me!' once per fight (C++ disc:316-330; rows 367817)"),
                EC(1090, 3678, "N7: Sleep 1090 after 5 s of combat, on one of two attackers (C++ disc:582-593 a non-top attacker; rows 367818 a random one: SHEET D10)",
                   after="w7", anchor="seen 3636 hp", within=12, mn=1),
                E("We must continue", "chat", after="w7", anchor="hp- 3636 0/", within=8, mn=1,
                  quote="N8: both Ravagers dead: 'Come. We must continue. There is still much to be done.' (C++ disc:400-410; rows 367807-367809)")])

    circ = Step("Circle", "at the circle of fire he casts Serpentine Cleansing (6270); 15 s later three Deviate Vipers; they die: 'The caverns have been purified' (N9-N11)",
                follow_to("Within this circle of fire", "w15", 50) +
                [wait_for("wire", "seen 5755 hp", 26, after="w15", c="the Vipers come 15-19 s after the line"), w(4), mark("vp"),
                 until("return trtheard('have been purified')", every=3, mx=25, mk="pu", sayc=AOE,
                       c="FALLBACK, setup: the GM's `.aoedamage` kills the wave (not tested here)"),
                 w(3), sel_disciple(), w(1), A({"face": "target"}), shot("purified"), w(1)],
                [E("Within this circle of fire", "chat", after="s3", before="w15", mn=1,
                   quote="N9: WP15: 'Within this circle of fire I must cast the spell to banish the spirits of the slain Fanglords.' (C++ disc:411-430; rows 367804)"),
                 EC(6270, 3678, "N9: 2 s later Serpentine Cleansing 6270 (rooted), C++ disc:411-430; rows 367860",
                    after="s3", anchor="Within this circle of fire", anchor_log="chat", within=6, mn=1),
                 E("seen 5755 hp", after="w15", within=26, mn=3,
                   quote="N10: 15 s later three Deviate Vipers (5755) at Position[0..2] (C++ disc:430-440; rows 367860)"),
                 # the second fight's yell is not judged: the Vipers attack in the tick they appear, the yell's `$N` is a creature the client
                 # does not know yet, and it holds such a line for good (wc-disciple-20261223-115346: the yell sends him at the Viper,
                 # `attack start by 3678 on 5755` in the same millisecond as `seen 5755`, and no chat line)
                 E("have been purified", "chat", after="w15", anchor="hp- 5755 0/", within=15, mn=1,
                   quote="N11: the Vipers dead, he unroots: 'The caverns have been purified. To Naralex's chamber we go!' (C++ disc:440-458; rows 367860, 367810)")])

    cham = Step("Chamber", "he walks on to Naralex's chamber: WP26 'Beyond this corridor...', turns and points; he moves on after the pause (N12, wc-rows D4)",
                follow_to("Beyond this corridor", "w26", 45) + [w(8), sel_disciple(), w(1), A({"face": "target"}), shot("chamber"), w(1)],
                [E("Beyond this corridor", "chat", after="s4", before="w26", mn=1,
                   quote="N12: WP26: 'Beyond this corridor, Naralex lies in fitful sleep...' (C++ disc:188-195, 459-462; rows 367805)"),
                 F("move 3678 walk to", "wire", after="s4", anchor="Beyond this corridor", anchor_log="chat", plus=1, within=0.9,
                   quote="wc-rows D4 / C++ disc:188-195: WP26 pauses him: no move from 1 s to 1.9 s after the line (C++ unpauses at 2 s, then the 3000 ms "
                         "waittime; rows resume at 3 s). The first second is not read: the turn to Naralex (SetFacingTo, rows TURN_TO) is itself a move line"),
                 F("move 3678 run to", "wire", after="s4", anchor="Beyond this corridor", anchor_log="chat", plus=1, within=0.9,
                   quote="wc-rows D4: the same pause, as a run"),
                 E("move 3678 walk to", "wire", any_=["move 3678 run to"], after="s4", anchor="Beyond this corridor", anchor_log="chat", plus=2, within=5, mn=1,
                   quote="wc-rows D4: he moves on 2 to 7 s after the line (first run: whether a late facing line could stand in for the walk is unproven)"),
                 EYES("chamber", "N12: the Disciple turned to Naralex and pointing")])

    rit = Step("Ritual", "at WP30 he faces Naralex (slot 4 = 1) and begins the ritual: three Deviate Moccasins, 40 s later seven Nightmare Ectoplasms, 40 s later the minion line and Mutanus (N13-N20, wc-rows D3)",
               follow_to("Protect me brave souls", "w30", 40) +
               slot_read(4, "sl1") + [w(8), say(".gps", GPS), w(3),
                                      until("return trtheard('minion from Naralex')", every=3, mx=40, mk="mu", sayc=AOE,
                                            c="FALLBACK, setup: the GM's `.aoedamage` kills the waves (not tested here), up to the minion line"),
                                      wait_for("wire", "seen 3654 hp", 16, after="mu"), w(2),
                                      sel_disciple(), w(1), A({"face": "target"}), shot("mutanus"), w(1)],
               [slot_check(4, 1, "sl1", "N13: WP30: he faces Naralex and the slot is 1 (IN_PROGRESS) (C++ disc:196-207; rows 367806)"),
                E("Protect me brave souls", "chat", after="s5", before="w30", mn=1, quote="N14: 'Protect me brave souls as I delve into this Emerald Dream...' (rows 367863 +1)"),
                EC(6271, 3678, "N15: +3 s Naralex's Awakening 6271", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=5, mn=1),
                E("perform the awakening ritual", "chat", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=5, mn=1,
                  quote="N15: the emote 'begins to perform the awakening ritual on Naralex.'"),
                E("tosses fitfully", "chat", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=9, mn=1,
                  quote="N16: +7 s Naralex 'tosses fitfully in troubled sleep.'"),
                E("seen 5762 hp", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=18, mn=3,
                  quote="N17: +12 s three Deviate Moccasins (5762) at Position[7..9] (C++ phase 3; rows 367863)"),
                E("move 5762 walk to", "wire", after="s5", anchor="seen 5762 hp", within=4, mn=1,
                  quote="wc-rows D3: a Moccasin walks to the Disciple (rows MOVE_TO 4 yd in walk mode, then attacks; C++ MovePoint in walk mode); "
                        "first run: that the summon's first move falls within 4 s of its sighting"),
                F("seen 5763 hp", after="s5", anchor="seen 5762 hp", within=28,
                  quote="N18: the Nightmare Ectoplasms do not come before ~35 s after the Moccasins"),
                E("seen 5763 hp", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=60, mn=7,
                  quote="N18: +52 s seven Nightmare Ectoplasms (5763) at Position[3..9] (C++ phase 4; rows 367863)"),
                E("move 5763 walk to", "wire", after="s5", anchor="seen 5763 hp", within=4, mn=1,
                  quote="wc-rows D3: a Nightmare Ectoplasm walks to the Disciple (a run is no pass: the clause measures the walk)"),
                E("writhes in agony", "chat", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=100, mn=1,
                  quote="N19: +92 s Naralex 'writhes in agony. The Disciple seems to be breaking through.'"),
                E("Mutanus the Devourer is a minion", "chat", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=100, mn=1,
                  quote="N19: the Disciple: 'This Mutanus the Devourer is a minion from Naralex's nightmare no doubt!'"),
                F("seen 3654 hp", after="s5", anchor="Mutanus the Devourer is a minion", anchor_log="chat", within=7,
                  quote="N20: Mutanus does not come before ~8 s after the minion line"),
                E("seen 3654 hp", after="s5", anchor="Mutanus the Devourer is a minion", anchor_log="chat", within=14, mn=1,
                  quote="N20: +102 s Mutanus at Position[3] (142.7 254.0 -102.2) (C++ phase 6; rows 367863)"),
                F("Help get this", "chat", after="s5", anchor="Protect me brave souls", anchor_log="chat", within=88,
                  quote="N6: the yell comes with a fight at the path, never during the ritual's waves before Mutanus: forbidden from the WP30 line; a `.gps` reply lies inside the window")])

    awk = Step("Awakening", "Mutanus dies: Naralex sits and cries 'I AM AWAKE, AT LAST!', slot 4 = 3, the Disciple and Naralex talk, take Owl Form and fly off; 40 s later they are gone (N21-N25)",
               [mark("aw0"),
                lua("ClearTarget() TargetByName('Naralex', true) local a = UnitName('target') ClearTarget() TargetByName('Disciple of Naralex', true) "
                    "return 'pre naralex='..tostring(a)..' disciple='..tostring(UnitName('target'))"), w(1),
                until("return trtheard('AWAKE, AT LAST')", every=3, mx=15, mk="aw", sayc=AOE,
                      c="FALLBACK, setup: the GM's `.aoedamage` kills Mutanus (the damage is not tested; his death starts the awakening)"),
                w(1)] + slot_read(4, "sl") +
               [until("return trtheard('gather with the other Disciples')", every=1, mx=30),
                sel_disciple(), w(6),
                A({"face": "target"}), shot("fly1"), w(1),
                A({"face": "target"}), shot("fly2"), w(2),
                A({"face": "target"}), shot("fly3"), w(36),
                mark("gn"),
                lua("ClearTarget() TargetByName('Naralex', true) local a = UnitName('target') ClearTarget() TargetByName('Disciple of Naralex', true) "
                    "return 'gone naralex='..(a and 'yes' or 'none')..' disciple='..(UnitName('target') and 'yes' or 'none')"), w(3)],
               [E("pre naralex=Naralex disciple=Disciple of Naralex", "lua", after="aw0", within=3, mn=1, premise=True,
                  quote="before Mutanus dies both Naralex and the Disciple stand and are found"),
                E("AWAKE, AT LAST", "chat", after="aw0", anchor="hp- 3654 0/", within=6, mn=1,
                  quote="N21: Mutanus dead (slot 5 = 3): Naralex yells 'I AM AWAKE, AT LAST!' (C++ phase 7 polled every 2 s; rows 367864)"),
                slot_check(4, 3, "sl", "N21: the Awakening ends: slot 4 = 3 (DONE)"),
                E("Naralex awakes from the nightmare", "chat", after="aw0", anchor="AWAKE, AT LAST", anchor_log="chat", within=6, mn=1,
                  quote="N22: +2 s the Disciple: 'At last! Naralex awakes from the nightmare.'"),
                E("pulled from the dreaded nightmare", "chat", after="aw0", anchor="AWAKE, AT LAST", anchor_log="chat", within=11, mn=1,
                  quote="N23: +7 s Naralex: 'Ah, to be pulled from the dreaded nightmare! I thank you, my loyal Disciple...'"),
                E("gather with the other Disciples", "chat", after="aw0", anchor="AWAKE, AT LAST", anchor_log="chat", within=20, mn=1,
                  quote="N24: +15 s 'We must go and gather with the other Disciples...'"),
                EC(8153, 3678, "N24: Owl Form 8153 on the Disciple", after="aw0", anchor="AWAKE, AT LAST", anchor_log="chat", within=20, mn=1),
                EC(8153, 3679, "N24: Owl Form 8153 on Naralex", after="aw0", anchor="AWAKE, AT LAST", anchor_log="chat", within=20, mn=1),
                EYES("fly2", "N25: the two in Owl Form, flying off"),
                E("gone naralex=none disciple=none", "lua", after="gn", within=5, mn=1,
                  quote="N25: both fly off and despawn: 40 s after the lines TargetByName finds neither (C++ disc:212-262; rows 367811-367816)")])
    return finish(setup, [start, rap, circ, cham, rit, awk])


add("wc-disciple", "Naralex", "Wailing Caverns: the Disciple of Naralex's escort, from the gossip to the awakening (N1-N25) [C++ and rows, one card]",
    disciple_steps(), 1500, COV_BOTH, "both", timeout=1500,
    header=["One plays the escort as a player: level 30, GM off and god on, the gossip click, FollowUnit behind the Disciple; the waves die to the GM's "
            "`.aoedamage 50000 35` (setup, not tested; it hits what a non-GM may attack, not the faction-250 Disciple). The lords' kills and the path sweep "
            "are setup too. The Raptors wait 9 s before the first aoe so that the Sleep (5 s of combat, two attackers) can be seen.",
            "wc-rows D3 (trt da18e76b): the Moccasins, Nightmare Ectoplasms and Mutanus now walk to within 4 yd of the Disciple and attack him there (rows), "
            "the C++ sends each by MovePoint: both walk; the card reads `move 5762 walk to` and `move 5763 walk to`, the walk only (the gait comes from the create block or the walk-mode "
            "packet, the form Chromaggus b292c4 read; first run: that the first move falls within 4 s of the sighting). wc-rows D4: the WP26 pause now "
            "resumes at 3 s (C++ unpauses at 2 s, then the 3000 ms waittime): no move from 1 s to 1.9 s after the line, a move from 2 s to 7 s; the "
            "first second is left out because the turn to Naralex is itself a move line (first run: the 2-7 s move is the walk on, not a late turn).",
            "Undecided there, said here: the failure path (the rows re-offer the gossip after his death with a 60 s respawn, the C++ has none) is not played: "
            "killing the escort is not a player's play. 5762 / 5763 now carry EventAI on both worlds (in C++ mode they have no rules but the rows-mode-guarded "
            "arrival); this run confirms that they behave as before in C++ mode (N17, N18).",
            "Not expressible in rows and not read: a summon sent again after it evades, the pause on every aggro with the resume on evade, the flight speed 35 "
            "(N25 reads only that they are gone). N26-N29 (the potion, the aggro pause, his death, the leaving player) are not played: they need a failure or a second player.",
            "N5 counts the Ravagers' sightings from w7, the mark after the WP7 line was heard: the trash Ravagers swept at that spot (26223 stands on "
            "the summon point) leave corpses that are seen again on the walk, before w7. First run: `attack start by 3636 on 3678`, the creature-victim "
            "form of the attack start, is unproven.",
            "The waypoint lines are read between the step's start and the mark set when the follow loop heard them (round 1, SHEET 9.2): a `within 100/110` "
            "on them held each step to its end, so One stood idle 84-87 s in the Chamber; the ritual began and the Moccasins killed the unguarded Disciple "
            "before the Ritual step started (w1, w2: N14 missed, `mu` never set, the rows' failure path re-offered slot 4 = 4)."],
    trash="the lords die to GM hits and the whole path is swept once with `.aoedamage` at 11 spots (setup, FALLBACK), so that the escort's adds are the only fights")


# ================================================================ the bosses: one fight per card, pulled as a player
PRO = [say(".gm off"), w(1), say(".gm visible on"), w(1)]  # One lands on the boss: `.gm off` is the pull, `since` finds the attack start


def fight_pull(name, entry, since):
    return pull(name, entry, "p0", since=since) + [A({"melee": True}, "the player holds melee on him")]


def boss_setup(entry, name, guid, more_acts=(), more_checks=(), ai=(), text=None, land=(), seen_within=20):
    return setup_step((".go creature %d" % guid, entry, name, "the boss's spot in a new instance"), list(ai),
                      more_acts=more_acts, more_checks=more_checks, text=text, land=land, seen_within=seen_within)


def melee_off():
    return A({"melee": False}, "the hold ends before the killing blow")


def att(entry):
    return LINE_ATT % entry


def lord_card(cid, title, entry, name, guid, slot, yell, yell_id, nearby, nearby_name, nearby_entry, hold, dmg, heal_spell, heal_quote,
              extra_spells, est, header, mid=None):
    """The three lords with a Healing Touch under half and a Lightning Bolt: Pythas, Serpentis (Cobrahn and Anacondra are written out)."""
    more = []
    mchecks = []
    if nearby:
        more += kill_nearby(nearby)
        mchecks.append(E("hp- %d 0/" % nearby_entry, after="s0", within=60, mn=1, premise=True,
                         quote="%s next to him died to the GM's hits, so that he alone is pulled; otherwise cannot judge" % nearby_name))
    setup = boss_setup(entry, name, guid, more, mchecks)
    ATT = att(entry)
    a = list(PRO) + fight_pull(name, entry, "s1") + [w(1)] + slot_read(slot, "sl1") + [w(hold), mark("h50"), say(".damage %d" % dmg), w(10), shot("fight"), melee_off()]
    a += kill(name, entry, "kl") + [w(1)] + slot_read(slot, "sl3")
    chk = [E(yell, "chat", after="s1", anchor=ATT, within=3, mn=1, quote="%s: the aggro yell %d" % (yell_id[0], yell_id[1])),
           slot_check(slot, 1, "sl1", "%s: the aggro sets slot %d = 1 (IN_PROGRESS)" % (yell_id[2], slot)),
           EC(9532, entry, "%s: Lightning Bolt (main spell, 0 / 2 s)" % yell_id[3], after="s1", anchor=ATT, within=6, mn=1)]
    chk += extra_spells(ATT)
    chk += [EC(heal_spell, entry, heal_quote, after="h50", within=8, mn=1),
            EYES("fight", "%s and One in the fight" % name),
            E("hp- %d 0/" % entry, after="kl", within=10, mn=1, quote="%s dies" % name),
            slot_check(slot, 3, "sl3", "%s: the death sets slot %d = 3 (DONE)" % (yell_id[4], slot))]
    return setup, Step("Fight", title, a, chk)


# ---------------------------------------------------------------- wc-anacondra (AN1-AN6, AN8, I12)
def anacondra_steps():
    more_checks = [ana_check("s0", 100)]
    setup = boss_setup(3671, "Lady Anacondra", ANA_SPAWNS[0], more_checks=more_checks, land=ana_land(), seen_within=80,
                       text="a new instance at Lady Anacondra's first spawn; the pooled landing tries her four spawns until she is picked")
    idle = Step("Idle", "out of combat she channels Nature (13236) and the instance slot is 4 (AN2, I12; the vanished Druid is read at the Fight's `.gm off`)",
                [w(1), lua("ClearTarget() TargetByName('Lady Anacondra', true) return 'ana='..tostring(UnitName('target'))"), w(1),
                 mark("ia"), say(".list auras", "FALLBACK, a GM read: her auras as the server holds them, out of combat"), w(2)] + slot_read(0, "i0"),
                [slot_check(0, 4, "i0", "I12: out of combat slot 0 = 4 (SPECIAL) (C++ inst:124-131; rows 367104)"),
                 E("ana=Lady Anacondra", "lua", after="s1", within=6, mn=1, premise=True, quote="she is the selection for the aura read; otherwise cannot judge"),
                 E("id: 13236 eff: 0 type: ", "chat", after="ia", within=3, mn=1,
                   quote="AN2: out of combat she holds Nature Channeling 13236 (base EventAI 367102 on both worlds, every 2 s with cast flag 32 = only "
                         "when the aura is missing; the aura has no end, so the cast itself falls before the landing and is not read)")])
    ATT = att(3671)
    a = list(PRO) + fight_pull("Lady Anacondra", 3671, "s2") + [w(4), mark("au"), say(".list auras", "FALLBACK, a GM read: her auras as the server holds them"), w(2), w(2),
                                                                mark("h50"), say(".damage 2300"), w(18), shot("fight"), melee_off()]
    a += kill("Lady Anacondra", 3671, "kl") + [w(1)] + slot_read(0, "sl3")
    fight = Step("Fight", "she aggroes with her yell, Thorns Aura and Lightning Bolt; under half she heals herself with Healing Touch; she dies and slot 0 = 3 (AN3-AN6, AN8)",
                 a,
                 [E(DRUID_GONE[0], any_=DRUID_GONE[1:], after="s2", within=8, mn=1,
                    quote="I12: the Druid of the Fang beside her spawn vanished (C++ DisappearAndDie inst:124-131; rows 367104 step 18): a GM is sent "
                          "dead and despawned creatures, so at `.gm off` the server takes that Druid out of One's view (`gone`); a living one stays"),
                  E("gone 3840 ", after="s2", within=8, mn=1, mx=1,
                    quote="I12: only one Druid of the Fang goes at `.gm off`, the one beside her spawn (the others stand: the control)"),
                  E("None can stand against the Serpent Lords", "chat", after="s2", anchor=ATT, within=3, mn=1, quote="AN3: the aggro yell 6097"),
                  E("id: 8148 eff: 0 type: ", "chat", after="au", within=3, mn=1, quote="AN4: Thorns Aura 8148 on her (list 36710, 1 / 50 s)"),
                  EC(9532, 3671, "AN5: Lightning Bolt (0 / 2 s)", after="s2", anchor=ATT, within=8, mn=1),
                  EC(5187, 3671, "AN6: Healing Touch on herself under half (castTarget 15)", after="h50", within=16, mn=1),
                  EYES("fight", "Anacondra and One in the fight"),
                  E("hp- 3671 0/", after="kl", within=10, mn=1, quote="Anacondra dies"),
                  slot_check(0, 3, "sl3", "AN8: the death sets slot 0 = 3 (DONE) (rows 367105)")])
    return finish(setup, [idle, fight])


add("wc-anacondra", "Anacondra", "Wailing Caverns: Lady Anacondra, the idle Druid and her fight (AN1-AN6, AN8, I12) [C++ and rows, one card]",
    anacondra_steps(), 140, COV_BOTH, "both",
    header=["Pool 10004: one Anacondra per instance at one of four spawns (27366, 1177978, 1177979, 1177980); the landing tries them in turn until she is picked, the "
            "line `anacondra=<guid>` names the spawn.",
            "I12 is read at the Fight's `.gm off` (round 1, SHEET 9.2): a GM is sent dead and despawned creatures (Creature::IsVisibleInGridForPlayer), so the "
            "old Lua reads with GM on found nothing worth reading; at `.gm off` the server sends `gone 3840` for the vanished Druid only (i2 0x48ff, "
            "i3 0x6ad6 in round 1). The clause takes any of the four Druids' guids (ANA_DRUIDS) and counts one `gone 3840` only: which Druid it is "
            "pairs with the `anacondra=<guid>` line by the index in ANA_SPAWNS / ANA_DRUIDS, read by eye, not by the clause."])


# ---------------------------------------------------------------- wc-cobrahn (CO1-CO6, CO8)
def cobrahn_steps():
    setup = boss_setup(3669, "Lord Cobrahn", 27380, kill_nearby(["Deviate Python"]),
                       [E("hp- 8886 0/", after="s0", within=60, mn=3, premise=True,
                          quote="the three Deviate Pythons beside him died to the GM's hits, so that he alone is pulled; otherwise cannot judge")])
    ATT = att(3669)
    a = list(PRO) + fight_pull("Lord Cobrahn", 3669, "s1") + [w(1)] + slot_read(1, "sl1") + [w(14), shot("fight")]
    a += (hp_to("Lord Cobrahn", 45, "h45b", "g45", dmg=gated_dmg(45, 30, 4389, 3)) +
          hp_to("Lord Cobrahn", 40, "h40b", "g40", dmg=gated_dmg(40, 30, 4389, 3)) + [w(1)])
    a += hp_to("Lord Cobrahn", 30, "h30b", "h30", dmg=350) + [w(3), mark("au"), say(".list auras", "FALLBACK, a GM read: his auras as the server holds them"), w(2), w(8),
                                                              shot("form"), melee_off()]
    a += kill("Lord Cobrahn", 3669, "kl") + [w(1)] + slot_read(1, "sl3")
    chk = [E("You will never wake the dreamer", "chat", after="s1", anchor=ATT, within=3, mn=1, quote="CO1: the aggro yell 6094"),
           slot_check(1, 1, "sl1", "CO2: the aggro sets slot 1 = 1 (rule 366906)"),
           EC(9532, 3669, "CO3: Lightning Bolt (list 36690, 0 / 2 s)", after="s1", anchor=ATT, within=6, mn=1),
           EC(8040, 3669, "CO4: Druid's Slumber 8040 at 10 s (castTarget 4)", after="s1", anchor=ATT, plus=9, within=6, mn=1),
           F("7965 by 3669", after="s1", before="g40", quote="CO5: no Serpent Form above 30 % (the HP steps keep him above it until g40)"),
           EC(7965, 3669, "CO5: at 30 % Cobrahn Serpent Form 7965 (rule 366903)", after="g40", within=8, mn=1),
           E("id: 7965 eff: 0 type: ", "chat", after="au", within=3, mn=1, quote="CO5: the form aura is on him as the server holds it"),
           EC(17330, 3669, "CO6: in the form Poison 17330 (list 36691, 2 / 2 s)", after="g40", within=12, mn=1),
           F("start 9532 by 3669", after="g40", anchor="7965 by 3669", plus=3, before="kl", quote="CO6: in the form no more Lightning Bolt (from 3 s after the form to the kill)"),
           EYES("form", "CO5: Cobrahn in Serpent Form"),
           E("hp- 3669 0/", after="kl", within=10, mn=1, quote="Cobrahn dies"),
           slot_check(1, 3, "sl3", "CO8: the death sets slot 1 = 3 (DONE) (rule 366907)")]
    return finish(setup, [Step("Fight", "he aggroes with his yell, Lightning Bolt and Druid's Slumber; at 30 % he takes Serpent Form and poisons; the kill (CO1-CO6, CO8)", a, chk)])


add("wc-cobrahn", "Cobrahn", "Wailing Caverns: Lord Cobrahn, Serpent Form at 30 percent (CO1-CO6, CO8) [C++ and rows, one card]",
    cobrahn_steps(), 110, COV_BOTH, "both",
    header=["The three Deviate Pythons 2.4-2.9 yd from him (no AI, melee only) die to the GM's hits first (setup). The HP is stepped by gated GM hits: 500-HP "
            "steps to under 45 %, 300-HP steps to under 40 % (`g40`), then 350-HP steps to under 30 % (`h30`); no step from at or above a gate can "
            "cross 30 %, with 3 points left for One's melee, so the form is looked for from `g40`. Not read: the form's end "
            "after 5 minutes (CO7), the evade (CO9)."],
    trash="the three Deviate Pythons beside him are killed first by GM hits, so that the boss alone is pulled")


# ---------------------------------------------------------------- wc-pythas (PY1-PY5, PY7)
def pythas_steps():
    def extra(ATT):
        return [EC(8147, 3670, "PY3: Thunderclap 8147 (6-8 s, then 6-11 s)", after="s1", anchor=ATT, plus=5, within=7, mn=1)]
    setup, fight = lord_card("wc-pythas", "he aggroes with his yell, Thunderclap and Lightning Bolt; under half he heals himself with Healing Touch; the kill (PY1-PY5, PY7)",
                             3670, "Lord Pythas", 87107, 2, "The coils of death will crush you", ("PY1", 6095, "PY2", "PY4", "PY7"),
                             ["Druid of the Fang"], "the Druid of the Fang", 3840, 2, 2700, 5187,
                             "PY5: Healing Touch on himself under half (castTarget 15)", extra, 90, None)
    return finish(setup, [fight])


add("wc-pythas", "Pythas", "Wailing Caverns: Lord Pythas (PY1-PY5, PY7) [C++ and rows, one card]",
    pythas_steps(), 90, COV_BOTH, "both",
    header=["The Druid of the Fang 6 yd from him dies to a GM hit first (setup). `.damage 2700` takes him from 5110 HP to about 47 %. Not read: Sleep (PY6, a party of "
            "One), the evade (PY8).",
            "The hit comes 2 s after the slot read, not 12 s (round 1, SHEET 9.2): in 12 s he cast five Lightning Bolts and two Thunderclaps, was out of mana when "
            "the hit came and went to melee, so Healing Touch (110 mana) never came on either world. The heal needs his mana, not only the HP."],
    trash="the Druid of the Fang beside him is killed first by a GM hit, so that the boss alone is pulled")


# ---------------------------------------------------------------- wc-serpentis (SE1-SE4, SE6)
def serpentis_steps():
    setup, fight = lord_card("wc-serpentis", "he aggroes with his yell and Lightning Bolt; under half he heals himself with Healing Touch; the kill (SE1-SE4, SE6)",
                             3673, "Lord Serpentis", 38148, 3, "I am the serpent king", ("SE1", 6096, "SE2", "SE3", "SE6"),
                             None, None, None, 8, 2400, 6778, "SE4: Healing Touch 6778 on himself under half (castTarget 15, 0 / 120 s)",
                             lambda ATT: [], 90, None)
    return finish(setup, [fight])


add("wc-serpentis", "Serpentis", "Wailing Caverns: Lord Serpentis (SE1-SE4, SE6) [C++ and rows, one card]",
    serpentis_steps(), 90, COV_BOTH, "both",
    header=["`.damage 2400` takes him from 4289 HP to about 44 %. Not read: Sleep (SE5, a party of One), the evade (SE7)."])


# ---------------------------------------------------------------- wc-mutanus (MU1, MU2, MU5)
def mutanus_steps():
    more = [say(".go xyz 142.7 254.0 -102.2 43", "FALLBACK, setup: Mutanus's Position[3], the spot the escort summons him at"), w(6),
            say(".npc summon 3654", "FALLBACK, setup: Mutanus is not spawned; a temporary summon runs his template's EventAI (the Halmgar precedent)"), w(3),
            gm_pick("Mutanus the Devourer"), w(1)]
    mchecks = [E("seen 3654 hp", after="s0", within=60, mn=1, premise=True, quote="Mutanus is summoned and seen; otherwise cannot judge")]
    setup = setup_step((".go creature 18675", 3678, "Disciple of Naralex", "into Wailing Caverns at the Disciple of Naralex"), [], more_acts=more,
                       more_checks=mchecks, text="a new instance; One hops to Mutanus's spot (GM on) and summons him")
    ATT = att(3654)
    a = list(PRO) + fight_pull("Mutanus the Devourer", 3654, "s1") + [w(1)] + slot_read(5, "sl1") + [w(24), shot("fight"), melee_off()]
    a += kill("Mutanus the Devourer", 3654, "kl") + [w(1)] + slot_read(5, "sl3")
    chk = [slot_check(5, 1, "sl1", "MU1: the aggro sets slot 5 = 1 (rule 1720975)"),
           EC(8150, 3654, "MU2: Thundercrack 8150, the first 6-12 s after the pull (list 36540: 8-10 s)", after="s1", anchor=ATT, plus=6, within=6, mn=1),
           E("start 8150 by 3654", any_=["spell 8150 by 3654"], after="s1", anchor=ATT, within=30, mn=2, quote="MU2: and again (repeat 10-12 s)"),
           EYES("fight", "Mutanus and One in the fight"),
           E("hp- 3654 0/", after="kl", within=10, mn=1, quote="MU5: Mutanus dies"),
           slot_check(5, 3, "sl3", "MU5: the death sets slot 5 = 3 (DONE) (rule 1720976)")]
    return finish(setup, [Step("Fight", "he aggroes (slot 5 = 1), Thundercracks twice; the kill (slot 5 = 3) (MU1, MU2, MU5)", a, chk)])


add("wc-mutanus", "Mutanus", "Wailing Caverns: Mutanus the Devourer, summoned (MU1, MU2, MU5) [C++ and rows, one card]",
    mutanus_steps(), 110, COV_BOTH, "both",
    header=["Mutanus has no spawn: the card summons him at Position[3] (FALLBACK). Not read: his nightmare despawn (wc-nightmare), Nightmare and Terrify (MU3, MU4, "
            "they need a second target), the evade (MU6)."])


# ================================================================ the Turtle and base bosses on either world ("any")
def skum_steps():
    setup = boss_setup(3674, "Skum", 87131)
    ATT = att(3674)
    a = list(PRO) + fight_pull("Skum", 3674, "s1") + [w(12)]
    a += (hp_to("Skum", 50, "h50b", "g50", dmg=gated_dmg(50, 15, 6944, 3)) + [say(".gps", GPS), w(2)] +
          hp_to("Skum", 25, "h25b", "g25", dmg=gated_dmg(25, 15, 6944, 3)) +
          hp_to("Skum", 15, "h15b", "h15", dmg=250) + [w(4), shot("flee"), melee_off()])
    a += kill("Skum", 3674, "kl")
    chk = [EC(6254, 3674, "SK1: Chained Bolt 6254 within 10 s of the pull", after="s1", anchor=ATT, within=10, mn=1),
           E("start 6254 by 3674", any_=["spell 6254 by 3674"], after="s1", anchor=ATT, before="g25", mn=2, quote="SK1: and again (4-7 s)"),
           F("target 3674 -> none", after="s1", before="g25", quote="SK2: he does not flee above 15 % (the gated steps keep him above it until g25); the flee drops his target on the wire"),
           E("target 3674 -> none", after="g25", before="kl", mn=1, quote="SK2: at 15 % he flees (rule 367402, command 47): his target drops"),
           E("move 3674 run to", after="g25", before="kl", mn=1, quote="SK2: and he runs (the flee movement on the wire)"),
           E("attempts to run away in fear", "chat", after="g25", within=16, mn=1, quote="SK2: the flee emote (rule 367402, command 47)"),
           EYES("flee", "SK2: Skum running away"),
           E("hp- 3674 0/", after="kl", within=10, mn=1, quote="Skum dies")]
    return finish(setup, [Step("Fight", "he Chained-Bolts; under 15 % he flees; the kill (SK1, SK2)", a, chk)])


add("wc-skum", "Skum", "Wailing Caverns: Skum, Chained Bolt and the flight at 15 percent (SK1, SK2) [one card, either world]",
    skum_steps(), 90, COV_ANY, "any",
    header=["Skum has no module line and no as_rows line: base EventAI on every world. The HP is stepped by gated GM hits: 2200-HP steps to "
            "under 50 %, 450-HP steps to under 25 % (`g25`), then 250-HP steps to under 15 % (`h15`); no step from at or above a gate can cross 15 %, "
            "with 3 points left for One's melee, so the flight is looked for from `g25`. A `.gps` between the steps puts a chat line inside SK2's "
            "no-flight window (round 1 had none there: cannot judge)."])


def verdan_steps():
    setup = boss_setup(5775, "Verdan the Everliving", 33974)
    ATT = att(5775)
    a = list(PRO) + fight_pull("Verdan the Everliving", 5775, "s1") + [w(34), shot("fight"), melee_off()]
    a += kill("Verdan the Everliving", 5775, "kl")
    chk = [EC(8142, 5775, "VE1: Grasping Vines 8142 within 18 s of the pull (One in melee: the rule's 0-8 yd range, 13-16 s)", after="s1", anchor=ATT, within=18, mn=1),
           E("start 8142 by 5775", any_=["spell 8142 by 5775"], after="s1", anchor=ATT, within=34, mn=2, quote="VE1: and again 12-18 s later"),
           EYES("fight", "Verdan and One in the fight"),
           E("hp- 5775 0/", after="kl", within=10, mn=1, quote="Verdan dies")]
    return finish(setup, [Step("Fight", "One holds melee on him: Grasping Vines, twice (VE1)", a, chk)])


add("wc-verdan", "Verdan", "Wailing Caverns: Verdan the Everliving, Grasping Vines (VE1) [one card, either world]",
    verdan_steps(), 80, COV_ANY, "any",
    header=["Base EventAI on every world. The rule fires only with the victim within 8 yd, so One holds melee on him throughout."])


def vangros_steps():
    setup = boss_setup(61965, "Vangros", 2582951, (),
                       [E("seen 5056 hp 0/", after="in", within=20, mn=1, premise=True,
                          quote="the Deviate Dreadfang 7 yd from him lies dead at its spawn (the pack within 17 yd is spawned as corpses), so that he alone is pulled; otherwise cannot judge")])
    ATT = att(61965)
    a = list(PRO) + fight_pull("Vangros", 61965, "s1") + [w(20), shot("fight"), melee_off()]
    a += kill("Vangros", 61965, "kl")
    chk = [EC(21055, 61965, "VA1: Crush Armor 21055 within 4 s of the pull (list 180303, 1 / 9 s). Red on both worlds until the data defect D15 is fixed: "
                            "castTarget 4 (a random hostile) needs a threat list, his flags_extra 2048 takes it away", after="s1", anchor=ATT, within=4, mn=1),
           E("start 21055 by 61965", any_=["spell 21055 by 61965"], after="s1", anchor=ATT, within=14, mn=2, quote="VA1: and again 8-11 s later"),
           EC(18670, 61965, "VA2: Knock Away 18670, 3-7 s after the pull (list 180303, 4 / 8-15 s)", after="s1", anchor=ATT, plus=3, within=4, mn=1),
           EYES("fight", "Vangros and One in the fight"),
           E("hp- 61965 0/", after="kl", within=10, mn=1, quote="Vangros dies")]
    return finish(setup, [Step("Fight", "he Crush-Armors and Knocks Away; the kill (VA1, VA2)", a, chk)])


add("wc-vangros", "Vangros", "Wailing Caverns: Vangros, Crush Armor and Knock Away (VA1, VA2) [one card, either world]",
    vangros_steps(), 70, COV_ANY, "any",
    header=["A Turtle addition with a spell list and no EventAI, the same on every world. The pack within 17 yd (a Dreadfang, a Venomwing, two Crocolisks) is "
            "spawned dead: round 1 saw every one at hp 0 on entry, so the old GM kills had nothing to kill and their premise could never hold. The premise now "
            "reads the Dreadfang's corpse on entry.",
            "VA1 is red on both worlds until SHEET D15 is fixed in the data: list 180303 casts Crush Armor at castTarget 4 (TARGET_T_HOSTILE_RANDOM, "
            "SelectAttackingTarget, needs CanHaveThreatList) and Vangros 61965 has flags_extra 2048 (NO_THREAT_LIST), so the cast never finds a target. "
            "Not a C++/rows parity defect: no module or as_rows line touches him. The clause stays as it is."])


def zandara_steps():
    setup = boss_setup(61968, "Zandara Windhoof", 2582954,
                       kill_nearby(["Kolkar Explorer", "Kolkar Truthseeker"]),
                       [E("hp- 61967 0/", any_=["hp- 61966 0/"], after="s0", within=40, mn=1, premise=True,
                          quote="the Kolkar beside her (Explorer 61967, Truthseeker 61966) died to the GM's hits, so that she alone is pulled; otherwise cannot judge")])
    ATT = att(61968)
    a = list(PRO) + fight_pull("Zandara Windhoof", 61968, "s1") + [w(16), shot("fight"), melee_off()]
    a += kill("Zandara Windhoof", 61968, "d")
    chk = [E("This is our birthright", "chat", after="s1", anchor=ATT, within=3, mn=1, quote="ZA1: the aggro say 30247 (rule 2200062)"),
           EC(15659, 61968, "ZA2: Chain Lightning 15659 within 4 s of the pull (list 180306, 0 / 10 s)", after="s1", anchor=ATT, within=4, mn=1),
           E("start 15659 by 61968", any_=["spell 15659 by 61968"], after="s1", anchor=ATT, within=14, mn=2, quote="ZA2: and again 9-12 s later"),
           EC(6982, 61968, "ZA3: Gust of Wind 6982, 3-7 s after the pull (list 180306, 4 / 11-14 s)", after="s1", anchor=ATT, plus=3, within=4, mn=1),
           E("never learn the secrets", "chat", after="d", within=3, mn=1, quote="ZA4: the death say (rule 2200063)"),
           EYES("fight", "Zandara and One in the fight")]
    return finish(setup, [Step("Fight", "she says her birthright line, Chain-Lightnings and Gusts of Wind; the kill and her death line (ZA1-ZA4)", a, chk)])


add("wc-zandara", "Zandara", "Wailing Caverns: Zandara Windhoof (ZA1-ZA4) [one card, either world]",
    zandara_steps(), 80, COV_ANY, "any",
    header=["A Turtle addition with EventAI 2200062-2200063 and a spell list, the same on every world. The Kolkar Explorer (11.7 yd) and Truthseeker (19.6 yd) die to the "
            "GM's hits first (setup); the premise needs one of them dead."],
    trash="the Kolkar Explorer and Truthseeker near her die first to GM hits, so that she alone is pulled")


# ================================================================ the five old cards leave
RETIRED = ("a36", "a36k4", "a44", "a44c", "ar23")


def retire():
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    kept = [x for x in lines if not (x.split("\t")[0] in RETIRED and len(x.split("\t")) > 1 and x.split("\t")[1] == DUNGEON)]
    text = nl.join(kept)
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


def main():
    seen = set()
    for c in CARDS:
        assert c.cid not in seen, c.cid
        seen.add(c.cid)
        write_card(c)
    retire()
    update_map(CARDS)
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("wc_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("wc_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
