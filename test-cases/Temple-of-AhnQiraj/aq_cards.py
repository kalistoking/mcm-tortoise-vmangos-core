"""Temple of Ahn'Qiraj cards, the ZG way: one card per boss, generated, never hand edited.

Edit this script and run it again, never a card.toml:  python test-cases/Temple-of-AhnQiraj/aq_cards.py [--check] [--map]
Spec: test-cases/Temple-of-AhnQiraj/SHEET.md (mechanic rows M/E/U/P). C++ tables: sheet-prep/molten-core/<boss>-cpp.md.
Uses the ZG generator's helpers (test-cases/ZulGurub/zg_cards.py). Engine mechanics layer 1 proved (docs/layer1-engine-case-table.md) are not re-proved.
These cards need no lab aid: the GM hops to the boss in a fresh instance and pulls him (map 531 has no `.lab instance done`: SHEET Open).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "ZulGurub"))
import zg_cards as Z  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
GENERATED_BY = "core:test-cases/Temple-of-AhnQiraj/aq_cards.py"
DUNGEON = "Temple of Ahn'Qiraj"
DISPLAY = "Temple of Ahn'Qiraj"
RELEASE = "the release named on the day of the run (the TC line is written then)"
DIRTY = []
CARDS = []

Z.UNBIND = ".instance unbind 531"
STREET = ".go xyz -7527 -1225 285.73 0"        # outside Blackrock Spire's lair door, leaves any instance
TRASH = ("the card plays in a fresh instance at its boss; nothing is killed first: the boss's own pack joins the pull and One is a god, "
         "the card reads the boss's casts only")


def to_outside(pre_out=()):
    return list(pre_out) + [Z.say(STREET, "FALLBACK, setup: out of any instance (the street hop)"), Z.w(6),
            Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"),
            Z.w(2), Z.mark("ub"), Z.say(Z.UNBIND, "FALLBACK, setup: the next entry is a new instance"),
            Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


def setup(text, name, guid):
    a = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at %s's spot" % name) + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the harvest finds a trace of its map"), Z.w(1)] + Z.ai_read(name)
    return Z.setup_step(text, a, Z.ai_checks(name))


class C:
    def __init__(self, cid, group, title, steps, est, header, lead="One", companion=None):
        self.cid, self.group, self.title, self.steps, self.est, self.header = cid, group, title, steps, est, header
        self.lead, self.companion = lead, companion or []
        self.setup_extra = None
        self.raid = False
        self.scaled_toml = None   # the [[scaled]] table of a tested-scaled card (scaled-constant testing, DECISIONS A39)
        self.env_sql = None   # [[env.sql]] text of a db-scaled card (applied and restored by trt play on a lab world)
        self.sql_files = {}   # name -> text, written to the card folder's sql/
        self.preconditions = None   # replaces the [preconditions] block
        self.anylab = False   # True: the card runs on a release and on a lab build, no [preconditions] lab line (the C++ world prints the CThun timer scale)
        self.timeout = Z.timeout_of(est)
        # a card that forced a roll or a pick ends by clearing the table: a leftover row bends the next card on the world
        if any(".lab roll force" in str(d.get("say", "")) or ".lab pick force" in str(d.get("say", ""))
               for st in self.steps for d, _ in st.actions):
            self.steps[-1].actions = list(self.steps[-1].actions) + [
                Z.say(".lab roll clear", "FALLBACK, a lab aid: the forced rolls and picks of this card are dropped, none stays on the world"), Z.w(1)]


def card(*a, **k):
    CARDS.append(C(*a, **k))


def spell(i, ent):
    return "start %d by %d " % (i, ent)


# (card id, group, name, entry, guid, hold seconds, [(row, spell, lo, hi, quote, extra any_ or None)], header lines)

NEEDS_KNOBS = ("clock", "trace_toggle", "timescale", "roll", "pick", "castfail", "rows_edit")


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
    if c.scaled_toml:
        exclusive = True
        if "db:" in c.scaled_toml:
            knobs.add("rows_edit")
    if c.env_sql or getattr(c, "sql_files", None):
        knobs.add("rows_edit")
    if knobs or reload:
        exclusive = True
    return {"map": 531, "instanced": True, "module": "mod-temple-of-ahnqiraj", "exclusive": exclusive,
            "knobs": [k for k in NEEDS_KNOBS if k in knobs], "two": "Two" in (c.companion or []), "reload": reload}


def needs_lines(c):
    n = needs_of(c)
    return ["[needs]", "map = %d" % n["map"], "instanced = %s" % Z.tv(n["instanced"]),
            "module = %s" % Z.jstr(n["module"]), "exclusive_world = %s" % Z.tv(n["exclusive"]),
            "knobs = %s" % Z.tv(n["knobs"]), "needs_two_bot = %s" % Z.tv(n["two"]),
            "reload = %s" % Z.tv(n["reload"]), ""]


def render(c):
    L = ["# GENERATED by test-cases/Temple-of-AhnQiraj/mc_cards.py -- edit the script and run it again, never this file.",
         "# Spec: test-cases/Temple-of-AhnQiraj/SHEET.md (the rows cited in the quotes). C++ run: w2. Rows run: w1.",
         "# TC release: %s" % RELEASE, "# Lead faction: One: Temple of Ahn'Qiraj is neutral raid content, One leads."]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    if getattr(c, "god_off", None):
        L += ["", "god_off_reason = %s" % Z.jstr(c.god_off)]
    if getattr(c, "verifies_restore", None):
        L += ["", "verifies_restore = [%s]" % Z.jstr(c.verifies_restore)]
    if getattr(c, "raid", False):
        L.append("companion = [%s]   # the bots of the party, brought in by the Party step of the card"
                 % ", ".join("{ name = %s, role = %s }" % (Z.jstr(n), Z.jstr(Z.COMPANION_ROLES.get(n, "dps"))) for n in c.companion))
    if getattr(c, "expect_fail", None):
        L += ["", "expect_fail = { %s }" % ", ".join("%s = %s" % (k, Z.tv(v)) for k, v in c.expect_fail.items())]
    L += ["", "timeout = %d" % c.timeout, 'trash = "keep"', "trash_why = %s" % Z.jstr(TRASH), "setup_reason = %s" % Z.jstr(
        "the Setup is the raid entry every card needs (unbind 531, the hop into a fresh instance at the boss's spot, the W2 read of the AI class) and kills nothing"),
        ""] + needs_lines(c) + ["[card]", "id = %s" % Z.jstr(c.cid),
        "title = %s" % Z.jstr(c.title), 'family = "aq"', "generated_by = %s" % Z.jstr(GENERATED_BY),
        'suites = ["TempleOfAhnQiraj"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = [", '  "modules/mod-temple-of-ahnqiraj/",', "]",
        "dungeon = %s" % Z.jstr(DISPLAY), "depends = [", '  "core:modules/mod-temple-of-ahnqiraj/",', '  "rows:Temple of Ahn\'Qiraj",', "]", "",
        ] + ([c.scaled_toml, ""] if c.scaled_toml else []) + (c.preconditions if c.preconditions else (["[preconditions]", 'lab = "any"', ""] if c.anylab else ["[preconditions]", "lab = false", ""])) + ["[env]", "party = %s" % Z.tv([c.lead] + list(c.companion)),
        "group = %s" % ("true" if c.companion else "false"), ""] + ([c.env_sql, ""] if c.env_sql else [])
    if c.setup_extra:
        L += ["[setup]"] + ["%s = %s" % (k, Z.tv(v)) for k, v in c.setup_extra.items()] + [""]
    for s in c.steps:
        L += ["[[step]]", "name = %s" % Z.jstr(s.name), "card_text = %s" % Z.jstr(s.text)]
        if s.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in s.actions:
            L.append("  %s,%s" % (Z.tv(d), ("   # " + cm) if cm else ""))
        L.append("]")
        if s.checks:
            L.append("checks = [")
            for d in s.checks:
                L.append("  %s," % Z.tv(Z.ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"



def put(path, text):
    old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
    if old != text:
        DIRTY.append(path)
        if not CHECK_ONLY:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)


def update_map():
    path = os.path.join(ROOT, "MAP.tsv")
    raw = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in CARDS}
    rows = [r for r in rows if r[0] not in mine] + [[c.cid, DUNGEON, c.group] for c in CARDS]
    rows.sort(key=lambda r: (r[1], r[2], r[0]))
    if not CHECK_ONLY:
        open(path, "w", encoding="utf-8", newline="").write(nl.join([head] + ["\t".join(r) for r in rows]) + nl)


RAID_LUA = (
    "function trtunit(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "if not TRTR then TRTR = CreateFrame('Frame') TRTR:RegisterEvent('CHAT_MSG_SYSTEM') TRTV = TRTV or {} trtord = {} "
    "TRTR:SetScript('OnEvent', function() local s = tostring(arg1) "
    "if string.find(s, '^Threat list for') then trtord = {} TRTV = {} end "
    "local _, _, v, n = string.find(s, '^%s*([%d%.e%+%-]+) %- Player (%a+)') "
    "if v then trtord[table.getn(trtord) + 1] = n TRTV[n] = tonumber(v) end end) end "
    "return 'raid helpers'")


def raid_join(names, hold=False, passive=False, summon=False, summon_mx=10):
    """The bots come in as a raid at One's spot; by default they then follow One into the fight and attack (so they are on the threat list)."""
    a = Z.join_acts(names, role=Z.COMPANION_ROLES, attack=False, summon=summon, summon_mx=summon_mx)
    for n in names:
        if hold:
            a += [Z.say(".bot stay %s" % n, "FALLBACK: %s holds where he stands" % n), Z.w(1)]
        if passive:
            a += [Z.say(".bot strategy +passive %s" % n, "FALLBACK: %s takes no action but staying" % n), Z.w(1)]
    a += [Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")]
    return a


def raid_premises(names, near=True):
    c = [Z.god_premise(n) for n in names] + ([Z.near_premise(n) for n in names] if near else [])
    c.append(Z.E("raid=%d" % (len(names) + 1), "lua", after="rj", within=5, mn=1, premise=True,
                 quote="the group is a raid of %d (One and the bots); otherwise cannot judge" % (len(names) + 1)))
    return c


def raid_steps(names, text, name, guid, join_spot=None, ai=True, summon=False, hold=False, summon_mx=10, near=True):
    """Setup with the bots logged out first, the Party step (they wait offline), the Hooks step, and the Join (at `join_spot`, out of the
    pack's sight; None = where One stands). `ai`: the setup reads the AI class of `name` (else only the hop)."""
    a = Z.start_acts() + to_outside(Z.pre_out_bots(names)) + Z.hop_to(guid, "into a fresh instance at %s's spot" % name) + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the harvest finds a trace of its map"), Z.w(1)] + (Z.ai_read(name) if ai else [])
    st = Z.setup_step(text, a, Z.ai_checks(name) if ai else [])
    party = Z.party_step(names)
    hook = Z.Step("Hooks", "the chat and threat capture for the next steps", [Z.lua(RAID_LUA, "the raid helpers and the threat capture"), Z.w(1)], [], control=True)  # q187: a step of one instant action has a console window with no length
    j = [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    if join_spot:
        j += [Z.say(join_spot, "One (GM) to the lair spot, far from the pack, where the bots join"), Z.w(6)]
    j += raid_join(names, hold=hold, summon=summon, summon_mx=summon_mx)
    join = Z.Step("Join", "the bots join the raid; One goes on to the boss", j, raid_premises(names, near), control=True)
    return [st, party, hook, join]


def force_pick(ent, who, mk, uses=1):
    """The lab aid: the next random pick of creature `ent` is player `who`; the mark `mk` is set before the say."""
    return [Z.mark(mk), Z.say(".lab pick force %d %s %d" % (ent, who, uses), "FALLBACK, a lab aid: the next random attacker pick of %d is %s" % (ent, who)), Z.w(1)]


def force_ok(ent, who, mk, uses=1):
    return Z.E("lab pick force %d %s x%d" % (ent, who, uses), "chat", after=mk, within=4, mn=1, premise=True,
               quote="Premise: the lab aid answered (a TW_LAB_TESTS build with the roll-force overlay); otherwise cannot judge")



SKERAM_E, SKERAM_GUID = 15263, 88075
SKERAM_PULL = ".go xyz -8317.75 2077.6 119.5 531"      # the 26 yd spot the old b294p1 pulled from


def card_skeram_explosion():
    """SK-M1, forced: more than three players in melee reach (four, or the cap) -> Arcane Explosion 26192, then again 8..18 s later
    (boss_skeram.cpp:205-221; rows:L574, script 1526334 + map timer 5311005). The repeat draw urand(8000,18000) is forced to 8000, so the
    second cast is 8 s after the first with a +-2 s tolerance, never a roll; the first 6..12 s draw is outside the force's scope and only measured."""
    names = ["Two", "Mago", "Kleri"]
    pre = raid_steps(names, "Setup: a new instance at Skeram's spot, the three bots join", "The Prophet Skeram", SKERAM_GUID, join_spot=None, ai=True)
    a = Z.pull_boss(SKERAM_E, "The Prophet Skeram", SKERAM_GUID, pw="pw")
    for n in names:
        a += [Z.say(".revive %s" % n, "FALLBACK: alive"), Z.w(1), Z.say(".summon %s" % n, "FALLBACK, a GM summon (`.bot summon` refuses a bot in combat): %s on One's spot beside Skeram" % n), Z.w(1)]
        a += [Z.say(".bot attack %s" % n, "the player's own bot command: %s attacks One's target" % n), Z.w(1)]
        a += [Z.say(".bot summon %s" % n, "FALLBACK: %s stands on One's spot beside Skeram, in his melee reach (r12 wire: the bots fought from range, so Earth Shock 26194 came, never 26192)" % n), Z.w(1)]
        a += [Z.say(".bot stay %s" % n, "FALLBACK: %s holds there" % n), Z.w(1)]
    # q190 w1: the bots came to his melee after the first 6..12 s draw had run out, and w1's first cast came 26 s after pw; the windows count from `cw`,
    # the mark set once the three bots stand beside him, and the crowd count is a premise (a late or short crowd is then "cannot judge", not a mystery)
    # q198/q202: `crowd n=3` (w2) and `n=2` (w1, Mago "could not execute attack", near=no right after the join): one bot stands outside 10 yd; the GM summon
    # works in combat, so each bot is summoned onto One's spot, again every 2 s, until it stands within 10 yd of him (up to 14 s each)
    for n in names:
        a += [Z.until("local u = trtunit('%s') return u ~= nil and CheckInteractDistance(u, 3) == 1" % n, every=2, mx=7, sayc=".summon %s" % n,
                      c="FALLBACK, a GM summon (works in combat): %s onto One's spot beside Skeram until he stands within 10 yd" % n)]
    a += [Z.w(1)]
    a += [Z.mark("cw"), Z.lua("local n = 1 for i = 1, GetNumPartyMembers() do local u = 'party' .. i if UnitExists(u) and CheckInteractDistance(u, 3) then n = n + 1 end end return 'crowd n=' .. n", "the crowd beside One: One and the bots within 10 yd of him"), Z.w(1)]
    a += [Z.say(".lab roll force %d 8000 18000 8000 1" % SKERAM_E, "FALLBACK, a lab aid: the repeat draw urand(8000,18000) of Skeram is 8000, once"), Z.w(1), Z.mark("rf")]
    a += [Z.keep_hold("trtA", 36, "The Prophet Skeram"), Z.w(1)]
    c = [Z.E("crowd n=4", "lua", after="cw", within=6, mn=1, premise=True,
             quote="Premise: four players (One and the three bots) stand within 10 yd of One beside Skeram, so his melee crowd is above the cap of three; otherwise cannot judge"),
         Z.E("lab roll force 15263 8000-18000 -> 8000 x1", "chat", after="pw", within=45, mn=1, premise=True,
             quote="Premise: the roll-force aid answered (a TW_LAB_TESTS build); otherwise cannot judge"),
         Z.E("spell 26192 by 15263", "wire", after="cw", within=30, mn=2, premise=True,
             quote="Premise: two Arcane Explosions within 30 s (first 6..12 s then forced 8 s) with four players in melee; otherwise cannot judge (the crowd count: UNVERIFIED that GM One counts)"),
         Z.E("spell 26192 by 15263", "wire", after="cw", within=30, mn=2,
             quote="SK-M1: Arcane Explosion 26192 comes twice in 30 s: the first at 6..12 s, the second 8 s after it (forced); the 1 s-sooner retry of rows is a tolerance, not judged (boss_skeram.cpp:205-221, rows:L574)")]
    fight = Z.Step("Fight", "Skeram is pulled with four players in melee: Arcane Explosion twice, the repeat forced to 8 s", a, c)
    card("aq-skeram-explosion", "Skeram", "Temple of Ahn'Qiraj: Skeram's Arcane Explosion on a crowd, repeat forced", Z.finish(pre[0], pre[1:] + [fight]), 170,
         ["SHEET row SK-M1 (E: C++ re-checks a too-small crowd after 1000 ms, rows on every AI update; docs/aq40-diff-static.md).",
          "UNVERIFIED: that the three bots stand in One's melee reach and count as players within Skeram's melee reach (GM state of One); the first lab run is the probe.",
          "Timing tolerance, not a roll: the first window is only measured, the second is forced to 8 s."],
         companion=names)
    CARDS[-1].raid = True


def card_skeram_two_melee():
    """SK-M1 below the cap (b294p2): One and Two in Skeram's melee reach are two players, not more than three: no Arcane Explosion 26192 (boss_skeram.cpp:205-221)."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at Skeram's spot, Two joins", "The Prophet Skeram", SKERAM_GUID, join_spot=None, ai=True)
    a = Z.pull_boss(SKERAM_E, "The Prophet Skeram", SKERAM_GUID, pw="pw")
    a += [Z.say(".summon Two", "FALLBACK, a GM summon (works in combat): Two on One's spot beside Skeram"), Z.w(1),
          Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target"), Z.w(1),
          Z.until("local u = trtunit('Two') return u ~= nil and CheckInteractDistance(u, 3) == 1", every=2, mx=7, sayc=".summon Two",
                  c="FALLBACK, a GM summon (works in combat): Two onto One's spot until he stands within 10 yd"), Z.w(1), Z.mark("cw"),
          Z.lua("local n = 1 for i = 1, GetNumPartyMembers() do local u = 'party' .. i if UnitExists(u) and CheckInteractDistance(u, 3) then n = n + 1 end end return 'crowd n=' .. n", "the crowd beside One"),
          Z.w(1), Z.keep_hold("trtA", 16, "The Prophet Skeram"), Z.w(1)]
    c = [Z.E("crowd n=2", "lua", after="cw", within=6, mn=1, premise=True,
             quote="Premise: exactly two players (One and Two) stand within 10 yd of One beside Skeram; otherwise cannot judge"),
         Z.F("spell 26192 by 15263", "wire", after="cw", within=14,
             quote="SK-M1: two players in melee are not more than three: no Arcane Explosion 26192 in 14 s (boss_skeram.cpp:205-221; the old b294p2)")]
    fight = Z.Step("Fight", "Skeram is pulled with two players in melee: no Arcane Explosion", a, c)
    card("aq-skeram-two-melee", "Skeram", "Temple of Ahn'Qiraj: Skeram's Arcane Explosion needs a crowd, two are none", Z.finish(pre[0], pre[1:] + [fight]), 120,
         ["SHEET row SK-M1 (below the cap). UNVERIFIED: that GM One and the bot count as two within his melee reach."], companion=names)
    CARDS[-1].raid = True


def card_skeram_truefulfillment():
    """SK-M3: True Fulfillment 785 on the nearest player within 40 yd, first at 15 s (boss_skeram.cpp:238-256, rows:L576). q930 (One alone: his only target
    and his victim) saw no cast on either world, the rows' cast failing every update, so the victim may be refused (the Rayn rows of the Scarlet Citadel
    say 'not his tank'). Here Two, the party's tank bot, is his victim and One, a plain player (god off, a large health pool), stands beside him without
    a hit: the nearest hostile player who is not the victim. The clause is the cast itself (spell 785 by Skeram)."""
    names = ["Two"]
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    pre = raid_steps(names, "Setup: a new instance at Skeram's spot, Two joins", name, guid, join_spot=None, ai=True)
    a = Z.pull_boss(ent, name, guid, pw="pw")
    a += [Z.say(".summon Two", "FALLBACK, a GM summon (works in combat): Two on One's spot beside Skeram"), Z.w(1),
          Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target, he is the victim"), Z.w(1),
          Z.mark("g0"), Z.lua("TargetUnit('player') return 'one self'", "One selects himself: .god off and .modify hp act on the selection"), Z.w(0.5),
          Z.say(".modify hp 500000", "FALLBACK: a large health pool FIRST, under the god, so his melee cannot end the run (q1007: god off first, One died 27 ms later)"), Z.w(1),
          Z.say(".god off", "FALLBACK: One is a plain player, a god refuses True Fulfillment"), Z.w(1),
          Z.say(".go creature %d" % guid, "FALLBACK, a GM hop: One onto Skeram's spot, so he is the NEAREST player (the module casts at the nearest and Two, a GM bot, is refused: q1042 refused:2 on every update)"), Z.w(1.5),
          Z.mark("a1"), Z.keep_hold("trtA", 30, name), Z.w(1)]
    c = [Z.prem_att(ent),
         Z.E("Mode GOD : [OFF]", "chat", after="g0", within=8, mn=1, premise=True, quote="Premise: One's god is off (`.god off` answers `Mode GOD : [OFF]`); a god refuses the cast"),
         Z.E("start 785 by %d" % ent, "wire", after="pw", within=50, mn=1, any_=["spell 785 by %d" % ent],
             quote="SK-M3: True Fulfillment 785 at the nearest player within 40 yd, counted from the pull: q1002 saw the first cast 6 s after the pull on both worlds, and the repeat is 20..30 s later, so one cast is due within 50 s (boss_skeram.cpp:238-256, rows:L576)")]
    fight = Z.Step("Fight", "Skeram fights Two: True Fulfillment is cast on a player beside him", a, c)
    card("aq-skeram-truefulfillment", "Skeram", "Temple of Ahn'Qiraj: Skeram's True Fulfillment on a plain player", Z.finish(pre[0], pre[1:] + [fight]), 130,
         ["SHEET row SK-M3.", "UNVERIFIED: that the spell refuses the victim (the reading of q930); the first run with Two as the victim is the check."],
         companion=names)
    CARDS[-1].raid = True
    CARDS[-1].god_off = "the card's subject is True Fulfillment, which a god refuses: the player plays without a god, with a large health pool"


def card_skeram_earthshock():
    """SK-M2: Earth Shock 26194 comes only at a victim he cannot reach in melee (boss_skeram.cpp:224-235, rows:L575). One stands in his melee
    reach for 12 s (no 26194), then goes 43 yd away (z 119.5 floor beside creature 87566) and the shock must come within 20 s (1..2 s repeat).
    One alone: no crowd, so no Arcane Explosion either. A True Fulfillment swap to another victim cannot happen, One is the only player."""
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    st = setup("Setup: a new instance at Skeram's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    a += [Z.mark("a1"), Z.keep_hold("trtA", 10, name), Z.w(1)] + Z.stop_melee()
    a += [Z.say(".go xyz -8301.26 2074.13 119.5 531", "FALLBACK, a GM hop: One 43 yd from Skeram, out of his melee reach"), Z.mark("far"),
          Z.keep_hold("trtA", 40, name), Z.w(1)]
    c = [Z.prem_att(ent),
         Z.F("start 26194 by %d" % ent, "wire", after="a1", within=10, quote="SK-M2: no Earth Shock while his victim is in melee reach (boss_skeram.cpp:224-235)"),
         Z.E("start 26194 by %d" % ent, "wire", after="far", within=20, mn=1,
             quote="SK-M2: Earth Shock 26194 at a victim out of melee reach, 1..2 s repeat (boss_skeram.cpp:224-235, rows:L575)"),
         Z.F("26192 by %d" % ent, "wire", after="a1", within=50,
             quote="SK-M1: no Arcane Explosion with only One in his melee (three or fewer players: the cap is three; boss_skeram.cpp:205-221; the old b294p2's one/two-in-reach forbid)"),
         Z.F("747 by %d" % ent, "wire", after="a1", within=50,
             quote="SK-M5/SK-M6: no Summon Images 747 above 75 % health (One only holds melee, Skeram stays near full health; boss_skeram.cpp; the old b294p2's no-split-above-75 forbid)")]
    fight = Z.Step("Fight", "Skeram: no Earth Shock in reach, the shock at a victim 43 yd away", a, c)
    card("aq-skeram-earthshock", "Skeram", "Temple of Ahn'Qiraj: Skeram's Earth Shock only out of melee reach", Z.finish(st, [fight]), 120,
         ["SHEET row SK-M2; replaces the flat b294p2's Earth Shock reading.",
          "UNVERIFIED: that One alone at 43 yd stays his victim under the keep hold (a first Blink at 15..20 s moves him; the shock is judged from `far`)."])


def card_sartura_hardenrage():
    """SA-U1: Sartura casts the hard enrage 27680 on herself 10 minutes after the pull, with an emote (boss_sartura.cpp:243-257, rows:L694). One
    (a god) pulls her and then only stands: the melee stops so her health stays above 20 % and the 8269 enrage does not mix in. The wait is wall clock
    (Z.w), not GetTime (GetTime runs behind the wall clock in a run), so the window is wide: nothing before 9 min, the cast within the next 3."""
    name, ent, guid = "Battleguard Sartura", 15516, 87648
    st = setup("Setup: a new instance at Sartura's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    # q438: she evaded 150 s in (cmd33, trace) because the chase carried her north over her own leash line (boss_sartura.cpp:264-269, Y > 1780; wire: run to Y 1780.8
    # at 14:43:38). One therefore stands SOUTH of her home (-8245.6 1711.2), where a chase never crosses the line.
    # q455: her Whirlwind knockback (26084, ~100 hits in the run) carries One away from the spot at about 2.7 yd/s; 150 s in he stood 400 yd off in the lower
    # tunnels and she and her guards evaded "unreachable" (w1 176 s, w2 388 s) -- no enrage can fire out of combat. One is therefore put back on the spot every 15 s.
    back = lambda: Z.say(".go xyz -8255 1692 -27.8 531", "One back on the spot: Sartura's Whirlwind knockback (26084) carries him away, and a victim far off makes her evade")
    a += [Z.w(2)] + Z.stop_melee() + [back(), Z.mark("p0"), Z.w(2)]
    for _ in range(36):
        a += [Z.w(15), back()]
    a += [Z.lua("return 'sartura 9 min'", "a read at 9 minutes: the window's edge is a line in the log"), Z.mark("e9")]
    for _ in range(12):
        a += [Z.w(15), back()]
    a += [Z.lua("return 'sartura 12 min'", "a read at 12 minutes: the end of the run"), Z.mark("e12")]
    c = [Z.prem_att(ent),
         Z.F("27680", "wire", after="p0", within=540, quote="SA-U1: no hard enrage before 9 minutes (boss_sartura.cpp:245-257)"),
         Z.E("27680", "wire", after="e9", within=180, mn=1,
             quote="SA-U1: the hard enrage 27680 comes about 10 minutes after the pull (boss_sartura.cpp:245-257, rows:L694)")]
    fight = Z.Step("Fight", "Sartura fights One for 12 minutes: the hard enrage after 10", a, c)
    card("aq-sartura-hardenrage", "Sartura", "Temple of Ahn'Qiraj: Sartura's hard enrage at 10 minutes", Z.finish(st, [fight]), 800,
         ["SHEET row SA-U1; a 12-minute real-time card, no scaling. The guards join the pull and hit the god; One does not hit back.",
          "UNVERIFIED: that the wire line for the self-cast carries `27680` as a plain substring (start/spell), that One survives and stays her victim for 12 min."])


def real_push(name, pct, mk, pre):
    """The push of Z.push_to, but on the REAL unit: the images carry the same name (q143: the third push's name pick took an image, 15275/93275 fell and
    the real one stayed at 48 %). The real Skeram is the one whose max health is the template's 466375; the pick cycles the near enemies for it."""
    n = Z.esc(name)
    sel = ("local ok = UnitName('target') == '%s' and UnitHealthMax('target') == 466375 "
           "if not ok then ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == '%s' and UnitHealthMax('target') == 466375 then ok = true break end end end "
           "return ok" % (n, n))
    return [Z.mark(pre), Z.until(sel, every=0.5, mx=16, c="the REAL Skeram is selected (name and the template max health 466375; the images have a smaller max)"),
            Z.until("return trtpct('%s') < %g" % (n, pct), every=1, mx=90, mk=mk, sayc=Z.GM_HIT % 30000, face=True,
                    c="FALLBACK: a GM hit of 30000, a second, until the real Skeram's health is below %g %% (the setup of the split)" % pct)]


def card_skeram_images_alone():
    """SK-M1 on images (audit row 'Arcane Explosion melee cap on images'): the images' melee cap is set in the boss's Aggro, which returns early for images,
    so an image's cap was read uninitialised (the module fix gives an image the boss's cap and rows 1526343 set 3/4). One alone is no crowd (the cap is 3):
    after the split under 75 % no Arcane Explosion 26192 may come from any of the three Skeram units for 28 s, whatever the image's own cap."""
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    st = setup("Setup: a new instance at Skeram's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(3)] + real_push(name, 74, "q1", "p1") + [Z.w(2), Z.mark("e1"), Z.w(28), Z.mark("fin")]
    c = [Z.prem_att(ent),
         Z.E("start 747 by 15263", "wire", after="p1", before="e1", mn=1, any_=["spell 747 by 15263"], premise=True,
             quote="Premise: the split under 75 % happened (Summon Images 747); otherwise cannot judge"),
         Z.E("/46637 at", "wire", after="p1", before="e1", mn=2, premise=True,
             quote="Premise: both images stand in the fight (their max health 46637 on the wire); otherwise cannot judge"),
         Z.F("spell 26192 by 15263", "wire", anchor="spell 747 by 15263", anchor_log="wire", plus=2, within=28,
             quote="SK-M1: with One alone (a crowd of 1, the cap is 3) no Skeram unit casts Arcane Explosion 26192, the images included: the image's cap is the boss's, not an uninitialised value (boss_skeram.cpp:164, :181; rows 1526343, rows:L1035-1036)")]
    fight = Z.Step("Fight", "Skeram is split under 75 %: One alone, no Arcane Explosion from the boss or his images", a, c)
    card("aq-skeram-images-alone", "Skeram", "Temple of Ahn'Qiraj: Skeram's images do not explode on one player", Z.finish(st, [fight]), 150,
         ["SHEET row SK-M1 (images, audit docs/parity-audit-aq40-2026-12-10.md row 5): an image's melee cap is initialised; one player is no crowd.",
          "UNVERIFIED: that a lone One in the room counts as a crowd of 1 for every image wherever it stands; the first run is the check. Needs the module package with the image-cap fix (7e1575b72) on w2."])


def card_skeram_images():
    """SK-M6: each split's images get the max health of the band he is in (boss_skeram.cpp:294-307; rows:L580, script 1526343): the split under
    75 % -> 10 % of the template max = 46637, under 50 % -> 20 % = 93275, under 25 % -> 50 % = 233187, current health = his percent at the split.
    Nothing random: he is taken to a known percent by GM hits. The wire's `seen 15263 hp <cur>/<max>` line carries the image's max.
    UNVERIFIED: after the first split the real Skeram and his images blink in unison, so the name pick of the next push may select an image
    (a hit on an image is read as the push, the split still comes from the real one's percent only when he is hit); the first lab run is the probe."""
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    st = setup("Setup: a new instance at Skeram's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    c = [Z.prem_att(ent)]
    for n, (pct, cap, band) in enumerate(((74, 46637, "75"), (49, 93275, "50"), (23, 233187, "25")), 1):
        a += [Z.w(3)] + (Z.stop_melee() if n == 1 else []) + Z.hop_to(guid, "One beside the REAL Skeram again (the images stand on the other platforms; a name pick took an image in r18000, the hits went to 0x...166a)", wait=3) + real_push(name, pct, "q%d" % n, "p%d" % n) + [Z.w(8), Z.mark("e%d" % n),
              Z.lua("local o = '' for i = 1, 20 do TargetNearestEnemy() if UnitName('target') == 'The Prophet Skeram' then o = o .. UnitHealthMax('target') .. ',' end end return 'imgmax%d=' .. o" % n,
                    "the max health of every Skeram unit near One (r18000: the wire `seen` of w1's second image of split 1 stays 466375/466375 while the first is 34637/46637)"),
              Z.w(1),
              Z.lua("local o = '' for i = 1, 20 do TargetNearestEnemy() if UnitName('target') == 'The Prophet Skeram' and UnitHealthMax('target') == %d then o = o .. 'P' .. math.floor(UnitHealth('target') * 100 / UnitHealthMax('target')) .. ',' end end return 'imgpct%d=' .. o" % (cap, n),
                    "the health percent of every image of this split (the ones with this band's max health)"),
              Z.w(1), Z.mark("r%d" % n)]
        c.append(Z.E("P%d," % (pct - 7), "lua", after="e%d" % n, before="r%d" % n, mn=1, any_=["P%d," % k for k in range(pct - 6, pct + 2)],   # the split is at < band, so the step may end one point above pct (24 seen under 25)
                     quote="SK-M6: an image of the split under %s %% takes his health percent at the split (%d %%, down to 7 points below it: one GM hit of 30000 is 6.4 %% of his health, so the split lands anywhere in that step; boss_skeram.cpp:294-307, the old b294p2 `p2 split pct`)" % (band, pct)))
        c.append(Z.E("start 747 by 15263", "wire", after="p%d" % n, before="e%d" % n, mn=1, any_=["spell 747 by 15263"], premise=True,
                     quote="Premise: the split under %s %% happened (Summon Images 747); otherwise cannot judge" % band))
        c.append(Z.E("/%d at" % cap, "wire", after="p%d" % n, before="r%d" % n, mn=2,
                     quote="SK-M6: BOTH images of the split under %s %% show max health %d on the wire (`seen 15263 hp <cur>/%d`): JustSummoned runs per image (boss_skeram.cpp:282-307, rows:L580, event 1526343); q226: the wire shows two such lines per split on both worlds" % (band, cap, cap)))
        # q620: a sample of the nearest enemies in round 2 met only the older images (46637); the new ones show up in the next sample, so the window runs to the next sample's end
        c.append(Z.E("%d," % cap, "lua", after="e%d" % n, **({"before": "r%d" % (n + 1)} if n < 3 else {"before": "r3"}), mn=1,
                     quote="SK-M6: the images of the split under %s %% have max health %d (boss_skeram.cpp:294-307, rows:L580, script 1526343)" % (band, cap)))
    fight = Z.Step("Fight", "Skeram is taken under 75, 50 and 25 %: each split's images get their band's max health", a, c)
    card("aq-skeram-images", "Skeram", "Temple of Ahn'Qiraj: Skeram's images, max health per split", Z.finish(st, [fight]), 200,
         ["SHEET row SK-M6 (equal in both engines: docs/aq40-diff-static.md); the caps are 10 / 20 / 50 % of the 466375 template max.",
          "UNVERIFIED: the push after a blink may select an image; the image's max is read from the wire's `seen 15263 hp <cur>/<max>` line."])


EYE, EYE_E, EYE_G = "Eye of C'Thun", 15589, 87559
CLAW_E = 15728


def card_cthun_claw(probe=False, after_grab=False):
    """CT-M8 + CT-M7: C'Thun's second phase, the giant claw (15728). Ground Tremor 6524 and Thrash 3391 every 6..12 s (boss_cthun.cpp:303-304, :871-872,
    rows:L790-791), forced to 6 s by `.lab roll force 15728 6000 12000 6000` (one pin for both timers; the C++ first roll in the constructor is outside the
    force's scope, the rows' first arming inside, so the first cast is only bounded 6..12 s and the repeat is the forced 6 s). CT-M7: the first claw is 8 s
    after the transition in C++ (k+12) but at the transition start in rows (k+4, rows:L797, L1392-1403): the card gives it 8 s of tolerance, one window
    k+2..k+18, never a roll. Two (2 million hp) pulls and is grabbed; One watches from outside. Not scaled: the old b294c5 scaled the other P2 clocks, the claw's
    8 s and 6..12 s are real.
    UNVERIFIED: that the claw stands in reach of a victim (the old card's GAP 1); the first lab run is the probe."""
    names = ["Two", "Mago"] if after_grab else ["Two"]   # q828/q829: Two and One were both eaten, so nobody stood outside the stomach and the 60 s spawn (SelectRandomAliveNotStomach) never fired: a third player stays outside
    # q832/q833: the bots joined at the Eye's feet and the Eye's beam killed Two (2769 hp, 5 s) before his god took; with Mago the join also lost a summon. After_grab: the bots join and take god at the temple's entrance, held, and are summoned to the Eye only at the pull
    ent = ".go xyz -8221.35 2014.34 129.07 531" if after_grab else None
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, the bots join" + (" at the temple's entrance" if after_grab else ""), EYE, EYE_G, join_spot=ent, hold=after_grab, ai=True, near=not after_grab)
    esc = Z.esc(EYE)
    a = [Z.mark("pull"),
         Z.lua("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then TargetUnit(u) return 'Two targeted' end end return 'Two not found'",
               "Two is selected for the next GM line"), Z.w(1),
         Z.say(".modify hp 2000000", "FALLBACK: Two has 2 million health, so the beams and the glare do not kill him (the .modify hp sets health AND max)"), Z.w(1),
         Z.say(".lab roll force %d 6000 12000 6000 400" % CLAW_E, "FALLBACK, a lab aid: every Tremor / Thrash draw of the giant claw is 6000 ms (400 uses: q232 w1 drew about 40 in one second)"), Z.w(1),
         ] + ([Z.say(".go creature %d" % EYE_G, "FALLBACK: One (GM) to the Eye's feet"), Z.w(6),
               Z.say(".summon Two", "FALLBACK, a GM summon: Two (god, 2 million hp) to the Eye's feet"), Z.w(1),
               Z.say(".summon Mago", "FALLBACK, a GM summon: Mago (god) to the Eye's feet"), Z.w(3)] if after_grab else []) + [
         Z.say(".bot attack Two", "the player's own bot command: Two attacks the Eye (the pull)"), Z.w(1),
         ] + ([Z.say(".bot attack Mago", "the player's own bot command: Mago fights too, a third player the grabs cannot all take"), Z.w(1)] if after_grab else []) + [
         Z.until("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then return UnitAffectingCombat(u) == 1 end end return false",
                 every=1, mx=25, mk="pulled", c="Two is in combat: the pull"),
         Z.say(".bot stay Two", "the player's own bot command: Two holds his place (q229/q230: a walking Two led One's `.appear` 60 yd from the claw)"), Z.w(1),
         Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(1),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(1),
         Z.say(".damage 1", "FALLBACK: a GM hit puts One in the fight"), Z.w(1),
         Z.lua("CastSpellByName('Attack') return 'attack'", "One attacks"), Z.w(1),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=10, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early (before the first wave of phase 1); `k` is his death, phase 2 starts"),
         Z.say(".gm on", "One GM while the first grab picks: its one candidate is Two"), Z.w(1),
         # q182 w1/w2: the grab is an instant cast, only `spell 26332 by player-<n>` is on the wire (no `start`), so the old wait ran its 30 s out and
         # One stayed a GM for them: no victim outside the stomach, no giant claw Tremor
         # q204-q206: the GIANT claw (15728) is born ~7 s BEFORE the first grab at a random point near its target Two (w1 -8555.7 2005.0 / -8577.5 1984.3, w2 -8576.9 1976.9
         # / -8591.0 1976.2 in four runs); a fixed spot misses it, and a teleport 9 s after the sighting came after its 5 s evade timer. One (a GM, no victim yet)
         # goes onto Two's spot the moment the claw is seen, before the grab takes Two; after the grab and `.gm off` he is the only player on its spot
         Z.wait_for("wire", "seen 15728 hp", 25, after="k", mk="gc", c="the giant claw tentacle is born"),
         ] + [
         # q238: the claw is seen at one place and One's `.appear` onto Two's spot lands elsewhere (q238 w2: the claw attacks One at once and stops at once, out of reach).
         # The claw's own `.gps` reply is read by a chat listener and One goes to those coordinates
         Z.lua("trtgps = nil local f = CreateFrame('Frame') f:RegisterEvent('CHAT_MSG_SYSTEM') f:SetScript('OnEvent', function() if arg1 and string.find(arg1, '^%s*X: ') and string.find(arg1, 'Z: ') then trtgps = arg1 end end) TargetByName('Giant Claw Tentacle', true) return 'claw selected ' .. tostring(UnitName('target'))", "a listener for the next `.gps` reply; the claw is selected"),
         Z.until("if UnitName('target') ~= 'Giant Claw Tentacle' then TargetByName('Giant Claw Tentacle', true) return false end return true", every=0.5, mx=8, c="q244: the selection comes a frame late: the claw is the target"),
         Z.say(".gps", "FALLBACK, a GM read: the claw's own coordinates"), Z.w(1),
         Z.lua("if not trtgps then return 'no gps reply' end local _, _, x, y, z = string.find(trtgps, 'X: ([%-%d%.]+) Y: ([%-%d%.]+) Z: ([%-%d%.]+)') if not x then return 'gps unparsed: ' .. trtgps end SendChatMessage('.go xyz ' .. x .. ' ' .. y .. ' ' .. z .. ' 531', 'SAY') return 'One to the claw ' .. x .. ' ' .. y .. ' ' .. z", "FALLBACK: One (a GM) onto the claw's own coordinates"), Z.w(2),
         ] + ([Z.say(".summon Two", "q260/q261: the claw drops Two at +3 s (he stands off its spot) and evades 5 s later, before One is a player: Two onto the claw's spot while One is still a GM, so the claw keeps a victim until the grab takes him at +6.8 s and One turns player 1 s later"), Z.w(0.5)] if after_grab else [
         Z.say(".gm off", "q235: One is a player OUTSIDE the stomach NOW, so the claw has him on its threat list before the grab takes Two (q235 w2: One became a victim 1 s before the 5 s evade, too late; the same pin flipped 3 times in 6 runs)"), Z.say(".gm visible on"), Z.w(0.5),
         Z.say(".summon Two", "q256: the C++ grab takes a RANDOM player outside the stomach (SelectRandomAliveNotStomach, the pick force does not reach it): One was eaten at +6.7 s and the claw lost its only victim after 16 s with no Tremor. Two stands on One's spot, so whoever is not grabbed stays the victim"), Z.w(0.5)]) +         force_pick(15727, "Two", "fp", 5) + [
         Z.wait_for("wire", "spell 26332 by", 30, after="k", mk="gr1", c="the first grab (26332), an instant cast: its `spell` line"), Z.w(1)] + ([
         Z.say(".gm off", "q259: the pick took Two (One was a GM, no candidate), now One is a player on the claw's spot and its only victim"), Z.say(".gm visible on"), Z.w(1)] if after_grab else [])
    if probe:
        # q227: reads placed BEFORE the `.appear` delayed One by 6 s, so the claw was 17-19 yd away and left on both worlds (identical reds). Now the reads
        # come after One stands on the claw's spot and is a player: 3 s on (in the claw's birth) and 7 s on (after its birth ended, before its 5 s evade)
        for n, wt in enumerate((2, 4)):
            a += [Z.w(wt), Z.mark("gp%d" % n),
                  Z.lua("TargetByName('Giant Claw Tentacle', true) return 'probe claw' .. %d .. ' ' .. tostring(UnitName('target')) .. ' victim ' .. tostring(UnitName('targettarget'))" % n, "the claw selected, its victim read"), Z.w(1),
                  Z.say(".gps", "FALLBACK, a GM read: the claw's coordinates"), Z.w(1),
                  Z.lua("TargetUnit('player') return 'probe self%d'" % n, "One selected"), Z.w(1),
                  Z.say(".gps", "FALLBACK, a GM read: One's coordinates"), Z.w(1)]
    if after_grab:
        # q836 w1: grabs every 10 s took Mago (14:20:54), Two (:21:04) and One (:21:14): all three in the stomach long before k+72, so the 60 s claw (SelectRandomAliveNotStomach)
        # had nobody to spawn at. Shortly before it is due One goes GM (never a candidate) to the ground and summons the bots out of the stomach to his spot
        a += [Z.w(48), Z.say(".gm on", "One (GM) is no candidate for the grab"), Z.w(1), Z.say(".go creature %d" % EYE_G, "FALLBACK: One out of the stomach to the Eye's feet"), Z.w(4),
              Z.say(".summon Two", "FALLBACK, a GM summon: Two out of the stomach onto the ground, so the 60 s giant claw has a player outside"), Z.w(1),
              Z.say(".summon Mago", "FALLBACK, a GM summon: Mago out of the stomach too"), Z.w(18)]
    else:
        a += [Z.w(12 if probe else 48)]
    a += [Z.mark("fin")]   # after_grab: k+12 first claw, k+72 the second (CT-M7 every 60 s)
    c = [force_ok(15727, "Two", "fp", 5),
         Z.E("start 26332 by", "wire", after="k", within=30, mn=1, premise=True,
              any_=["spell 26332 by"], quote="Premise: the first grab happened (the phase-2 clocks run); otherwise cannot judge"),
          Z.E("seen 15728 hp", "wire", after="k", within=18, mn=1,
              quote="CT-M7: the first giant claw comes 8 s after the transition (k+12 in C++; rows at the transition start k+4, rows:L797): one window k+2..k+18 with 8 s of tolerance (boss_cthun.cpp:288-293, rows:L797, L1392-1403)"),
          Z.F("seen 15728 hp", "wire", after="pull", before="k",
              quote="Must not: a giant claw in the first phase"),
          Z.E("spell 6524 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=(40 if probe else 16), mn=1, any_=["start 6524 by 15728"],
              quote="CT-M8 (window 16 s = 12 s + the 3 s birth + 1 s; the retired bots card held the same window, and the victim order of this card keeps the claw a victim): the claw's first Ground Tremor 6524 within 6..12 s of a birth plus the 3 s birth (boss_cthun.cpp:871, rows:L790)"),
          Z.E("spell 3391 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=(40 if probe else 16), mn=1, any_=["start 3391 by 15728"],
              quote="CT-M8: the claw's first Thrash 3391 within 6..12 s of its birth plus the 3 s birth (boss_cthun.cpp:872, rows:L791)"),
          Z.E("spell 6524 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=(50 if probe else 30), mn=2, any_=["start 6524 by 15728"],
              quote="CT-M8: with the draw forced to 6 s the Ground Tremor repeats: two in 30 s (boss_cthun.cpp:304, rows:L790)"),
          Z.E("spell 3391 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=(50 if probe else 30), mn=2, any_=["start 3391 by 15728"],
              quote="CT-M8: with the draw forced to 6 s the Thrash repeats: two in 30 s (boss_cthun.cpp:303, rows:L791)")]
    if after_grab:
        c.append(Z.E("seen 15728 hp", "wire", after="k", within=90, mn=2, per_unit=True,
                     quote="CT-M7: the giant claw spawns again 60 s after the first, a second giant claw guid by k+90 (boss_cthun.cpp:288-293, rows:L797)"))
    fight = Z.Step("Fight", "Two pulls the Eye, the Eye dies, phase 2: the giant claw's first spawn and its Tremor and Thrash at a forced 6 s", a, c)
    card("aq-cthun-claw-probe" if probe else ("aq-cthun-claw-tremor" if after_grab else "aq-cthun-claw"), "CThun", "Temple of Ahn'Qiraj: C'Thun's giant claw, spawn and Ground Tremor / Thrash", Z.finish(pre[0], pre[1:] + [fight]), 300 if after_grab else 240,
         ["SHEET rows CT-M8 (equal) and CT-M7 (E: the first claw is 8 s earlier in rows; docs/aq40-diff-static.md). Port of the old b294c5 without the scaled SQL.",
          "The claw's first spawn is a window k+2..k+18, an 8 s tolerance, never a roll; the Tremor / Thrash draw is forced to 6 s on both worlds (`.lab roll force 15728 6000 12000 6000`).",
          "UNVERIFIED: that the giant claw stands in reach of a victim (the old card's GAP 1) and that its triggered Tremor writes a `spell` line; the first lab run is the probe."],
         companion=names)
    CARDS[-1].raid = True




def card_cthun_claw_bots():
    """CT-M8 + CT-M7: C'Thun's second phase, the giant claw (15728). Ground Tremor 6524 and Thrash 3391 every 6..12 s (boss_cthun.cpp:303-304, :871-872,
    rows:L790-791), forced to 6 s by `.lab roll force 15728 6000 12000 6000` (one pin for both timers; the C++ first roll in the constructor is outside the
    force's scope, the rows' first arming inside, so the first cast is only bounded 6..12 s and the repeat is the forced 6 s). CT-M7: the first claw is 8 s
    after the transition in C++ (k+12) but at the transition start in rows (k+4, rows:L797, L1392-1403): the card gives it 8 s of tolerance, one window
    k+2..k+18, never a roll. Two (2 million hp) pulls and is grabbed; One watches from outside. Not scaled: the old b294c5 scaled the other P2 clocks, the claw's
    8 s and 6..12 s are real.
    Three bots (Two, Three, Mago, 2 million hp each) are the only victims: q210 showed One, a player after `.gm off`, is taken into the stomach within ~15 s, so the claw has nobody. One stays a GM throughout. UNVERIFIED: the bots stay out of reach of every grab at once; the first lab run is the probe."""
    names = ["Two", "Three", "Mago"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins", EYE, EYE_G, join_spot=None, ai=True)
    esc = Z.esc(EYE)
    a = [Z.mark("pull"),
         ] + [x for nm in ("Two", "Three", "Mago") for x in (
              Z.lua("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, '%s') then TargetUnit(u) return '%s targeted' end end return '%s not found'" % (nm, nm, nm), "%s is selected for the next GM line" % nm), Z.w(1),
              Z.say(".modify hp 2000000", "FALLBACK: %s has 2 million health (the .modify hp sets health AND max)" % nm), Z.w(1))] + [
         Z.say(".lab roll force %d 6000 12000 6000 400" % CLAW_E, "FALLBACK, a lab aid: every Tremor / Thrash draw of the giant claw is 6000 ms (400 uses: q232 w1 drew about 40 in one second)"), Z.w(1),
         Z.say(".bot attack Two", "the player's own bot command: Two attacks the Eye (the pull)"), Z.w(1),
         Z.until("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then return UnitAffectingCombat(u) == 1 end end return false",
                 every=1, mx=25, mk="pulled", c="Two is in combat: the pull"),
         Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(1),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(1),
         Z.say(".damage 1", "FALLBACK: a GM hit puts One in the fight"), Z.w(1),
         Z.lua("CastSpellByName('Attack') return 'attack'", "One attacks"), Z.w(1),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=10, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early (before the first wave of phase 1); `k` is his death, phase 2 starts"),
         Z.say(".gm on", "One GM: the grab and the claw pick among the bots only"), Z.w(1),
         # q214 w1+w2: the claw is born on ONE bot (w2 Three, 35 yd from One and the other bots); the first grab takes that very bot ~7-10 s later and the
         # other two stand out of its reach, so it evades (26234) with no Tremor/Thrash. All three bots on One's spot: any birth has two in reach after a grab
         Z.say(".summon Two", "FALLBACK: Two to One's spot"), Z.say(".summon Three", "FALLBACK: Three to One's spot"), Z.say(".summon Mago", "FALLBACK: Mago to One's spot"), Z.w(1),
         # q182 w1/w2: the grab is an instant cast, only `spell 26332 by player-<n>` is on the wire (no `start`), so the old wait ran its 30 s out and
         # One stayed a GM for them: no victim outside the stomach, no giant claw Tremor
         # q204-q206: the GIANT claw (15728) is born ~7 s BEFORE the first grab at a random point near its target Two (w1 -8555.7 2005.0 / -8577.5 1984.3, w2 -8576.9 1976.9
         # / -8591.0 1976.2 in four runs); a fixed spot misses it, and a teleport 9 s after the sighting came after its 5 s evade timer. One (a GM, no victim yet)
         # goes onto Two's spot the moment the claw is seen, before the grab takes Two; after the grab and `.gm off` he is the only player on its spot
         Z.wait_for("wire", "seen 15728 hp", 25, after="k", mk="gc", c="the giant claw tentacle is born"),
         Z.say(".gps", "FALLBACK, a GM read: where the selected unit stands (the last selection)"), Z.w(1),
         Z.lua("TargetByName('Giant Claw Tentacle', true) return 'claw ' .. tostring(UnitName('target'))", "the claw is selected for the position read"), Z.w(1),
         Z.say(".gps", "FALLBACK, a GM read: the claw's position (UNVERIFIED which line is whose; the claw read follows the lua line)"), Z.w(1),
         ] + [x for nm in ("Two", "Three", "Mago") for x in (
              Z.lua("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, '%s') then TargetUnit(u) return '%s ' .. tostring(UnitName('target')) end end return '%s not found'" % (nm, nm, nm), "%s is selected for the position read" % nm), Z.w(1),
              Z.say(".gps", "FALLBACK, a GM read: %s's position" % nm), Z.w(1))] + [
         Z.wait_for("wire", "spell 26332 by", 30, after="k", mk="gr1", c="the first grab (26332), an instant cast: its `spell` line"),
         Z.w(35), Z.mark("fin")]
    c = [Z.E("start 26332 by", "wire", after="k", within=30, mn=1, premise=True,
              any_=["spell 26332 by"], quote="Premise: the first grab happened (the phase-2 clocks run); otherwise cannot judge"),
          Z.E("seen 15728 hp", "wire", after="k", within=18, mn=1,
              quote="CT-M7: the first giant claw comes 8 s after the transition (k+12 in C++; rows at the transition start k+4, rows:L797): one window k+2..k+18 with 8 s of tolerance (boss_cthun.cpp:288-293, rows:L797, L1392-1403)"),
          Z.F("seen 15728 hp", "wire", after="pull", before="k",
              quote="Must not: a giant claw in the first phase"),
          Z.E("spell 6524 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=16, mn=1, any_=["start 6524 by 15728"],
              quote="CT-M8: the claw's first Ground Tremor 6524 within 6..12 s of its birth plus the 3 s birth (boss_cthun.cpp:871, rows:L790)"),
          Z.E("spell 3391 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=16, mn=1, any_=["start 3391 by 15728"],
              quote="CT-M8: the claw's first Thrash 3391 within 6..12 s of its birth plus the 3 s birth (boss_cthun.cpp:872, rows:L791)"),
          Z.E("spell 6524 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=30, mn=2, any_=["start 6524 by 15728"],
              quote="CT-M8: with the draw forced to 6 s the Ground Tremor repeats: two in 30 s (boss_cthun.cpp:304, rows:L790)"),
          Z.E("spell 3391 by 15728", "wire", anchor="seen 15728 hp", anchor_log="wire", plus=0, within=30, mn=2, any_=["start 3391 by 15728"],
              quote="CT-M8: with the draw forced to 6 s the Thrash repeats: two in 30 s (boss_cthun.cpp:303, rows:L791)")]
    fight = Z.Step("Fight", "Two pulls the Eye, the Eye dies, phase 2: the giant claw's first spawn and its Tremor and Thrash at a forced 6 s", a, c)
    card("aq-cthun-claw-bots", "CThun", "Temple of Ahn'Qiraj: C'Thun's giant claw, spawn and Ground Tremor / Thrash", Z.finish(pre[0], pre[1:] + [fight]), 240,
         ["SHEET rows CT-M8 (equal) and CT-M7 (E: the first claw is 8 s earlier in rows; docs/aq40-diff-static.md). Port of the old b294c5 without the scaled SQL.",
          "The claw's first spawn is a window k+2..k+18, an 8 s tolerance, never a roll; the Tremor / Thrash draw is forced to 6 s on both worlds (`.lab roll force 15728 6000 12000 6000`).",
          "UNVERIFIED: that the giant claw stands in reach of a victim (the old card's GAP 1) and that its triggered Tremor writes a `spell` line; the first lab run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def cthun_solo(text):
    """The Eye's solo pull: One (god) hops to the Eye in a fresh instance, drops GM and is taken by him; `pulled` = in combat."""
    st = setup(text, EYE, EYE_G)
    a = [Z.say(".god on", "FALLBACK: One cannot die while the Eye's beams and the glare run"), Z.w(1), Z.mark("pull"),
         Z.say(".gm off", "One is a player: the Eye takes him"), Z.w(1), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", 1, 15, mk="pulled", c="One is in combat: the pull")]
    pre = Z.E("start 26134 by 15589", "wire", after="pulled", within=14, mn=1, premise=True,
              quote="Premise: the Eye is pulled (Green Beam 26134); otherwise cannot judge")
    return st, a, pre


def card_cthun_eye_beam():
    """CT-M1 + CT-M2, real time (no scaled SQL): Green Beam 26134 every 3 s, the Dark Glare after 45 s (Rotate trigger 26137, 3 s cast), the glare
    38 s, the beam back 1 s after it (boss_cthun.cpp:269-277, :1089-1207; rows:L748-753). One is the only player: every random pick is him."""
    st, a, pre = cthun_solo("Setup: a new instance at the Eye of C'Thun, selected")
    a += [Z.wait_for("wire", "start 26137 by 15589", 70, after="pulled", mk="g1", c="the Rotate trigger: the Dark Glare starts"), Z.w(41), Z.mark("gbk"), Z.w(11),
           Z.wait_for("wire", "start 26137 by 15589", 60, after="gbk", mk="g2", c="the second Rotate trigger: the glare re-arms 45 s after the beam's return"), Z.w(46)]
    c = [pre,
         Z.E("start 26134 by 15589", "wire", after="pulled", within=14, mn=4,
             quote="CT-M1: the Green Beam 26134 every 3 s: four casts in 14 s (boss_cthun.cpp:276, :935; rows:L748-749)"),
         Z.E("start 26134 by 15589 at player", "wire", after="pulled", within=14, mn=4,
             quote="CT-M1: the Green Beam is cast at a player: all four casts in 14 s have One as the target (boss_cthun.cpp:276)"),
         Z.F("start 26137 by 15589", "wire", after="pulled", before="pulled+40",
             quote="Must not: the Dark Glare before 45 s of beams (boss_cthun.cpp:271, rows:L750)"),
         Z.E("start 26137 by 15589", "wire", after="pulled+40", within=20, mn=1,
             quote="CT-M2: the Rotate trigger 26137 comes about 45 s after the pull (boss_cthun.cpp:271, rows:L750-753)"),
         Z.E("aura+ 15589 26136", "wire", after="g1", within=6, mn=1, any_=["aura+ 15589 26009"],
             quote="CT-M2: the Eye starts to turn (Rotate aura 26136 / 26009) within 6 s of the trigger"),
         Z.E("spell 26029 by", "wire", after="g1+3", within=40, mn=1, any_=["start 26029 by"],
             quote="CT-M2: the Dark Glare 26029 hits during the 38 s of the turn (boss_cthun.cpp:272)"),
         Z.F("start 26134 by 15589", "wire", after="g1+4", before="g1+41",
             quote="Must not: a Green Beam during the glare (3 s cast + 38 s; the beam is back 1 s after it)"),
         Z.E("start 26134 by 15589", "wire", after="g1+41", within=8, mn=1,
             quote="CT-M2: 1 s after the glare the Green Beam is back (boss_cthun.cpp:273, :1207)"),
         Z.F("start 26137 by 15589", "wire", after="g1+42", before="g1+84",
             quote="Must not: the second Dark Glare earlier than 45 s after the beam's return (the old b294c2's re-arm forbid; boss_cthun.cpp:271, :1207)"),
         Z.E("start 26137 by 15589", "wire", after="g1+84", within=14, mn=1,
             quote="CT-M2: the Rotate trigger comes again 45 s after the beam's return, so the second glare turns (the old b294c2's second cycle; rows:L750-753)"),
         Z.E("aura+ 15589 26136", "wire", after="g2", within=6, mn=1, any_=["aura+ 15589 26009"],
             quote="CT-M2: the Eye turns a second time (Rotate aura 26136 / 26009) within 6 s of the second trigger"),
         Z.F("start 26134 by 15589", "wire", after="g2+4", before="g2+40",
             quote="Must not: a Green Beam during the second glare"),
         Z.E("start 26134 by 15589", "wire", after="g2+41", within=5, mn=1,
             quote="CT-M2: the beam is back after the second glare"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye is pulled alone: the beam every 3 s, then the Dark Glare after 45 s and the beam back after it, twice", a, c)
    card("aq-cthun-eye-beam", "CThun", "Temple of Ahn'Qiraj: C'Thun's Green Beam and Dark Glare", Z.finish(st, [fight]), 340,
         ["SHEET rows CT-M1, CT-M2 (real time; the old b294c1/c2 ran scaled SQL).",
          "UNVERIFIED: the glare's total length (3 s + 38 s) is read from the C++ constants; the first run is the probe."])


def card_cthun_eye_pull():
    """CT-M1 (pull + target rule): no pull from the temple's entrance (140 yd, 29 yd above his z band); the pull by Two from C'Thun's feet; the first three
    Green Beams (26134) go at the puller, later ones at a random raid member (boss_cthun.cpp:276, :935). Port of the old b294p10a krok 1+2."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins at the temple's entrance", EYE, EYE_G,
                     join_spot=".go xyz -8221.35 2014.34 129.07 531", hold=True, ai=True, near=False)
    two = "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then %s end end return 'Two not found'"
    a = [Z.say(".gm off", "One is a player at the entrance, as Two is"), Z.mark("ent"), Z.w(10), Z.say(".gm on", "One is a GM again"), Z.w(1),
         Z.lua(two % "TargetUnit(u) return 'Two targeted'", "Two is selected for the next GM line"), Z.w(1),
         Z.say(".modify hp 2000000", "FALLBACK: Two has 2 million health, so the beams and the glare do not kill him"), Z.w(1),
         Z.say(".go creature %d" % EYE_G, "FALLBACK: One (GM) to the Eye's feet"), Z.w(6),
         Z.mark("pull"), Z.mark("pulled"),
         Z.say(".summon Two", "FALLBACK, a GM summon: Two onto the Eye's feet is the pull (q826: the summon itself pulled, the first beam 0.05 s later)"), Z.w(3),
         Z.until(two % "return UnitAffectingCombat(u) == 1", every=1, mx=25, mk="inc", c="Two is in combat"),
         Z.say(".gm off", "One is a player: a pick candidate"), Z.say(".gm visible on"), Z.w(1),
         Z.pick(EYE, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON,
         Z.lua("return trtswing()", "One starts his swing (AttackTarget): in combat, so a pick candidate"), Z.SWING_SETTLE, Z.mark("one"), Z.w(40)]
    c = [Z.F("start 26134 by 15589", "wire", after="ent", before="ent+10",
             quote="Must not: a Green Beam while the raid stands at the entrance, 140 yd away (no pull from there)"),
         Z.F("attack start by 15589 on", "wire", after="ent", before="ent+10",
             quote="Must not: the Eye attacks anyone while the raid stands at the entrance"),
         Z.E("start 26134 by 15589", "wire", after="pulled", within=14, mn=1, premise=True, quote="Premise: the Eye is pulled (Green Beam 26134); otherwise cannot judge"),
         Z.E("start 26134 by 15589 at player-", "wire", after="pulled", within=9, mn=3, any_=None,
             quote="CT-M1: the first three Green Beams are at the puller, Two (boss_cthun.cpp:935)"),
         Z.F("start 26134 by 15589 at player [", "wire", after="pulled", before="pulled+8",
             quote="Must not: one of the first three beams at One, who did not pull"),
         Z.E("start 26134 by 15589 at player [", "wire", after="one", within=40, mn=1,
             quote="CT-M1: later beams pick a random raid member: One is picked at least once in 44 s (about 14 beams, even odds each)"),
         Z.E("start 26134 by 15589 at player-", "wire", after="one", within=40, mn=1,
             quote="CT-M1: later beams pick a random raid member: Two is picked again"),
         Z.FERR("ent")]
    fight = Z.Step("Fight", "The raid stands at the entrance, then Two pulls from the Eye's feet: the first beams at him, later ones at either", a, c)
    card("aq-cthun-eye-pull", "CThun", "Temple of Ahn'Qiraj: C'Thun's pull and the Green Beam's target", Z.finish(pre[0], pre[1:] + [fight]), 130,
         ["SHEET row CT-M1 (pull distance + beam target; port of the old b294p10a krok 1+2). Real time.",
          "UNVERIFIED: that `.summon Two` onto the Eye's feet leaves him a bot that `.bot attack` then pulls with; the first run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_eye_tentacle():
    """CT-M4: the first wave of eye tentacles (15726) of phase 1 comes after 45 s (CT-M3's ring); each Mind Flays a player, 26143
    (boss_cthun.cpp:311-312, :768-843; rows:L792)."""
    st, a, pre = cthun_solo("Setup: a new instance at the Eye of C'Thun, selected")
    a += [Z.wait_for("wire", "seen 15726 hp", 70, after="pulled", mk="t1", c="the first eye tentacle is born"), Z.w(20)]
    c = [pre,
         Z.E("seen 15726 hp", "wire", after="pulled", within=70, mn=1, premise=True, quote="Premise: the eye tentacles of phase 1 are born; otherwise cannot judge"),
         Z.E("spell 26143 by 15726", "wire", after="t1", within=20, mn=1, any_=["start 26143 by 15726"],
             quote="CT-M4: an eye tentacle Mind Flays a player (26143) after its birth (boss_cthun.cpp:311-312, rows:L792)"), Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye is pulled alone: after the first wave of eye tentacles one casts Mind Flay", a, c)
    card("aq-cthun-eye-tentacle", "CThun", "Temple of Ahn'Qiraj: C'Thun's eye tentacle Mind Flay", Z.finish(st, [fight]), 200,
         ["SHEET row CT-M4 (real time; the old b294c3 scaled the wave).",
          "UNVERIFIED: the tentacle stands in Mind Flay range of One; a flay on a resist retries after 1.5 s."])


def card_cthun_eye_ring():
    """CT-M3, real time: phase 1, a claw tentacle (15725) every 8 s and the ring of eight eye tentacles (15726) every 45 s
    (boss_cthun.cpp:269, :278, :1335-1336, :1590-1604; rows:L739-740). The old b294c3 scaled both; here One stands alone on the ground
    29.7 yd west of the Eye (the hamstring card's spot) and the birth counts are read."""
    st, a, pre = cthun_solo("Setup: a new instance at the Eye of C'Thun, selected")
    a += [Z.say(".go xyz -8607.27 1986.99 100.49 531", "FALLBACK: One on the ground 29.7 yd west of the Eye; the claws are born beside him"), Z.w(1),
          Z.wait_for("wire", "seen 15726 hp", 70, after="pulled", mk="ring", c="the first ring of eye tentacles is born"), Z.w(55)]
    c = [pre,
         Z.E("seen 15725 hp", "wire", after="pulled", within=36, mn=4,
             quote="CT-M3: a claw tentacle every 8 s: at least four births in 36 s (boss_cthun.cpp:278, :1335, rows:L739)"),
         Z.F("seen 15726 hp", "wire", after="pulled", before="pulled+40",
             quote="Must not: the ring of eye tentacles before 40 s (retail 45 s, boss_cthun.cpp:269, rows:L740)"),
         Z.E("seen 15726 hp", "wire", after="pulled+40", within=20, per_unit=True, mn=8,
             quote="CT-M3: the ring of eight eye tentacles about 45 s after the pull (boss_cthun.cpp:269, :1603, rows:L740)"),
         Z.E("seen 15726 hp", "wire", after="pulled+40", within=75, per_unit=True, mn=16,
             quote="CT-M3: the ring repeats 45 s later: sixteen eye tentacles in all by about 115 s after the pull (the old b294c3's next eight; boss_cthun.cpp:269, :1603)"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye is pulled alone: a claw tentacle every 8 s, the ring of eight eye tentacles after 45 s", a, c)
    card("aq-cthun-eye-ring", "CThun", "Temple of Ahn'Qiraj: C'Thun's claw tentacles and the eye ring of phase 1", Z.finish(st, [fight]), 260,
         ["SHEET row CT-M3 (real time; the old b294c3 ran scaled SQL x0.2 and also read the claw's re-emerge, which aq-cthun-claw-hamstring judges).",
          "UNVERIFIED: that 'seen 15725 hp' counts the claws born beside One (four in 36 s); the ring may be born in the same second as a claw."])


def card_cthun_weakness():
    """CT-M10, real time: both Flesh Tentacles (15802) dead = the emote and Weakened 26235 for 45 s (the Carapace 26156 is off), then the
    clocks restart: giant eye 38 s and the first grab 14.75 s after the weakness (boss_cthun.cpp:282-296, :1532-1538, :1628-1661; rows:L801-802).
    Two (a god, held by the party setup) only makes the map a raid so One can be a player; the eye dies early and the Flesh Tentacles die before the
    first grab (k+4+14.75)."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins", EYE, EYE_G, join_spot=None, ai=True)
    esc = Z.esc(EYE)
    a = [
         Z.mark("pull"), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", every=1, mx=15, mk="pulled", c="One is in combat: the pull"),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(2),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=8, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early; `k` is his death, the Flesh Tentacles stand at k+2.3"),
         Z.w(6), Z.mark("f0"),
         Z.lua("ClearTarget() TargetByName('Flesh Tentacle', true) return 'flesh1 ' .. tostring(UnitName('target'))", "the first Flesh Tentacle is selected"), Z.w(1),
         Z.say(".damage 99999999", "FALLBACK: the first Flesh Tentacle dies"), Z.w(1), Z.mark("f1"),
         Z.until("if UnitName('target') == 'Flesh Tentacle' and not UnitIsDead('target') then return true end ClearTarget() TargetByName('Flesh Tentacle', true) if UnitIsDead('target') then TargetNearestEnemy() end return false", every=1, mx=8, c="the second, living Flesh Tentacle is selected"),
         Z.mark("f2"), Z.say(".damage 99999999", "FALLBACK: the second Flesh Tentacle dies: the weakness starts"), Z.w(1),
         Z.w(2), Z.mark("hl"),
         Z.lua("ClearTarget() TargetByName(\"C'Thun\", true) return 'hold ' .. tostring(UnitName('target')) .. ' combat=' .. tostring(UnitAffectingCombat('player')) .. ' hp=' .. tostring(UnitHealth('player')) .. '/' .. tostring(UnitHealthMax('player'))",
               "One goes back to the body (the Flesh Tentacles are dead)"), Z.MELEE_ON, Z.w(1),
         Z.lua("TargetUnit('player') return 'heal self ' .. tostring(UnitName('target')) .. ' hp=' .. tostring(UnitHealth('player')) .. '/' .. tostring(UnitHealthMax('player'))", "PROBE: One selects himself"), Z.w(1),
         Z.say(".modify hp 500000", "PROBE: One is healed (one number sets health and max): is a low hp what keeps him out of the giant eye's pick?"), Z.w(1),
         Z.lua("ClearTarget() TargetByName(\"C'Thun\", true) return 'healed ' .. tostring(UnitName('target')) .. ' combat=' .. tostring(UnitAffectingCombat('player')) .. ' hp=' .. tostring(UnitHealth('player')) .. '/' .. tostring(UnitHealthMax('player'))",
               "PROBE: One is back on the body and swings, hp shown"), Z.w(1),
         Z.w(34), Z.mark("pr"),
         Z.lua("local r = '' for i = 1, GetNumRaidMembers() do local u = 'raid' .. i r = r .. ' [' .. tostring(UnitName(u)) .. ' combat=' .. tostring(UnitAffectingCombat(u)) .. ' dead=' .. tostring(UnitIsDead(u)) .. ' hp=' .. tostring(UnitHealth(u)) .. ']' end return 'probe combat=' .. tostring(UnitAffectingCombat('player')) .. ' target=' .. tostring(UnitName('target')) .. r",
               "PROBE: every raid member's combat state, death and hp just before the giant eye is due (f2+38)"),
         Z.wait_for("wire", "aura- 15727 26235", 60, after="f2", mk="we", c="the weakness ends"),
         Z.MELEE_OFF, Z.w(32),
         Z.mark("ex"), Z.walk_to(-8546.2, 1987.7, "One was eaten by the grab at we+15 (the second grab at we+25 eats Two, so nobody is outside the stomach when the giant eye is due at we+38, q422): he walks out through the punt trigger 4033, about 9 s; the giant eye retries until a player is in combat outside the stomach"),
         Z.mark("at"), Z.w(32), Z.mark("fin")]
    c = [Z.E("melee by player on 15802 99999999", "wire", after="f0", before="f2+2", mn=2, premise=True,
              quote="Premise: both Flesh Tentacles were struck dead (two lethal hits; the wire prints the `hp- 15802 0/` line for the first only when the death and the Weakened cast land in one packet: q405 w2); otherwise cannot judge"),
         Z.E("is weakened!", "chat", after="f2", within=3, mn=1, quote="CT-M10: the emote 'C'Thun is weakened!' when the second Flesh Tentacle dies (boss_cthun.cpp:1630-1634)"),
         Z.E("aura+ 15727 26235", "wire", after="f2", within=3, mn=1, quote="CT-M10: C'Thun gets Weakened 26235 (boss_cthun.cpp:1645)"),
         Z.E("aura- 15727 26156", "wire", after="f2", within=3, mn=1, quote="CT-M10: the Carapace 26156 leaves C'Thun (boss_cthun.cpp:1648)"),
         Z.F("aura- 15727 26235", "wire", after="f2", before="f2+40", quote="Must not: Weakened ends before 40 s (retail 45 s, boss_cthun.cpp:292)"),
         Z.E("aura- 15727 26235", "wire", after="f2+40", within=12, mn=1, quote="CT-M10: Weakened ends about 45 s after the second death"),
         Z.E("aura+ 15727 26156", "wire", after="we", within=6, mn=1, quote="CT-M10: the Carapace is back when the weakness ends (boss_cthun.cpp:1665-1676)"),
         Z.F("seen 15334 hp", "wire", after="f2+1", before="we", quote="Must not: a giant eye during the weakness (the weakened phase updates no tentacle timers, boss_cthun.cpp:1740-1752)"),
         Z.F("seen 15726 hp", "wire", after="f2+5", before="we", quote="Must not: eye tentacles during the weakness (boss_cthun.cpp:1740-1752; the first 38 s after the weakness ENDS)"),
         Z.F("seen 15728 hp", "wire", after="f2+5", before="we", quote="Must not: a giant claw during the weakness (boss_cthun.cpp:1740-1752; the first 8 s after the weakness ENDS; the clock restarts in ResetartUnvulnerablePhase at the end, not at the start)"),
         Z.F("spell 26332 by", "wire", after="f2", before="we+10", any_=["start 26332 by"], quote="Must not: a stomach grab during the weakness or in the first 10 s after it ends (the first one is 14.75 s after it ENDS; the old b294c6/b294p10e forbid ran to f2+57)"),
         Z.F("seen 15725 hp", "wire", after="f2+1", before="we", quote="Must not: a P1 claw tentacle 15725 during the weakness (boss_cthun.cpp:1740-1752; the old b294p10e's forbid)"),
         Z.E("spell 26332 by", "wire", after="we+10", within=12, mn=1, any_=["start 26332 by"], quote="CT-M10: the first stomach grab 14.75 s after the weakness ENDS (boss_cthun.cpp:296, :1538; the old b294p10e read it at f2+60)"),
         Z.E("seen 15334 hp", "wire", after="we+34", within=30, mn=1, quote="CT-M10: the first giant eye 38 s after the weakness ENDS (boss_cthun.cpp:295, :1740-1752), as soon as a player is in combat outside the stomach: both players are eaten by we+25, One walks out through 4033 at about we+41 (q422 w2: both in the stomach, `CThun pick: nobody`)"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye dies, both Flesh Tentacles die: C'Thun is weakened for 45 s, then the clocks restart", a, c)
    card("aq-cthun-weakness", "CThun", "Temple of Ahn'Qiraj: C'Thun's weakness when both Flesh Tentacles die", Z.finish(pre[0], pre[1:] + [fight]), 330,
         ["SHEET row CT-M10 (real time; the old b294c6 scaled the clocks x0.2 and judged the grab 14.75 s after).",
          "UNVERIFIED: the first grab after the weakness (14.75 s) is not judged here, it needs a victim; the giant eye window we+34..we+64 is the retry window of the pick once One has left the stomach."],
         companion=names)
    CARDS[-1].raid = True


WHISPERS = ["You are already dead.", "Your courage will fail.", "Your friends will abandon you.", "You will betray your friends.", "You will die.", "You are weak.", "Your heart will explode."]


def card_cthun_whisper():
    """CT-E1, real time: the first Whisper of C'Thun reaches a player 90 s after the instance exists (instance_temple_of_ahnqiraj.cpp:33-36,
    :151-152, :452-470; rows: the old b294c8). One (a GM, nothing pulls) stands at C'Thun's spawn. The 10 minute mute of the whispered player and the 30-60 s
    repeat are not read here (a 600 s wait): they stay a U row. The instance is created at the Setup hop, ~12 s after the `ub` mark, so the first
    whisper is read as a window after the step's own mark `w` (an early whisper is not judged: the Setup's length varies)."""
    st = setup("Setup: a new instance at C'Thun, selected", EYE, EYE_G)
    a = [Z.mark("w"), Z.w(105)]
    c = [Z.E("Death is close...", "chat", after="w", within=105, mn=1, any_=WHISPERS,
             quote="CT-E1: the first whisper of C'Thun reaches a player, 90 s after the instance exists (instance_temple_of_ahnqiraj.cpp:34, :452-462); the Setup before this mark took 11-75 s, so it comes 15-79 s after the mark"),
         Z.FERR("w")]
    fight = Z.Step("Fight", "One waits at C'Thun's spawn: the first whisper after ~90 s", a, c)
    card("aq-cthun-whisper", "CThun", "Temple of Ahn'Qiraj: C'Thun's first Whisper", Z.finish(st, [fight]), 200,
         ["SHEET row CT-E1 (real time; the old b294c8 scaled the first whisper to 18 s and read the mute, which stays a U row: 600 s).",
          "UNVERIFIED: that the whisper chat line reaches One as a GM and that `Death is close...` is the sender line the old card read."])


def card_cthun_transition():
    """CT-M6 + P2 clocks, real time: the Eye dies (`k`), 4 s later C'Thun's body transforms (26232) and takes the Carapace 26156, the Flesh Tentacles
    stand, and the phase-2 clocks run from k+4: the first giant claw 8 s (k+12, CT-M7, judged by aq-cthun-claw-tremor), the first grab 14.75 s (k+18.75), the first
    eye tentacles and the first giant eye 38 s (k+42) (boss_cthun.cpp:282-296, :1500-1538; rows:L741-743, L797-799). The Flesh Tentacles are NOT killed,
    so no weakness cuts the clocks. Two (a god) only makes the map a raid."""
    names = ["Two", "Mago"]   # q825: both players were eaten and nobody stood outside for the second giant eye (60 s repeat): a third player stays outside
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, the bots join at the temple's entrance", EYE, EYE_G, join_spot=".go xyz -8221.35 2014.34 129.07 531", hold=True, ai=True, near=False)
    esc = Z.esc(EYE)
    a = [Z.say(".go creature %d" % EYE_G, "FALLBACK: One (GM) from the entrance to the Eye's feet (q836: One stayed at the entrance, no pull, no k)"), Z.w(6),
         Z.mark("pull"), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", every=1, mx=15, mk="pulled", c="One is in combat: the pull"),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(2),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=8, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early; `k` is his death"),
         Z.w(10), Z.mark("hold"),
         Z.lua("ClearTarget() TargetByName(\"C'Thun\", true) return 'hold ' .. tostring(UnitName('target')) .. ' combat=' .. tostring(UnitAffectingCombat('player'))",
               "One selects the invulnerable body"), Z.MELEE_ON, Z.w(4),
         Z.MELEE_OFF, Z.w(1),
         Z.say(".summon Two", "FALLBACK, a GM summon from the entrance (q832/q833: the bots joined at the Eye and died or were eaten before the repeats): Two beside One"), Z.w(1),
         Z.say(".summon Mago", "FALLBACK, a GM summon: Mago beside One"), Z.w(3),
         Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target, the body, so he is in combat too: the first grab eats one of them and the giant eye (k+42) needs the other (q412: One alone was in the stomach, the pick found nobody)"),
         Z.say(".bot attack Mago", "the player's own bot command: Mago fights too, a third player"), Z.w(1),
         Z.w(15), Z.mark("hl"),
         Z.lua("TargetUnit('player') return 'heal self ' .. tostring(UnitName('target')) .. ' hp=' .. tostring(UnitHealth('player')) .. '/' .. tostring(UnitHealthMax('player'))", "PROBE: One selects himself"), Z.w(1),
         Z.say(".modify hp 500000", "PROBE: One is healed (one number sets health and max): is a low hp what keeps him out of the giant eye's pick?"), Z.w(1),
         Z.lua("ClearTarget() TargetByName(\"C'Thun\", true) return 'healed ' .. tostring(UnitName('target')) .. ' combat=' .. tostring(UnitAffectingCombat('player')) .. ' hp=' .. tostring(UnitHealth('player')) .. '/' .. tostring(UnitHealthMax('player'))",
               "PROBE: One selects the body again, hp shown (no swing: he is in the stomach by now, a swing there is refused)"), Z.w(1),
         Z.mark("pr"),
         Z.lua("local r = '' for i = 1, GetNumRaidMembers() do local u = 'raid' .. i r = r .. ' [' .. tostring(UnitName(u)) .. ' combat=' .. tostring(UnitAffectingCombat(u)) .. ' dead=' .. tostring(UnitIsDead(u)) .. ' hp=' .. tostring(UnitHealth(u)) .. ']' end return 'probe combat=' .. tostring(UnitAffectingCombat('player')) .. ' target=' .. tostring(UnitName('target')) .. ' dead=' .. tostring(UnitIsDead('player')) .. r",
               "PROBE: every raid member's combat state, death and hp just before the giant eye is due (k+36): is Two in combat while One is in the stomach?"),
         Z.w(1),
         Z.mark("ex"), Z.walk_to(-8546.2, 1987.7, "PROBE: both players were eaten by k+27 (q417: grabs at k+17 and k+27, so nobody is outside the stomach at k+42); One walks out through the punt trigger 4033 (b294c7), about 9 s: the giant eye retries until a player is in combat outside the stomach (k+42 to k+62)"),
         Z.mark("at"), Z.w(46),
         Z.say(".gm on", "One (GM) is no candidate for the grab or the eye's pick"), Z.w(1), Z.say(".go creature %d" % EYE_G, "FALLBACK: One out of the stomach to the Eye's feet (q840: the second giant eye needs a player outside, all were eaten)"), Z.w(4),
         Z.say(".summon Two", "FALLBACK, a GM summon: Two out of the stomach, so the 60 s giant eye has a player on the ground"), Z.w(1),
         Z.say(".summon Mago", "FALLBACK, a GM summon: Mago out of the stomach too"), Z.w(20), Z.mark("fin")]
    c = [Z.E("seen 15802 hp", "wire", after="k", within=8, mn=2, premise=True, quote="Premise: the Eye died and the two Flesh Tentacles stand; otherwise cannot judge"),
         Z.E("auras 15727: 26156 26232", "wire", after="k+2", within=8, mn=1, quote="CT-M6: the Carapace 26156 is on C'Thun's body at the transform (it was on it since it spawned: q403 wire, aura+ at first sight, 45 s before the Eye died), so the transform's aura list is Carapace plus 26232 (boss_cthun.cpp:1511-1514, :1537)"),
         Z.E("spell 26232 by", "wire", after="k+2", within=8, mn=1, any_=["start 26232 by", "aura+ 15727 26232", "spell 26232 on"],
             quote="CT-M6: the transform 26232 about 4 s after the Eye's death (boss_cthun.cpp:282, :1511)"),
         Z.E(" at -8571.0 1990.0 auras:", "wire", after="k", within=8, mn=1, quote="CT-M6: the first Flesh Tentacle (15802) stands at its fixed spot -8571 1990"),
         Z.E(" at -8525.0 1994.0 auras:", "wire", after="k", within=8, mn=1, quote="CT-M6: the second Flesh Tentacle (15802) stands at its fixed spot -8525 1994"),
         Z.F("seen 15725 hp", "wire", after="k+2", before="k+19", quote="Must not: a phase-1 claw tentacle (15725) after the Eye's death (the next would fall about k+7)"),
         Z.F("spell 26332 by", "wire", after="k", before="k+14", any_=["start 26332 by"], quote="Must not: a stomach grab before 14.75 s after the restart (boss_cthun.cpp:296, :1538)"),
         Z.E("spell 26332 by", "wire", after="k+14", within=14, mn=1, any_=["start 26332 by"],
             quote="CT-M6: the first stomach grab 14.75 s after the restart at k+4 (boss_cthun.cpp:296, :1538)"),
         Z.F("seen 15726 hp", "wire", after="k+3", before="k+34", quote="Must not: eye tentacles before 34 s after the Eye's death (first spawn 38 s after the restart, boss_cthun.cpp:294)"),
         Z.F("seen 15334 hp", "wire", after="k+3", before="k+34", quote="Must not: a giant eye before 34 s after the Eye's death (boss_cthun.cpp:295)"),
         Z.E("seen 15726 hp", "wire", after="k+34", within=18, per_unit=True, mn=8, quote="CT-M6: the first eight eye tentacles of phase 2 about 42 s after the Eye's death (boss_cthun.cpp:294, :1533)"),
         Z.E("seen 15334 hp", "wire", after="k+34", within=30, mn=1, quote="CT-M6: the first giant eye 42 s after the Eye's death (boss_cthun.cpp:295, :1534), as soon as a player is in combat outside the stomach: both players are eaten by k+27 (q417), One walks out through 4033 at about k+46 and the eye comes then (q419, retries to k+62)"),
         Z.E("seen 15726 hp", "wire", after="k+34", within=62, per_unit=True, mn=16, quote="CT-M6/CT-M8: the eye tentacles repeat 30 s later: sixteen in all by about k+96 (the old b294c5's second wave)"),
         Z.E("seen 15334 hp", "wire", after="k+34", within=75, per_unit=True, mn=2, quote="CT-M6/CT-M8: the giant eye repeats 60 s later: a second one by about k+109 (the old b294c5; two distinct units)"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye dies: C'Thun transforms, the grab, the eye tentacles and the giant eye follow on their clocks", a, c)
    card("aq-cthun-transition", "CThun", "Temple of Ahn'Qiraj: C'Thun's transition and the first clocks of phase 2", Z.finish(pre[0], pre[1:] + [fight]), 330,
         ["SHEET rows CT-M6 and the P2 first-spawn clocks of CT-M7 (real time; the old b294c5 scaled them x0.2 and also read the claw's Tremor/Thrash, which aq-cthun-claw-tremor judges).",
          "UNVERIFIED: the wire line of the transform 26232 (one of three forms is accepted); the windows leave 4 s of tolerance on each clock."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_punt():
    """CT-M9b, the stomach exit: the punt trigger 4033 and the landing in the ring of 4036, twice (the re-arm). One is the only candidate of the first grab
    (Two stays at the temple's entrance, out of combat), is eaten, walks onto areatrigger 4033 (-8546.2 1987.7): the visual 26093, Punt Upward 26224 at the punt, no melee by the punt creature
    (15922), the rise through 4034, the landing at z 95-106 (the Exit knockback then flings him about 57 yd from the ring at -8578 1987), the Exit knockback 26230 once, the acid 26476 gone. The 10 s grab
    cycle takes him again and a second walk onto 4033 must punt again: the trigger re-arms. Port of the old b294c7 (lab-free, no module toggle).
    UNVERIFIED: the second grab's timing (if it takes One before the landing reads, `ring ok` may come only from the second read); the Punt 26224 is on the
    server trace as a spell by 15922 on both worlds (q414 runs); the first run of this version is the check."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins at the temple's entrance and stays", EYE, EYE_G,
                     join_spot=".go xyz -8221.35 2014.34 129.07 531", ai=True, hold=True)
    esc = Z.esc(EYE)
    cap = ("TRTLAST = '' if not TRTF then TRTF = CreateFrame('Frame') TRTF:RegisterEvent('CHAT_MSG_SYSTEM') "
           "TRTF:SetScript('OnEvent', function() TRTLAST = (TRTLAST or '') .. tostring(arg1) .. ' ' end) end return 'ct cap reset'")
    def ring(tag):
        return ("local _, _, x, y, z = string.find(TRTLAST or '', 'X: (%S+) Y: (%S+) Z: (%S+)') x = tonumber(x) y = tonumber(y) z = tonumber(z) "
                "if not x then return 'punt " + tag + " gps none' end local d = math.sqrt((x + 8578) ^ 2 + (y - 1987) ^ 2) "
                "return 'punt " + tag + " land ' .. ((d <= 95 and z > 95 and z < 110) and 'ok' or 'bad') .. ' d=' .. string.format('%.1f', d) .. ' z=' .. string.format('%.1f', z)")
    a = [Z.say(".go creature %d" % EYE_G, "FALLBACK: One goes back to the Eye; Two stays at the entrance, ~140 yd away, a god out of combat: not a candidate of the grab"), Z.w(8),
         Z.mark("tk"),
         Z.mark("pull"), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", every=1, mx=15, mk="pulled", c="One is in combat: the pull"),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(1),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=12, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early; `k` is his death, phase 2 starts"),
         Z.wait_for("wire", "spell 26332 by", 30, after="k", mk="gr1", c="the first grab (26332): One is in the stomach"), Z.w(5),
         Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.w(1), Z.mark("st"), Z.say(".gps", "FALLBACK, a GM read: One's z in the stomach"), Z.w(3),
         Z.mark("w"), Z.walk_to(-8546.2, 1987.7, "One walks onto areatrigger 4033"), Z.mark("at"), Z.w(9),
         Z.lua(cap, "the .gps capture is reset"), Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.w(1),
         Z.say(".gps", "FALLBACK, a GM read: One's spot after the punt"), Z.w(1), Z.mark("ra"), Z.lua(ring("a"), "the landing read"), Z.w(1),
         Z.lua(cap, "the .gps capture is reset"), Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.w(1),
         Z.say(".gps", "FALLBACK, a GM read"), Z.w(1), Z.mark("rb"), Z.lua(ring("b"), "the landing read again (the second grab may take him from the ring)"),
         Z.wait_for("wire", "spell 26332 by", 40, after="at", mk="gr2", c="the second grab takes him again"), Z.w(4),
         Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.w(1), Z.say(".gps", "FALLBACK, a GM read"), Z.w(3),
         Z.mark("w2"), Z.walk_to(-8546.2, 1987.7, "the second walk onto 4033: the trigger must re-arm"), Z.mark("at2"), Z.w(10),
         Z.mark("fin")]
    c = [Z.E("spell 26332 by", "wire", after="k", within=30, mn=1, premise=True, any_=["start 26332 by"], quote="Premise: the first grab (26332) took One"),
         Z.E(" Z: -9", "chat", after="st", within=4, mn=1, quote="CT-M9: 3 s after the grab One is in the stomach (z about -99.7 on the floor)"),
         Z.E("aura+ player 26476 x1", "wire", after="k+16", within=20, mn=1, quote="CT-M9: in the stomach One takes Digestive Acid 26476"),
         Z.E("aura~ player 26476 x2", "wire", after="st", within=12, mn=1, quote="CT-M9: after 5 s in the stomach the Digestive Acid 26476 has two stacks"),
         Z.E("aura~ player 26476 x3", "wire", after="st", within=17, mn=1, quote="CT-M9: after another 5 s the Digestive Acid 26476 has three stacks"),
         Z.E("spell 26093 by 15922", "wire", after="w", within=28, mn=1, any_=["start 26093 by 15922"], quote="CT-D26: the punt visual 26093 from the punt creature (15922) after the step onto 4033"),
         Z.E("spell_go by 15922 on 15922 26224", "trace", after="w", within=28, mn=1, any_=["spell_start by 15922 on 15922 26224"], quote="CT-D26: at the punt (about 3 s after the visual) the cast Punt Upward 26224 of the punt creature (15922); it has no wire line (q486: 26224 is in the trace on both worlds)"),
         Z.F("attack start by 15922", "wire", after="w", before="w+32", any_=["melee by 15922"], quote="Must not: the punt creature (15922) attacks or hits the player in the body"),
         Z.E("land ok", "lua", after="at+8", within=10, mn=1, quote="CT-D27: One has landed up in the chamber (z 95-110, within 95 yd of the exit spot -8578 1987), not below and not in C'Thun; the Exit knockback 26230 flings him about 57 yd from the ring before the read (q410 on w1 and w2: -8627.0 2015.9 z 100.5, d 56.9), so the ring itself cannot be read 7 s after the punt"),
         Z.E("spell 26230 by 15800", "wire", after="w", within=24, mn=1, mx=1, quote="CT-D27: the Exit knockback 26230 exactly once at the first exit"),
         Z.E("aura- player 26476", "wire", after="at", within=30, mn=1, quote="CT-D27: after the exit the acid is gone"),
         Z.E("spell 26332 by", "wire", after="at+6", within=40, mn=1, any_=["start 26332 by"], quote="CT-D27: after the exit One is grabbable again"),
         Z.E("spell 26093 by 15922", "wire", after="w2", within=14, mn=1, any_=["start 26093 by 15922"], quote="CT-D26 re-arm: after the second grab the punt creature sends 26093 again (trigger 4033)"),
         Z.E("spell_go by 15922 on 15922 26224", "trace", after="w2", within=14, mn=1, any_=["spell_start by 15922 on 15922 26224"], quote="CT-D26 re-arm: the second punt casts Punt Upward 26224 again (read in the trace)")]
    fight = Z.Step("Fight", "One alone: the Eye dies, the first grab, a walk onto 4033 (punt and landing), the second grab and a second punt", a, c)
    card("aq-cthun-punt", "CThun", "Temple of Ahn'Qiraj: C'Thun's stomach exit, the punt trigger 4033 and the landing, twice", Z.finish(pre[0], pre[1:] + [fight]), 300,
         ["Port of the old b294c7 (CT-D26/D27) without the module toggle; the same clauses run on both worlds, lab = any.",
          "UNVERIFIED: the second grab's timing; the punt is read as Punt Upward 26224 by 15922 (it showed on the server trace of q414 on both worlds)."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_stomach_exit_spread():
    """CT-M9c, the stomach exit throws players different ways: the exit trigger 15800 casts the Exit knockback 26230 from the spot where the player is put
    (-8578 1986.8), so the landing bearing from that spot follows the 0.1 yd offset he is put at (instance_temple_of_ahnqiraj.cpp:603-619: a random direction;
    rows: one of four spots, +-x and +-y). One is eaten four times and walks onto 4033 each time; each landing is read as a bearing from the ring's centre.
    Four landings that all point the same way (within 25 degrees of the first) are the old defect: everybody thrown to one pile.
    UNVERIFIED: that the knockback's direction follows the offset this clearly (the first run is the probe; the bearings are in the lua lines)."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins at the temple's entrance and stays", EYE, EYE_G,
                     join_spot=".go xyz -8221.35 2014.34 129.07 531", ai=True, hold=True)
    esc = Z.esc(EYE)
    cap = ("TRTLAST = '' if not TRTF then TRTF = CreateFrame('Frame') TRTF:RegisterEvent('CHAT_MSG_SYSTEM') "
           "TRTF:SetScript('OnEvent', function() TRTLAST = (TRTLAST or '') .. tostring(arg1) .. ' ' end) end return 'ct cap reset'")
    def bearing(n):
        return ("local _, _, x, y = string.find(TRTLAST or '', 'X: (%S+) Y: (%S+)') x = tonumber(x) y = tonumber(y) "
                "if not x then return 'exit " + str(n) + " gps none' end TRTB = TRTB or {} local b = math.deg(math.atan2(y - 1986.8, x + 8578)) "
                "TRTB[" + str(n) + "] = b return 'exit " + str(n) + " bearing ' .. string.format('%.0f', b)")
    spread = ("local n = 0 local far = 0 local b1 = TRTB and TRTB[1] for i = 1, 4 do local b = TRTB and TRTB[i] if b then n = n + 1 "
              "if b1 then local d = math.abs(b - b1) if d > 180 then d = 360 - d end if d > 25 then far = far + 1 end end end end "
              "return 'exit spread n=' .. n .. ' far=' .. far .. ' ' .. ((n >= 3 and far >= 1) and 'ok' or 'bad')")
    a = [Z.say(".go creature %d" % EYE_G, "FALLBACK: One goes back to the Eye; Two stays at the entrance, a god out of combat: not a candidate of the grab"), Z.w(8),
         Z.mark("tk"),
         Z.mark("pull"), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", every=1, mx=15, mk="pulled", c="One is in combat: the pull"),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(1),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=12, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early; `k` is his death, phase 2 starts"),
         Z.lua("TRTB = {} return 'bearings reset'", "the bearings are collected from here")]
    prev = "k"
    for n in (1, 2, 3, 4):
        a += [Z.wait_for("wire", "spell 26332 by", 45, after=prev, mk="gr%d" % n, c="grab %d (26332): One is in the stomach" % n), Z.w(5),
              Z.mark("w%d" % n), Z.walk_to(-8546.2, 1987.7, "One walks onto areatrigger 4033"), Z.mark("at%d" % n), Z.w(9),
              Z.lua(cap, "the .gps capture is reset"), Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.w(1),
              Z.say(".gps", "FALLBACK, a GM read: One's spot after the exit"), Z.w(1), Z.lua(bearing(n), "the landing bearing %d" % n)]
        prev = "at%d" % n
    a += [Z.lua(spread, "the spread of the four bearings"), Z.mark("fin")]
    c = [Z.E("spell 26332 by", "wire", after="k", within=45, mn=1, premise=True, any_=["start 26332 by"], quote="Premise: the first grab (26332) took One"),
         Z.E("spell 26230 by 15800", "wire", after="w1", within=24, mn=1, premise=True, quote="Premise: the Exit knockback 26230 fired at the first exit"),
         Z.E("spell 26230 by 15800", "wire", after="w4", within=24, mn=1, quote="CT-M9: the Exit knockback 26230 fires at the fourth exit too (no exit is skipped)"),
         Z.E("exit spread n=", "lua", after="at4", within=40, mn=1, premise=True, quote="Premise: at least three of the four landings could be read"),
         Z.E(" ok", "lua", after="at4", within=40, mn=1, quote="CT-M9c: the landings do not all point one way (at least one of them is more than 25 degrees from the first): the exit puts each player 0.1 yd off the spot in a random direction"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "One alone: the Eye dies, four grabs and four walks onto 4033, the landing bearings are compared", a, c)
    card("aq-cthun-stomach-exit-spread", "CThun", "Temple of Ahn'Qiraj: C'Thun's stomach exit throws players in different directions", Z.finish(pre[0], pre[1:] + [fight]), 420,
         ["SHEET CT-M9c (instance_temple_of_ahnqiraj.cpp:603-619). One card for both worlds; the rows put the player at one of four spots 0.1 yd off 4036's spot.",
          "UNVERIFIED: the landing bearing follows the offset; the first run is the probe (the bearings are in the lua lines `exit N bearing`). A real pass has the four bearings spread, not all within 25 degrees."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_grasp_gone():
    """CT-M12, the three Grasps of C'Thun (180745, db guids 21797-21799) go the moment C'Thun is done (instance_temple_of_ahnqiraj.cpp:411-416); the rows
    hid them only when the object loaded. The Eye dies, both Flesh Tentacles die (the weakness, as aq-cthun-weakness), then C'Thun's body takes a lethal
    hit: the three Grasps must leave the stream within 4 s of the death, and not before it.
    UNVERIFIED: that the Grasps are streamed to One before the death (the premise reads it); the first run is the probe."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins", EYE, EYE_G, join_spot=None, ai=True)
    esc = Z.esc(EYE)
    a = [Z.mark("pull"), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"),
         Z.until("return UnitAffectingCombat('player') == 1", every=1, mx=15, mk="pulled", c="One is in combat: the pull"),
         Z.lua("TargetByName('%s', true) return 'eye ' .. tostring(UnitName('target'))" % esc, "the Eye is selected"), Z.w(2),
         Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target')" % (esc, esc),
                 every=1, mx=8, mk="k", sayc=".damage 99999999", c="FALLBACK: the Eye dies early; `k` is his death, the Flesh Tentacles stand at k+2.3"),
         Z.w(6), Z.mark("f0"),
         Z.lua("ClearTarget() TargetByName('Flesh Tentacle', true) return 'flesh1 ' .. tostring(UnitName('target'))", "the first Flesh Tentacle is selected"), Z.w(1),
         Z.say(".damage 99999999", "FALLBACK: the first Flesh Tentacle dies"), Z.w(1), Z.mark("f1"),
         Z.until("if UnitName('target') == 'Flesh Tentacle' and not UnitIsDead('target') then return true end ClearTarget() TargetByName('Flesh Tentacle', true) if UnitIsDead('target') then TargetNearestEnemy() end return false", every=1, mx=8, c="the second Flesh Tentacle is selected"),
         Z.mark("f2"), Z.say(".damage 99999999", "FALLBACK: the second Flesh Tentacle dies: the weakness starts"), Z.w(3),
         Z.lua("ClearTarget() TargetByName(\"C'Thun\", true) return 'cthun ' .. tostring(UnitName('target'))", "C'Thun's body is selected"), Z.w(1),
         # q956: the Grasps vanish in the same ms as his death; `cd0` is set right before the lethal hit (a mark set after the client sees the death came 1.5 s late)
         Z.mark("cd0"), Z.say(".damage 99999999", "FALLBACK: C'Thun's body dies (weakened): `cd0` is right before his death"),
         Z.until("if UnitName('target') ~= \"C'Thun\" then ClearTarget() TargetByName(\"C'Thun\", true) return false end return UnitIsDead('target')",
                 every=1, mx=10, mk="cd", sayc=".damage 99999999", c="FALLBACK: C'Thun's body is dead (the hit again if it was not)"),
         Z.w(6), Z.mark("fin")]
    c = [Z.E("melee by player on 15802 99999999", "wire", after="f0", before="f2+2", mn=2, premise=True,
             quote="Premise: both Flesh Tentacles were struck dead; otherwise cannot judge"),
         # (no go+ premise: q956 the three Grasps are streamed at the entry, 41 s before the pull, in the Setup; the go- count below is the proof they stood)
         Z.F("go- 180745", "wire", after="pull", before="cd0", quote="Must not: a Grasp of C'Thun leaves before C'Thun is done"),
         Z.E("go- 180745", "wire", after="cd0", within=4, mn=3, quote="CT-M12: the three Grasps of C'Thun (db guids 21797-21799) leave the stream within 4 s of C'Thun's death (inst:411-416)"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye dies, both Flesh Tentacles die, C'Thun's body dies: the Grasps go", a, c)
    card("aq-cthun-grasp-gone", "CThun", "Temple of Ahn'Qiraj: the Grasps of C'Thun go when C'Thun is done", Z.finish(pre[0], pre[1:] + [fight]), 150,
         ["SHEET CT-M12 (instance_temple_of_ahnqiraj.cpp:411-416). One card for both worlds; the rows hide them with SET_VISIBILITY in C'Thun's death script (1572708).",
          "UNVERIFIED: the Grasps are streamed to One before the death and the vanishing reads as `go- 180745`; the first run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_claw_taunt():
    """CT-M5 (taunt branch): the claw tentacle (15725) bites Two; One taunts it (355): it attacks One and, in the window of the taunt, bites no one else
    (boss_cthun.cpp claw tentacle AI; rows:L778-783). Port of the old b294c4: Two (2 million hp) pulls and holds; One is a GM until the claw has bitten."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins", EYE, EYE_G, join_spot=None, ai=True)
    esc = Z.esc(EYE)
    two = "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then %s end end return 'Two not found'"
    a = [Z.mark("pull"),
         Z.lua(two % "TargetUnit(u) return 'Two targeted'", "Two is selected for the next GM line"), Z.w(1),
         Z.say(".modify hp 2000000", "FALLBACK: Two has 2 million health, so the beams and the glare do not kill him"), Z.w(1),
         Z.say(".bot attack Two", "the player's own bot command: Two attacks the Eye (the pull)"), Z.w(1),
         Z.until(two % "return UnitAffectingCombat(u) == 1", every=1, mx=25, mk="pulled", c="Two is in combat: the pull"),
         Z.say(".bot stay Two", "the player's own bot command: Two holds his place"), Z.w(1),
         Z.wait_for("wire", "seen 15725 hp", 30, after="pulled", mk="cl1", c="the first claw tentacle is born"),
         Z.w(2),
         # q643 w1/w2: the claw keeps biting Two after the taunt: a taunter out of the claw's melee reach has his threat reset (boss_cthun.cpp:473-485,
         # CanReachWithMeleeAutoAttack), so One (GM) goes onto the selected claw's own coordinates first, then turns player and taunts that claw
         Z.lua("trtgps = nil local f = CreateFrame('Frame') f:RegisterEvent('CHAT_MSG_SYSTEM') f:SetScript('OnEvent', function() if arg1 and string.find(arg1, '^%s*X: ') and string.find(arg1, 'Z: ') then trtgps = arg1 end end) TargetByName('Claw Tentacle', true) return 'claw selected ' .. tostring(UnitName('target'))", "a listener for the next `.gps` reply; the claw is selected"), Z.w(1),
         Z.say(".gps", "FALLBACK, a GM read: the claw's own coordinates"), Z.w(1),
         Z.lua("if not trtgps then return 'no gps reply' end local _, _, x, y, z = string.find(trtgps, 'X: ([%-%d%.]+) Y: ([%-%d%.]+) Z: ([%-%d%.]+)') if not x then return 'gps unparsed: ' .. trtgps end SendChatMessage('.go xyz ' .. x .. ' ' .. y .. ' ' .. z .. ' 531', 'SAY') return 'One to the claw ' .. x .. ' ' .. y .. ' ' .. z", "FALLBACK: One (a GM) onto the claw's own coordinates, inside its melee reach"), Z.w(1.5),
         Z.say(".gm off", "One is a player: a taunt candidate"), Z.say(".gm visible on"), Z.w(0.5),
         Z.lua(two % "TargetUnit(u) return 'Two targeted'", "Two is selected again: he walked 7 yd off the claw in q1014 (w1), so One would stand out of its reach"),
         Z.say(".appear Two", "FALLBACK: One onto Two's spot again, right before the taunt (a taunter out of the claw's reach loses its threat on both worlds)"), Z.w(1.0),
         Z.lua("TargetByName('Claw Tentacle', true) return 'claw ' .. tostring(UnitName('target'))", "the claw is selected"), Z.w(0.5), Z.mark("tn"),
         Z.say(".cast 355 triggered", "FALLBACK: Taunt 355 on the selected claw"), Z.w(1.5), Z.say(".cast 355 triggered", "FALLBACK: Taunt again"), Z.w(1.5),
         Z.say(".cast 355 triggered", "FALLBACK: Taunt again"), Z.w(4), Z.mark("tf"),
         Z.say(".gm on", "One is a GM again"), Z.w(1)]
    c = [Z.E("seen 15725 hp", "wire", after="pulled", within=30, mn=1, premise=True, quote="the first claw tentacle (15725) is born; otherwise cannot judge"),
         Z.E("attack start by 15725 on player-", "wire", after="cl1", within=8, mn=1, premise=True,
             quote="the claw attacks Two (One is a GM, no candidate); otherwise cannot judge"),
         Z.E("attack start by 15725 on player [", "wire", after="tn", within=5, mn=1,
             quote="CT-M5 taunt: after Taunt 355 the claw starts attacking One"),
         Z.E("melee by 15725 on player ", "wire", after="tn+0.5", within=1.5, mn=1,
             quote="CT-M5 taunt: in the window of the taunt a claw hits One"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "Two pulls the Eye, a claw bites him, One taunts it", a, c)
    card("aq-cthun-claw-taunt", "CThun", "Temple of Ahn'Qiraj: C'Thun's claw tentacle and the taunt branch", Z.finish(pre[0], pre[1:] + [fight]), 90,
         ["SHEET row CT-M5 (taunt branch; port of the old b294c4). Real time.",
          "No forbid on Two: several claw guids bite at once and the clause cannot tell the taunted claw from the others (q645 w1: a second claw bit Two 1.2 s after the taunt); the taunt branch is read as the target switch (attack start on One) plus a hit on One. q643: One taunted from out of the claw's reach and the claw kept biting Two; One now stands on the claw's own coordinates before the taunt. UNVERIFIED: that several claws do not split the selection (TargetByName takes the first)."],
         companion=names)
    CARDS[-1].raid = True


def card_eradicator_drain():
    """TR-U2: Drain Mana 26457 / 26559 cast by an Obsidian Eradicator (15262) hit exactly one other player with mana (Mago), never the warriors One and
    Two (spell_template MANA_USERS_ONLY). Port of the old a29f step 1."""
    names = ["Two", "Mago"]
    name, ent, guid = "Obsidian Eradicator", 15262, 88074
    pre = raid_steps(names, "Setup: a new instance at the Obsidian Eradicator, Two and Mago join", name, guid, join_spot=None, ai=True)
    n = Z.esc(name)
    a = [Z.say(".gm on", "FALLBACK: GM while the Eradicator is selected"), Z.w(1),
         Z.say(".go creature %d" % guid, "FALLBACK: One to the Eradicator"), Z.w(8),
         Z.say(".summon Two", "FALLBACK: Two beside One"), Z.w(1), Z.say(".summon Mago", "FALLBACK: Mago beside One"), Z.w(4),
         Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(1),
         Z.lua("ClearTarget() TargetByName('%s', true) return 'asked'" % n, "the Eradicator is selected"), Z.w(1),
         Z.mark("sx"), Z.lua("return 'sel ' .. tostring(UnitName('target'))", "the selection read"), Z.w(1), Z.mark("c1")]
    for i in range(2):
        a += [Z.say(".cast self 26457", "FALLBACK: the selected Eradicator casts Drain Mana 26457 on himself's area"), Z.w(3)]
    a += [Z.mark("c2")]
    for i in range(2):
        a += [Z.say(".cast self 26559", "FALLBACK: the selected Eradicator casts Drain Mana 26559"), Z.w(3)]
    a += [Z.mark("c3"), Z.w(1)]
    c = [Z.E("sel Obsidian Eradicator", "lua", after="sx", within=3, mn=1, premise=True, quote="the selected unit is the Obsidian Eradicator (else someone else casts); otherwise cannot judge")]
    for sp, lo, hi in ((26457, "c1", "c2"), (26559, "c2", "c3")):
        c += [Z.E("start %d by 15262" % sp, "wire", after=lo, before=hi, mn=1, premise=True, quote="the Eradicator starts Drain Mana %d; otherwise cannot judge" % sp),
              Z.E("spell %d by 15262 hit on player-" % sp, "wire", after=lo, before=hi, mn=1, mx=1, per_unit=True,
                  quote="TR-U2: Drain Mana %d hits exactly one other player, the mage with mana: not the warrior Two (per unit, max 1), not One" % sp),
              Z.F("spell %d by 15262 hit on player [" % sp, "wire", after=lo, before=hi,
                  quote="Must not: Drain Mana %d hits One, a warrior without mana (MANA_USERS_ONLY)" % sp)]
    c.append(Z.FERR("c1"))
    fight = Z.Step("Fight", "An Eradicator drains mana: only the mage is hit", a, c)
    card("aq-eradicator-drain", "_trash", "Temple of Ahn'Qiraj: the Obsidian Eradicator's Drain Mana hits mana users only", Z.finish(pre[0], pre[1:] + [fight]), 60,
         ["SHEET row TR-U2 (spell_template target options 26457 / 26559). Port of the old a29f step 1; One and Two are warriors, Mago a mage.",
          "UNVERIFIED: the mark `c1-1` for the selection read is one second before c1; the first run is the probe."],
         companion=names)
    CARDS[-1].raid = True





# TR-M3: the old b294p13 steps (a charmed Vekniss Guardian's neighbour does not Impale; the control case does), as data
VEK_A = [
    {'lua': "TRT13 = 0 return 'p13 reset'"},
    {'say': '.go creature 87597'},
    {'wait': 3},
    {'until': "if UnitName('target') ~= 'Qiraji Brainwasher' then TargetByName('Qiraji Brainwasher', true) return false end return UnitIsDead('target')", 'say': '.damage 500000', 'every': 1, 'max': 8},
    {'say': '.go creature 87595'},
    {'wait': 8},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return true", 'every': 1, 'max': 8},
    {'wait': 1},
    {'say': '.damage 500'},
    {'wait': 1},
    {'say': '.go creature 87596'},
    {'wait': 3},
    {'lua': "ClearTarget() TargetByName('Vekniss Guardian', true) return 'asked'"},
    {'wait': 1},
    {'mark': 'c0'},
    {'say': '.cast 17244 triggered'},
    {'wait': 2},
    {'lua': "return 'p13 charmed=' .. (UnitIsCharmed('target') and 'yes' or 'no')"},
    {'wait': 1},
    {'until': "local function hurt() return UnitName('target') == 'Vekniss Guardian' and UnitHealth('target') < UnitHealthMax('target') end if hurt() then return true end TRT13 = (TRT13 or 0) + 1 if TRT13 <= 3 and TargetLastTarget then TargetLastTarget() else if TRT13 == 4 then SendChatMessage('.go creature 87595', 'SAY') end ClearTarget() TargetByName('Vekniss Guardian', true) end return false", 'every': 1, 'max': 8},
    {'mark': 'b0'},
    {'say': '.gm off'},
    {'say': '.gm visible on'},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitAffectingCombat('target') == 1", 'every': 1, 'max': 20, 'mark': 'b1'},
    {'melee': True},
    {'wait': 4},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitHealth('target')*100/UnitHealthMax('target') < 60", 'say': '.damage 6000', 'every': 1, 'max': 20, 'mark': 'h0'},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitHealth('target')*100/UnitHealthMax('target') < 25", 'say': '.damage 3000', 'every': 1, 'max': 40, 'mark': 'h1'},
    {'lua': "return 'p13 hurt pct=' .. math.floor(UnitHealth('target')*100/UnitHealthMax('target'))"},
    {'say': '.damage 100'},
    {'wait': 12},
    {'mark': 'h2'},
    {'melee': False},
    {'say': '.gm on'},
    {'wait': 1},
    {'mark': 'out'},
    {'say': '.go xyz -8290 1950 140 1'},
    {'wait': 4},
]
VEK_B = [
    {'say': '.gm on'},
    {'wait': 1},
    {'say': '.god on'},
    {'wait': 1},
    {'say': '.go creature 87598'},
    {'wait': 3},
    {'until': "if UnitName('target') ~= 'Qiraji Brainwasher' then TargetByName('Qiraji Brainwasher', true) return false end return UnitIsDead('target')", 'say': '.damage 500000', 'every': 1, 'max': 8},
    {'say': '.go creature 87600'},
    {'wait': 8},
    {'say': '.gm off'},
    {'say': '.gm visible on'},
    {'mark': 'd0'},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitAffectingCombat('target') == 1", 'every': 1, 'max': 20, 'mark': 'd1'},
    {'melee': True},
    {'wait': 4},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitHealth('target')*100/UnitHealthMax('target') < 60", 'say': '.damage 6000', 'every': 1, 'max': 20, 'mark': 'e0'},
    {'until': "if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end return UnitHealth('target')*100/UnitHealthMax('target') < 25", 'say': '.damage 3000', 'every': 1, 'max': 40, 'mark': 'e1'},
    {'lua': "return 'p13 control pct=' .. math.floor(UnitHealth('target')*100/UnitHealthMax('target'))"},
    {'say': '.damage 100'},
    {'wait': 12},
    {'melee': False},
    {'say': '.gm on'},
    {'wait': 1},
    {'say': '.go xyz -8290 1950 140 1'},
    {'wait': 4},
]


def _vek(acts):
    out = []
    for a in acts:
        if "until" in a:
            out.append(Z.until(a["until"], every=a.get("every", 1), mx=a.get("max", 10), mk=a.get("mark"), sayc=a.get("say"),
                               c="FALLBACK: the old flat's poll, kept as it ran green" if a.get("say") else "the old flat's poll"))
        elif "say" in a:
            out.append(Z.say(a["say"], "FALLBACK: the old flat's step, kept as it ran green"))
        elif "wait" in a:
            out.append(Z.w(a["wait"]))
        elif "lua" in a:
            out.append(Z.lua(a["lua"], "the old flat's read"))
        elif "mark" in a:
            out.append(Z.mark(a["mark"]))
        elif "melee" in a:
            out.append(Z.MELEE_ON if a["melee"] else Z.MELEE_OFF)
    return out


def card_vekniss_impale():
    """TR-M3: a wounded Vekniss Guardian (under 25 %) does not Impale 26025 when its only neighbour is charmed (Possess 17244); without the charm
    the pair does Impale. Port of the old b294p13/pc13 steps (as data above), one card for both worlds."""
    st = setup("Setup: a new instance at a Vekniss Guardian, selected", "Vekniss Guardian", 87595)
    a = _vek(VEK_A)
    c = [Z.E("aura+ 15233 17244", "wire", after="c0", within=4, mn=1, premise=True, quote="Possess 17244 lands on the neighbour guardian (he is charmed); otherwise cannot judge"),
         Z.E("p13 charmed=yes", "lua", after="c0", within=5, mn=1, premise=True, quote="UnitIsCharmed says the selected guardian is charmed; otherwise cannot judge"),
         Z.E("p13 hurt pct=2", "lua", after="h1", within=3, mn=1, any_=["p13 hurt pct=1", "p13 hurt pct=0"], premise=True, quote="the wounded guardian is under 25 % (value 0-24); otherwise cannot judge"),
         Z.F("aura- 15233 17244", "wire", after="c0", before="h2", quote="Must not: the charm ends inside the window (not even by a teleport)"),
         Z.F("start 26025 by 15233", "wire", after="h1", within=12,
             quote="TR-M3: no Impale 26025 while the only neighbour guardian is charmed (the wounded one is not alone and no one assists)"),
         Z.FERR("c0")]
    s1 = Z.Step("Charmed", "A wounded guardian next to a charmed neighbour: no Impale", a, c)
    b = _vek(VEK_B)
    c2 = [Z.E("p13 control pct=2", "lua", after="e1", within=3, mn=1, any_=["p13 control pct=1", "p13 control pct=0"], premise=True, quote="the wounded guardian of the control pair is under 25 %; otherwise cannot judge"),
          Z.E("start 26025 by 15233", "wire", after="e1", within=12, mn=1,
              quote="TR-M3 control: without a charm someone of the pair casts Impale 26025 (the neighbour runs up, or the wounded one stabs)")]
    s2 = Z.Step("Control", "Without a charm the wounded guardian's pair does Impale", b, c2)
    card("aq-vekniss-impale", "_trash", "Temple of Ahn'Qiraj: a charmed neighbour does not make a Vekniss Guardian Impale", Z.finish(st, [s1, s2]), 200,
         ["SHEET row TR-M3 (K17). Port of the old b294p13/pc13; one card for both worlds (rows and module: the same clause).",
          "UNVERIFIED: the first run is the probe; the steps are the old flat's, kept as they ran."])



# TE-M5/M8/M9: the old b294p8 steps (second swaps, the 800 aura, the bugs, the shared death), as data
VEK_TWINS = [
    {'say': '.gm off'},
    {'wait': 2},
    {'say': '.go xyz -8968 1313 -104.7 531'},
    {'wait': 4},
    {'mark': 'k8i'},
    {'wait': 36},
    {'say': '.go creature 88077'},
    {'wait': 6},
    {'wait': 1},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'lor' then TargetByName('Emperor Vek\\'lor', true) return false end return true", 'every': 1, 'max': 6},
    {'mark': 'k8'},
    {'say': '.gm visible on'},
    {'melee': True},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'lor' then TargetByName('Emperor Vek\\'lor', true) return false end return math.floor(UnitHealth('target')*100/UnitHealthMax('target')) < 90", 'say': '.damage 100000 0', 'every': 1, 'max': 40, 'mark': 'k8h'},
    {'lua': "P8L = math.floor(UnitHealth('target')*100/UnitHealthMax('target')) return 'p8 lor pct=' .. P8L"},
    {'wait': 1},
    {'melee': False},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'nilash' then TargetByName('Emperor Vek\\'nilash', true) return false end return true", 'every': 1, 'max': 6},
    {'lua': "return 'p8 nilash pct=' .. math.floor(UnitHealth('target')*100/UnitHealthMax('target')) .. ' shared ' .. ((P8L < 95 and math.abs(P8L - math.floor(UnitHealth('target')*100/UnitHealthMax('target'))) <= 3) and 'yes' or 'no')"},
    {'wait': 1},
    {'say': '.go xyz -8990 1225 -112 531'},
    {'wait': 88},
    {'mark': 'k8e'},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'lor' then TargetByName('Emperor Vek\\'lor', true) return false end return UnitIsDead('target')", 'say': '.damage 99999999', 'every': 2, 'max': 20, 'mark': 'k8d'},
    {'wait': 6},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'lor' then TargetByName('Emperor Vek\\'lor', true) return false end return true", 'every': 1, 'max': 6},
    {'lua': "P8D = UnitIsDead('target') and 'dead' or 'alive' return 'p8 end lor ' .. P8D"},
    {'wait': 1},
    {'until': "if UnitName('target') ~= 'Emperor Vek\\'nilash' then TargetByName('Emperor Vek\\'nilash', true) return false end return true", 'every': 1, 'max': 6},
    {'lua': "return 'p8 end nilash ' .. (UnitIsDead('target') and 'dead' or 'alive')"},
    {'wait': 2},
    {'say': '.gm on'},
    {'wait': 1},
    {'mark': 'out'},
    {'say': '.go xyz -8290 1950 140 1'},
    {'wait': 4},
]


def card_twins_bugs_death():
    """TE-M2, TE-M5, TE-M8: in 88 s of the fight each Emperor swaps places at least twice (30-40 s apart) and carries the 800 aura after a swap; a bug
    within 20 yd is mutated (802) and a bug exploded (804), none twice; killing Vek'lor kills Vek'nilash with him and each says his death line
    once. Port of the old b294p8/pc8 steps (the shared health, first swap and the Blizzard are in aq-twins-shared-health, -swap, -cadence)."""
    ent_l, ent_n = 15276, 15275
    st = setup("Setup: a new instance at Emperor Vek'lor", "Emperor Vek'lor", 88077)
    a = _vek(VEK_TWINS)
    c = [Z.E("start 26638 by 15276", "wire", after="k8", before="k8e", mn=2, any_=["spell 26638 by 15276"],
             quote="TE-M2: Vek'lor teleports at least twice in 88 s (30-40 s between the swaps)"),
         Z.E("start 26638 by 15275", "wire", after="k8", before="k8e", mn=2, any_=["spell 26638 by 15275"],
             quote="TE-M2: Vek'nilash teleports at least twice in 88 s"),
         Z.E("aura+ 15276 800", "wire", after="k8", before="k8e", mn=1, quote="TE-M2: the 800 aura on Vek'lor after a swap"),
         Z.E("aura+ 15275 800", "wire", after="k8", before="k8e", mn=1, quote="TE-M2: the 800 aura on Vek'nilash after a swap"),
         Z.E("aura+ 15316 802", "wire", after="k8", before="k8e", mn=1, any_=["aura+ 15317 802"], quote="TE-M5: a bug within 20 yd is mutated (802)"),
         Z.E("aura+ 15316 804", "wire", after="k8", before="k8e", mn=1, any_=["aura+ 15317 804"], quote="TE-M5: a bug within 20 yd explodes (804)"),
         Z.E("start 6016 by 15316", "wire", after="k8", before="k8e", mn=1, any_=["spell 6016 by 15316", "start 6016 by 15317", "spell 6016 by 15317"],
             quote="TE-M5 (bug AI, boss_twinemperors.cpp:166-171): a bug in combat casts Pierce Armor 6016 every 5..9 s (UNVERIFIED that a bug fights One in this run)"),
         Z.E("start 26050 by 15316", "wire", after="k8", before="k8e", mn=1, any_=["spell 26050 by 15316", "start 26050 by 15317", "spell 26050 by 15317"],
             quote="TE-M5 (bug AI, boss_twinemperors.cpp:173-178): a bug in combat casts Acid Spit 26050 every 6..12 s (UNVERIFIED that a bug fights One in this run)"),
         dict(Z.E("aura+ 15316 802", "wire", after="k8", before="k8e", mn=0, any_=["aura+ 15317 802"], quote="TE-M5: the same bug is not mutated twice"), max_per_unit=1),
         # q853 w2: the same guid exploded at 15:47:47 (3 s fuse, it died of it) and again at 15:48:15: a DB-spawned bug respawns with its guid 28 s later, so "the same guid twice in 88 s" is a respawn, not a double explosion; the per-unit forbid on 804 is dropped (a KEPT GAP: a double explosion within one life is not told apart)
         Z.E("p8 end lor dead", "lua", after="k8d", within=40, mn=1, quote="TE-M8: Vek'lor is dead after the kill"),
         Z.E("p8 end nilash dead", "lua", after="k8d", within=40, mn=1, quote="TE-M8: with Vek'lor's death Vek'nilash died too (shared death)"),
         Z.F("p8 end nilash alive", "lua", after="k8d", within=40, quote="Must not: one twin dead and the other alive"),
         Z.E("Vek'lor, I feel your pain!", "chat", after="k8e", within=50, mn=1, mx=1, quote="TE-M8: Vek'nilash's death words, once"),
         Z.E("My brother...NO!", "chat", after="k8e", within=50, mn=1, mx=1, quote="TE-M8: Vek'lor's death words, once, about 3 s later"),
         Z.FERR("k8")]
    fight = Z.Step("Fight", "The twins fight 88 s, then die together", a, c)
    card("aq-twins-bugs-death", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' swaps, bugs and shared death", Z.finish(st, [fight]), 200,
         ["SHEET rows TE-M2, TE-M5, TE-M8. Port of the old b294p8/pc8 steps; the shared-health read stays in aq-twins-shared-health.",
          "UNVERIFIED: the first run is the probe; the steps are the old flat's, kept as they ran."])


# CT-M11: the old b294c1 steps (the Eye pulled, the wipe, FAIL, the revive and the re-pull), as data
CT_WIPE = [
    {'mark': 'pull'},
    {'say': '.gm off'},
    {'say': '.gm visible on'},
    {'until': "return UnitAffectingCombat('player') == 1", 'every': 1, 'max': 15, 'mark': 'pulled'},
    {'lua': "TargetByName('Eye of C\\'Thun', true) return 'p10 eye ' .. tostring(UnitName('target'))"},
    {'wait': 1},
    {'wait': 3},
    {'mark': 'i1'},
    {'say': '.debug instancedata 5'},
    {'wait': 1},
    {'lua': "TargetUnit('player') return 'p10 self'"},
    {'wait': 1},
    {'say': '.god off'},
    {'wait': 1},
    {'mark': 'die'},
    {'say': '.die'},
    {'wait': 10},
    {'mark': 'fl'},
    {'say': '.debug instancedata 5'},
    {'wait': 1},
    {'lua': "TargetUnit('player') return 'p10 self'"},
    {'wait': 1},
    {'say': '.revive'},
    {'wait': 2},
    {'say': '.god on'},
    {'wait': 1},
    {'say': '.go xyz -8607.27 1986.99 100.49 531'},
    {'mark': 're'},
    {'wait': 2},
    {'lua': "TargetUnit('player') return 'p10 self'"},
    {'wait': 1},
    {'say': '.gps'},
    {'wait': 1},
    {'lua': "TargetByName('Eye of C\\'Thun', true) return 'p10 eye ' .. tostring(UnitName('target'))"},
    {'wait': 1},
    {'say': '.npc aiinfo'},
    {'wait': 20},
    {'mark': 'ip'},
    {'say': '.debug instancedata 5'},
    {'wait': 1},
    {'say': '.gm on'},
    {'wait': 1},
    {'mark': 'out'},
    {'say': '.go xyz -8290 1950 140 1'},
    {'wait': 3},
]


PE_A = [{'lua': "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then TargetUnit(u) return 'p10 Two targeted' end end return 'p10 Two not "
         "found'"},
 {'wait': 1},
 {'say': '.modify hp 2000000'},
 {'wait': 1},
 {'say': '.god off'},
 {'wait': 1},
 {'say': '.go creature 87559'},
 {'wait': 8},
 {'until': "if UnitName('target') ~= 'Eye of C\\'Thun' then TargetByName('Eye of C\\'Thun', true) return false end return true", 'every': 1, 'max': 8},
 {'mark': 'pull'},
 {'say': '.bot summon Two'},
 {'until': "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then return UnitAffectingCombat(u) == 1 end end return false",
  'every': 1,
  'max': 20,
  'mark': 'pulled'},
 {'say': '.gm off'},
 {'say': '.gm visible on'},
 {'wait': 1},
 {'lua': "TargetByName('Eye of C\\'Thun', true) return 'p10 eye ' .. tostring(UnitName('target'))"},
 {'wait': 1},
 {'say': '.damage 1'},
 {'melee': True},
 {'melee': False},
 {'wait': 1},
 {'lua': "CastSpellByName('Attack') return 'p10 attack'"},
 {'melee': True},
 {'wait': 1},
 {'mark': 'one'},
 {'wait': 19},
 {'mark': 'k0'},
 {'until': "if UnitName('target') ~= 'Eye of C\\'Thun' then TargetByName('Eye of C\\'Thun', true) return false end return UnitIsDead('target')",
  'say': '.damage 99999999',
  'every': 1,
  'max': 8,
  'mark': 'k'},
 {'melee': False},
 {'wait': 36},
 {'mark': 'ad'},
 {'lua': "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then return 'p10 Two dead=' .. (UnitIsDeadOrGhost(u) and 'yes' or 'no') end end "
         "return 'p10 Two dead=none'"},
 {'wait': 1},
 {'lua': "return 'p10e One dead=' .. (UnitIsDeadOrGhost('player') and 'yes' or 'no')"},
 {'wait': 4},
 {'wait': 3}]

PE_W = [{'mark': 'wipe'}, {'say': '.gm on'}, {'wait': 14}, {'mark': 'out'}, {'say': '.go xyz -8290 1950 140 1'}, {'wait': 3}]


def card_cthun_stomach_god():
    """CT-M11b, old b294p10e's first and last part: both players are in the stomach and nobody is outside it. The bot without a god (Two) dies, One (a god)
    stays alive, and C'Thun does not evade (the Flesh Tentacles stay: no `gone 15802`); then One goes GM on in the stomach (no living non-GM player) and
    the Flesh Tentacles go. Port of the old b294p10e steps (data above); the weakness part of the flat is aq-cthun-weakness."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins at the temple's entrance and stays", EYE, EYE_G,
                     join_spot=".go xyz -8221.35 2014.34 129.07 531", ai=True, hold=True)
    ga = [i for i, x in enumerate(PE_A) if x.get("say") == ".god off"][0]
    a = _vek(PE_A[:ga]) + [Z.mark("g0")] + _vek(PE_A[ga:]) + _vek(PE_W)
    c = [Z.E("p10 Two dead=yes", "lua", after="ad", within=4, mn=1, quote="CT-M11: the bot without a god (Two) in the stomach died when nobody was left outside"),
         Z.E("p10e One dead=no", "lua", after="ad", within=6, mn=1, quote="CT-M11: One (a god) in the stomach stays alive"),
         Z.F("gone 15802", "wire", after="ad", before="wipe", quote="Must not: C'Thun evades while One (a god) is in the stomach (the Flesh Tentacles would vanish)"),
         Z.E("gone 15802", "wire", after="wipe", within=14, mn=2, quote="CT-M11: after One goes GM on in the stomach (a wipe) both Flesh Tentacles go"),
         Z.E("Mode GOD : [OFF]", "chat", after="g0", within=8, mn=1, premise=True, quote="Premise: the god of the selected bot (Two) is off (`.god off` answers `Mode GOD : [OFF]`); otherwise he does not die in the stomach and the card cannot judge"),
         Z.FERR("one")]
    fight = Z.Step("Fight", "Both players are in the stomach: Two (no god) dies, One (god) lives, C'Thun does not evade; a GM-on One is a wipe", a, c)
    card("aq-cthun-stomach-god", "CThun", "Temple of Ahn'Qiraj: C'Thun's stomach with nobody outside: the non-god dies, the god lives, no evade, then the wipe", Z.finish(pre[0], pre[1:] + [fight]), 260,
         ["SHEET CT-M11 (the old b294p10e's first and last part; the weakness part is aq-cthun-weakness). One card for both worlds.",
          "UNVERIFIED: the steps are the old flat's, kept as they ran; the first run is the check."],
         companion=names)
    CARDS[-1].god_off = "the card's subject is the death of the bot without a god in the stomach: the god-off lands on the selected bot, the player keeps God"
    CARDS[-1].raid = True


def card_cthun_wipe():
    """CT-M11 + slot 5: the Eye is pulled (slot 5 = 1), One dies alone (a wipe), the Eye does not respawn or vanish (the living Eye goes home, same
    guid), slot 5 becomes FAIL (2), One revives at the pull spot and a new pull makes the Eye beam again (slot 5 = 1 again). Port of the old b294c1/c1c
    (the rows-only 'Eye walks home' clause is not carried: the C++ Eye stands at home and sends nothing)."""
    st = setup("Setup: a new instance at the Eye of C'Thun", "Eye of C'Thun", 87559)
    a = _vek(CT_WIPE)
    c = [Z.E("start 26134 by 15589", "wire", after="pulled", within=12, mn=1, premise=True, quote="the Eye is pulled (green beam 26134); otherwise cannot judge"),
         Z.E("Instance data 5 = 1", "chat", after="i1", within=3, mn=1, quote="CT-M11: after the pull slot 5 is IN_PROGRESS (1)"),
         Z.E("Mode GOD : [OFF]", "chat", after="i1", within=8, mn=1, premise=True, quote="`.god off` answered `Mode GOD : [OFF]`; otherwise One cannot die and there is no wipe"),
         Z.F("seen 15589 hp", "wire", after="die", before="re", quote="Must not: a new Eye after the wipe (the living Eye goes home with the same guid)"),
         Z.F("gone 15589", "wire", after="die", before="re", quote="Must not: the Eye vanishes after the wipe (the living Eye stays, same guid)"),
         Z.E("target 15589 -> player", "wire", after="fl", within=6, mn=1, quote="CT-M11: after the revive (about 12 s after the wipe) the Eye targets One again, same guid, no new spawn"),
         Z.E("Instance data 5 = 2", "chat", after="fl", within=3, mn=1, quote="CT-M12: after the wipe slot 5 is FAIL (2)"),
         Z.E(" Z: 100.", "chat", after="re", within=6, mn=1, premise=True, quote="One stands at the pull spot at z 100 after the revive; otherwise the card's place is wrong, not the boss"),
         Z.E("start 26134 by 15589 at player", "wire", after="re", within=20, mn=1, quote="CT-M11: a new pull from the pull spot (29.7 yd): the Eye beams One again"),
         Z.E("Instance data 5 = 1", "chat", after="ip", within=3, mn=1, quote="CT-M12: after the new pull slot 5 is IN_PROGRESS (1) again"),
         Z.FERR("pull")]
    fight = Z.Step("Wipe", "The Eye is pulled, One dies, the Eye resets, a new pull", a, c)
    card("aq-cthun-wipe", "CThun", "Temple of Ahn'Qiraj: C'Thun's wipe, FAIL and the re-pull", Z.finish(st, [fight]), 120,
         ["SHEET rows CT-M11 and CT-M12 (slot 5, values 1 and 2). Port of the old b294c1/c1c; the C++ Eye pulling again from the pull spot was red on the old c1c: the first run says whether it still is.",
          "UNVERIFIED: the first run is the probe; the steps are the old flat's, kept as they ran."])
    CARDS[-1].god_off = "the card's subject is the death of the player: a wipe of the C'Thun pull (slot 5 FAIL), then the revive and the re-pull"

def card_huhuran_volley():
    """HU-U1: the Poison Bolt Volley 26052 of the Frenzy hits every player of the group (spell_template, up to 15 targets); with One, Two and Mago
    all three are hit. Port of the old a29f step 2 (the Frenzy part)."""
    names = ["Two", "Mago"]
    name, ent, guid = "Princess Huhuran", 15509, 88014
    pre = raid_steps(names, "Setup: a new instance at Princess Huhuran, Two and Mago join", name, guid, join_spot=None, ai=True)
    n = Z.esc(name)
    a = [Z.mark("fs"), Z.say(".go creature %d" % guid, "FALLBACK: One (a GM) to Huhuran"), Z.w(8),
         Z.say(".summon Two", "FALLBACK: Two beside One"), Z.w(1), Z.say(".summon Mago", "FALLBACK: Mago beside One"), Z.w(4)] + Z.hop_to(guid, "One beside Huhuran again, where he walks now", wait=1) + [
         Z.mark("pw"), Z.say(".gm off", "One is a player beside the boss"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.pick(name, every=0.5, mx=16),
         Z.say(".damage 1", "FALLBACK: a GM hit puts Huhuran in combat with One (q645 w2: she walked her patrol away and never took One in 30 s); q647 w2: she aggroes a summoned bot at the join, before the step, so the fight is read from her combat state, not from an attack-start line"),
         Z.until("return UnitAffectingCombat('target') == 1", every=1, mx=40, mk="a", c="Huhuran is in combat (she may have aggroed a summoned bot at the join, before this step, so no attack-start line is waited for)"),
         Z.stamp("trtA"), Z.pick(name, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON,
         Z.wait_for("wire", "start 26051 by 15509", 70, after="fs", mk="fz", c="Huhuran's Frenzy starts"), Z.w(6), Z.mark("fe")]
    c = [Z.E("start 26051 by 15509", "wire", after="fs", within=70, mn=1, premise=True, quote="the Frenzy starts; otherwise cannot judge"),
         Z.E("spell 26052 by 15509 hit on player", "wire", after="fs", before="fe", mn=3, per_unit=True,
             quote="HU-U1: the Poison Bolt Volley 26052 of the Frenzy hits every grouped player: One, Two and Mago, three distinct targets (spell_template, MaxAffectedTargets 15)"),
         Z.FERR("fs")]
    fight = Z.Step("Fight", "Huhuran frenzies: the Volley reaches the whole group", a, c)
    card("aq-huhuran-volley", "Huhuran", "Temple of Ahn'Qiraj: Huhuran's Poison Bolt Volley hits the whole group", Z.finish(pre[0], pre[1:] + [fight]), 90,
         ["SHEET row HU-U1 (spell_template 26052). Port of the old a29f step 2 (Frenzy part). One is a god.",
          "UNVERIFIED: that per_unit min 3 counts three distinct units; the first run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_cthun_claw_hamstring():
    """CT-M5: a claw tentacle (15725) Hamstrings 26141 its victim 2 s after the spawn and every 5 s after; One walks out of its reach and the claw
    evades, 5 s later it is teleported to the new target and emerges (26234) (boss_cthun.cpp:301-313, :627; rows:L778-783)."""
    st, a, pre = cthun_solo("Setup: a new instance at the Eye of C'Thun, selected")
    # q184 w1/w2: the claw was born at the Eye's own spot (One's hop spot) and never reached One (attack start/stop on him, no Hamstring): One
    # stands on the ground 29.7 yd west of the Eye (the old b294c1 re-pull spot, z 100) from the pull on, and the claw is born beside him
    a += [Z.say(".go xyz -8607.27 1986.99 100.49 531", "FALLBACK: One (a player) on the ground 29.7 yd west of the Eye; the claws are born beside him"), Z.w(1),
          Z.wait_for("wire", "seen 15725 hp", 30, after="pulled", mk="cl1", c="the first claw tentacle is born"),
          # probe (q191/q197: One is on the claw's threat list, near=false at birth): the z of the claw and of One at birth+1 s and +2.5 s (a z gap = the spawn
          # height; equal z = the reach or the root), plus the claw's reach data
          # q200/q201: the claw is born at One's spot (-8607.4 1986.8), but One stands 15.6 yd off it 1-3 s later (-8597.8 1999.3; the walk_to back did not hold: he was
          # at the displaced spot again at +3 s) and the second claw is then born where he stands: something moves One in the first seconds after a birth. The
          # claw's 5 s evade timer starts when its birth ends (~3 s), so One is TELEPORTED onto its spot at +3.2 s, after the birth, and stays
          Z.w(2.2), Z.say(".go xyz -8607.4 1986.8 100.42 531", "FALLBACK: One (a player) onto the claw's spot after its birth (the birth carries him 15 yd off)"), Z.mark("wk"),
          Z.w(1), Z.lua("TargetByName('Claw Tentacle', true) return 'claw sel:' .. tostring(UnitName('target')) .. ' near=' .. tostring(CheckInteractDistance('target', 3) and true or false)"),
          Z.say(".gps", "FALLBACK, a GM read: the claw's position (x y z) at birth+1 s"), Z.w(0.5), Z.say(".npc info", "FALLBACK, a GM read: the claw's data (reach, flags)"), Z.w(0.5),
          Z.lua("TargetUnit('player') return 'one self'"), Z.say(".gps", "FALLBACK, a GM read: One's position at birth+1 s"), Z.w(0.5),
          Z.lua("TargetByName('Claw Tentacle', true) return 'claw sel2:' .. tostring(UnitName('target'))"), Z.say(".gps", "FALLBACK, a GM read: the claw's position at birth+2.5 s"), Z.w(0.5),
          Z.say(".list threat", "FALLBACK, a GM read: the claw's threat list (does One stand on it?)"), Z.w(10), Z.mark("run"),
          Z.walk_to(-8546.2, 1987.7, "FALLBACK: One walks 61 yd to the ground east of the Eye, out of the claws' reach"), Z.mark("arr"), Z.w(16)]
    c = [pre,
         Z.E("seen 15725 hp", "wire", after="pulled", within=30, mn=1, premise=True, quote="Premise: a claw tentacle is born; otherwise cannot judge"),
         Z.E("spell 26141 by 15725", "wire", after="cl1", within=14, mn=2, any_=["start 26141 by 15725"],
             quote="CT-M5: the claw's Hamstring 26141, first 2 s after the spawn, then every 5 s: two in 14 s (boss_cthun.cpp:301-302, :627)"),
         Z.E("start 26234 by 15725", "wire", after="run", within=16, mn=1,
             quote="CT-M5: out of reach the claw evades and, 5 s later, emerges at One (26234) (boss_cthun.cpp:305, rows:L778-783)"), Z.FERR("pull")]
    fight = Z.Step("Fight", "The Eye is pulled alone: the claw tentacle Hamstrings, One leaves its reach and it re-emerges at him", a, c)
    card("aq-cthun-claw-hamstring", "CThun", "Temple of Ahn'Qiraj: C'Thun's claw tentacle Hamstring and re-emerge", Z.finish(st, [fight]), 200,
         ["SHEET rows CT-M5 (real time).", "UNVERIFIED: the claw reaches One for the Hamstring (the old b294c4 had two players)."])


def sp(i, ent):
    """A cast by `ent`: the `start` line, or the `spell` line of a triggered / instant cast (r-lines of both forms are read)."""
    return ("start %d by %d " % (i, ent), ["spell %d by %d " % (i, ent)])


# (card id, group, name, entry, guid, hold seconds, [(quote, spell id, lo, hi, cite)], header lines): a boss's own first casts at their
# first times (the rows and the C++ draw the same timers: aq_table_check.py); one GM target, so a random pick can only be One.
# repeat counts the first-cast windows do not judge (the old flats' cadence clauses, `start` lines in the hold after the pull): (quote, text, min, max or None, cite)
COUNTS = {
    "aq-sartura-timers": [
        ("SA-M1 Sartura's Whirlwind 26083 comes once or twice in 40 s (never a third)", "start 26083 by 15516", 1, 2, "boss_sartura.cpp:207; the old b294p5"),
        ("SA-M3 Sundering Cleave 25174 repeats: at least two in 40 s, derived as the fewest the timers allow, not from runs: the cleave timer starts at 4 s and is 3..4 s after each cast, and it runs only outside a whirlwind; the first whirlwind comes 8..12 s into the fight (so the 4 s cleave always fires: 1), lasts 15 s and the next one comes 5..10 s after it ends (earliest end 23 s, earliest second whirlwind 28 s; the cleave timer, paused with at most 4 s left, runs out in that gap: 1 more); the second whirlwind ends at 43 s at the earliest, past the 40 s window, so the guaranteed floor is 2 (3 is the usual count, the second cleave of the first phase). Tortoise reference boss_sartura.cpp:84-85, :188-189, :207, :227 (tortoise-wow modules/mod-temple-of-ahnqiraj, same lines in ours); rows creature_ai_events 1551611 (Whirlwind 8000..12000 first, 20000..25000 repeat = 15 s + 5..10 s) and 1551612 (Cleave 4000 first, 3000..4000 repeat, condition 531601 = not in the whirlwind) in sql/d6/temple_of_ahnqiraj_as_rows.sql", "start 25174 by 15516", 2, None, "boss_sartura.cpp:84-85, :189, :207-227; creature_ai_events 1551611/1551612")],
    "aq-sartura-guards": [
        ("SA-M6 the guards' Whirlwind 26038 repeats: 5..12 casts of the three guards in 40 s", "start 26038 by 15984", 5, 12, "boss_sartura.cpp:300-303; the old b294p5"),
        ("SA-M6 the guards' Knockback 19813 repeats: at least two in 40 s", "start 19813 by 15984", 2, None, "boss_sartura.cpp:302; the old b294p5")],
}

BOSSES = [
    ("aq-skeram-timers", "Skeram", "The Prophet Skeram", 15263, 88075, 30, [
        ("SK-M4 Blink (4801, 8195 or 20449) to a platform: first at 15..20 s", 4801, 14, 21, "boss_skeram.cpp:91, :258-265")],
     ["SHEET row SK-M4 (first Blink). SK-M3 True Fulfillment is not here: q251/q255 saw no `785` in 45 s on either world (C++ control too; One is a god, so the cast is probably refused), proven by reading boss_skeram.cpp:238-256. The Arcane Explosion (SK-M1), the images (SK-M5/M6) and the Earth Shock (SK-M2, out of melee only) are other cards.",
      "UNVERIFIED: the Blink spell is any of the three ids, the same for both worlds."]),
    ("aq-huhuran-timers", "Huhuran", "Princess Huhuran", 15509, 88014, 32, [
        ("HU-M3 Acid Spit 26050 at the victim: first at 8 s", 26050, 7, 10, "temple_of_ahnqiraj_huhuran.cpp:115"),
        ("HU-M1 Frenzy 26051 on herself: first at 10..20 s", 26051, 9, 21, "temple_of_ahnqiraj_huhuran.cpp:92"),
        ("HU-M4 Noxious Poison 26053 at a random attacker: first at 10..20 s", 26053, 9, 21, "temple_of_ahnqiraj_huhuran.cpp:125"),
        ("HU-M2 Wyvern Sting 26180 at the victim: first at 18..28 s", 26180, 17, 29, "temple_of_ahnqiraj_huhuran.cpp:105")],
     ["SHEET rows HU-M1..HU-M4 (first casts). Not here: the berserk under 30 % (HU-M5, E1 refused first berserk) and the slot (HU-M6)."]),
    ("aq-huhuran-frenzy", "Huhuran", "Princess Huhuran", 15509, 88014, 32, [
        ("HU-M1 Frenzy 26051 on herself: first at 10..20 s", 26051, 9, 21, "temple_of_ahnqiraj_huhuran.cpp:92")],
     ["SHEET row HU-M1 (one mechanic; the bundled aq-huhuran-timers reads the same first cast together with three others)."]),
    ("aq-huhuran-wyvern", "Huhuran", "Princess Huhuran", 15509, 88014, 35, [
        ("HU-M2 Wyvern Sting 26180 at the victim: first at 18..28 s", 26180, 17, 29, "temple_of_ahnqiraj_huhuran.cpp:105")],
     ["SHEET row HU-M2 (one mechanic; the first cast only, 'until berserk' is the berserk card's side)."]),
    ("aq-huhuran-acid", "Huhuran", "Princess Huhuran", 15509, 88014, 20, [
        ("HU-M3 Acid Spit 26050 at the victim: first at 8 s", 26050, 7, 10, "temple_of_ahnqiraj_huhuran.cpp:115")],
     ["SHEET row HU-M3 (one mechanic)."]),
    ("aq-huhuran-poison", "Huhuran", "Princess Huhuran", 15509, 88014, 32, [
        ("HU-M4 Noxious Poison 26053 at a random attacker: first at 10..20 s", 26053, 9, 21, "temple_of_ahnqiraj_huhuran.cpp:125")],
     ["SHEET row HU-M4 (one mechanic; One is the only attacker, so the random pick can only be One)."]),
    ("aq-sartura-timers", "Sartura", "Battleguard Sartura", 15516, 87648, 40, [
        ("SA-M3 Sundering Cleave 25174 at the victim: first at 4 s, outside a whirlwind", 25174, 3, 7, "boss_sartura.cpp:227"),
        ("SA-M1 Whirlwind 26083 on herself: first at 8..12 s", 26083, 7, 13, "boss_sartura.cpp:207")],
     ["SHEET rows SA-M1, SA-M3 (first casts). The guards (SA-M6), the enrage (SA-M4), the leash (SA-M5) and the yells (SA-M7) are other cards."]),
    ("aq-sartura-guards", "Sartura", "Battleguard Sartura", 15516, 87648, 40, [
        ("SA-M6 a Royal Guard's Whirlwind 26038 on itself: first at 8..10 s of its own fight", 26038, 7, 17, "boss_sartura.cpp:300-303, :367-378", 15984),
        ("SA-M6 a Royal Guard's Knockback 19813 at its victim in reach: first at 6..12 s of its own fight", 19813, 5, 22, "boss_sartura.cpp:302, :384-393", 15984)],
     ["SHEET row SA-M6 (the three Royal Guards 15984 join Sartura's pull; the windows are wider than the C++ timers because a guard fights from its own pull, not from Sartura's).",
      "UNVERIFIED: that a guard stands in One's melee reach inside the window (the Knockback is cast only then); a miss reads red on the Knockback only."]),
    ("aq-fankriss-timers", "Fankriss", "Fankriss the Unyielding", 15510, 87911, 36, [
        ("FK-M1 Mortal Wound 25646 at the victim: first at 4..8 s", 25646, 3, 9, "boss_fankriss.cpp:386"),
        ("FK-M2 the first web (720, 731 or 1121: the three are shuffled at each Reset) at a random player: first at 10..26 s", 720, 9, 27, "boss_fankriss.cpp:259")],
     ["SHEET rows FK-M1, FK-M2 (first casts). The web rotation (FK-M3), the spawn waves (FK-M4/M5) and the hatchlings (FK-M6) are other cards."]),
    ("aq-viscidus-timers", "Viscidus", "Viscidus", 15299, 87938, 34, [
        ("VI-M1 Poison Bolt Volley 25991 on himself: first at 10..15 s", 25991, 9, 16, "boss_viscidus.cpp:449"),
        ("VI-M1 Poison Cloud 25993 on himself: first at 7..12 s", 25993, 6, 13, "boss_viscidus.cpp:441")],
     ["SHEET row VI-M1 (first casts). The freeze phases, the globs and the shatter are other cards; the keep hold's GM hits are not frost, so he stays in his first phase."]),
]


# q237: Ouro is born in combat with the player (the spawner summons him 10 s after `.gm off`), so no `attack start` line is on the wire: his first sight is the pull
OURO_UP = "seen 15517 hp"


def card_ouro_timers():
    """OU-M1, OU-M2 (first times): Ouro comes out of the sand when a player stands near his spawner (instance_temple_of_ahnqiraj.cpp:391-398); his Reset draws
    Sweep urand(30000,40000) and Sand Blast urand(30000,45000) (boss_ouro.cpp:106-107), the Sand Blast then every 12..17 s (:298-302), the Sweep every 15 s (:289-290)."""
    name, ent, guid, hold = "Ouro", 15517, 88073, 145
    # q540: on the rows world the spawner's summon is a line-of-sight event and a still player never calls Ouro; the shared fight walks One into its sight
    st, a = ouro_fight(hold)
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie")]
    tl = Z.TL("trtA", "t", anchor=(OURO_UP, "wire", "pw"), keep=name)
    c = [Z.prem_att(ent, within=45, att_text=OURO_UP)] + Z.ai_checks(name)
    for quote, spid, lo, hi, cite in [
            ("OU-M1 Sweep 26103: first at 30..40 s", 26103, 29, 44, "boss_ouro.cpp:106"),
            ("OU-M2 Sand Blast 26102 at the top player: first not before 30 s; rolled at 30..45 s, but the Sweep throws One out of melee and Ouro submerges about 5 s later (q242, q537), the roll then waits and fires after he is up again (q540: up at +78 s, the cast at +122.5 s)", 26102, 29, 138, "boss_ouro.cpp:107, :230-266")]:
        txt, alt = sp(spid, ent)
        c.append(Z.W(tl, txt, lo, hi, "%s (%s)" % (quote, cite), any_=alt))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Ouro fights One: the first Sweep and Sand Blast", a, c)
    card("aq-ouro-timers", "Ouro", "Temple of Ahn'Qiraj: Ouro's first Sweep and Sand Blast", Z.finish(st, [fight]), hold + 90,
         ["SHEET rows OU-M1, OU-M2 (first times only; the repeats, the submerge cycle and the enrage are other cards).",
          "UNVERIFIED: the hop to the spawner brings Ouro up within the pull's 45 s (the old a29w4 waited 30 s); no ai check (the spawner has no AI to read), the world is named by the run."])


def card_ouro_cycle():
    """OU-M3, OU-M4: with no non-GM player in melee he submerges after 3 s (Submerge 26063, boss_ouro.cpp:230-266), stays under 30 s (:205) and comes back with
    Birth 26262 (:370-406). q242 (w2, C++): the first Sweep 26103 (+37 s) throws One out of melee, so Ouro submerges 5 s after it (+42 s), NOT at 90 s (OU-U1 is
    never reached by a fight like this one: a U row), and is up again 30 s later, at a new place. The Ground Rupture 26100 needs a player within 20 yd of him
    when he is up (:376-386): One is not, so it is not judged."""
    name, ent, guid, hold = "Ouro", 15517, 88073, 115
    a0 = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at Ouro's spawner") + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the run keeps it")]
    st = Z.setup_step("Setup: a new instance at Ouro's spawner", a0, [])
    a = Z.pull_boss(ent, name, guid, att_text=OURO_UP) + [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie")]
    tl = Z.TL("trtA", "t", anchor=(OURO_UP, "wire", "pw"), keep=name)
    c = [Z.prem_att(ent, within=45, att_text=OURO_UP)] + Z.ai_checks(name)
    txt, alt = sp(26103, ent)
    c.append(Z.W(tl, txt, 29, 44, "OU-M1 the first Sweep 26103 (the Sweep throws One out of melee, which starts the submerge) (boss_ouro.cpp:106)", any_=alt))
    c.append(Z.E("start 26063 by 15517", "wire", anchor="start 26103 by 15517", anchor_log="wire", plus=2, within=28, mn=1, any_=["spell 26063 by 15517"],
                 quote="OU-M3 no non-GM player in melee after a Sweep: Ouro submerges 26063 3 s after One leaves his reach (boss_ouro.cpp:230-266; q242 w2: 5 s after the first Sweep). A Sweep that lands while One is stunned by Sand Blast 26102 throws nobody, so the throw can come with the next Sweep 15 s on (boss_ouro.cpp:76, :287-291): the window runs to 30 s after the first (aq-ouro-cycle-20261217-215938: thrown by the second Sweep, submerged 3.2 s later)"))
    c.append(Z.E("spell 26262 by 15517", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=27, within=8, mn=1, any_=["seen 15517 hp"],
                 quote="OU-M4 he is under 30 s and comes back with Birth 26262 (boss_ouro.cpp:205, :370-406; q242 w2: 30.1 s)"))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Ouro fights One: the Sweep, the submerge without a melee target and the emerge 30 s later", a, c)
    card("aq-ouro-cycle", "Ouro", "Temple of Ahn'Qiraj: Ouro's submerge without melee and emerge", Z.finish(st, [fight]), hold + 90,
         ["SHEET rows OU-M3, OU-M4 (the submerge without a melee target and the Birth 30 s later). OU-U1 (90 s) and the Ground Rupture are not judged: see the docstring (q242).",
          "UNVERIFIED: that the Sweep is what takes One out of melee (the C++ run showed no more swings from +35 s and the submerge at +42 s); on rows the same needs the Ouro spawner to come up first."])

def card_ouro_enrage():
    """OU-M5, OU-M6: under 20 % health he casts Berserk 26615 on himself and never submerges again (boss_ouro.cpp:309-318); enraged, a mound 26617 every 10 s
    (:330-337). The health is brought down with GM hits until the target shows under 19 %. The Boulder (not tanked) is a U row: One holds melee."""
    name, ent, guid, hold = "Ouro", 15517, 88073, 30
    a0 = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at Ouro's spawner") + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the run keeps it")]
    st = Z.setup_step("Setup: a new instance at Ouro's spawner", a0, [])
    a = Z.pull_boss(ent, name, guid, att_text=OURO_UP) + [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie"), Z.mark("lo0"),
         Z.until("if UnitName('target') ~= 'Ouro' then TargetByName('Ouro', true) return false end return UnitHealth('target') * 100 < UnitHealthMax('target') * 19",
                 every=1, mx=40, mk="en", sayc=".damage 200000", c="FALLBACK: GM hits take Ouro under 19 % (`en` is the mark)")]
    tl = Z.TL("trtA", "t", anchor=(OURO_UP, "wire", "pw"), keep=name)
    a += [Z.w(hold), Z.mark("e1")]
    c = [Z.prem_att(ent, within=45, att_text=OURO_UP)] + Z.ai_checks(name)
    c += [Z.E("start 26615 by 15517", "wire", after="lo0", before="e1", mn=1, any_=["spell 26615 by 15517"],
              quote="OU-M5 Berserk 26615 on himself under 20 % (boss_ouro.cpp:309-318)"),
          Z.E("spell 26617 by 15517", "wire", after="en", before="e1", mn=2, any_=["start 26617 by 15517"],
              quote="OU-M6 enraged: a mound 26617 every 10 s, two in 30 s (boss_ouro.cpp:330-337)"),
          Z.F("start 26063 by 15517", "wire", after="en", before="e1", any_=["spell 26063 by 15517"],
              quote="OU-M5 enraged: no more submerges (boss_ouro.cpp:309-318)")]
    fight = Z.Step("Fight", "Ouro is taken under 20 %: Berserk, mounds every 10 s, no submerge", a, c)
    card("aq-ouro-enrage", "Ouro", "Temple of Ahn'Qiraj: Ouro's enrage under 20 %", Z.finish(st, [fight]), hold + 120,
         ["SHEET rows OU-M5, OU-M6 (Berserk under 20 %, mounds every 10 s, no submerge). The Boulder when not tanked is not judged: One holds melee.",
          "UNVERIFIED: that the GM hits keep One on Ouro (the `.damage` loop selects Ouro by name) and that the `spell` line of the triggered 26617 is on the wire."])


def card_twins_fight():
    """TE-M2, TE-M3, TE-M4 (first Blizzard), TE-M6: Vek'lor 15276 is pulled, Vek'nilash 15275 joins (the shared pull). Teleport swap 30..40 s from the pull
    (boss_twinemperors.cpp:100-101, :425-440; spell 26638 on both), Blizzard 26607 first at 15..20 s (:584), Heal Brother 7393 every 1.5 s within 60 yd (:670-681),
    Vek'nilash's Double Attack 18943 (:846-847). One holds the Twin in melee (the keep hold) and is a god."""
    name, ent, guid, hold = "Emperor Vek'lor", 15276, 88077, 80
    st = setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent)]
    txt, alt = sp(26638, 15276)
    c.append(Z.F(txt, "wire", after="pw", within=27, any_=alt, quote="TE-M2 no teleport swap before the 30 s timer (boss_twinemperors.cpp:100, :585)"))
    c.append(Z.W(tl, txt, 29, 44, "TE-M2 Vek'lor's first teleport swap at 30..40 s (boss_twinemperors.cpp:425-440)", any_=alt))
    txt, alt = sp(26638, 15275)
    c.append(Z.W(tl, txt, 29, 44, "TE-M2 Vek'nilash teleports in the same swap (spell 26638 by both)", any_=alt))
    txt, alt = sp(26607, 15276)
    c.append(Z.W(tl, txt, 14, 25, "TE-M4 Vek'lor's first Blizzard 26607 at 15..20 s (boss_twinemperors.cpp:584, :698-710)", any_=alt))
    txt, alt = sp(7393, 15276)
    c.append(Z.W(tl, txt, 0, 12, "TE-M3 Heal Brother 7393 within 60 yd, tried every update, cast every 1.5 s (boss_twinemperors.cpp:670-681)", any_=alt + sp(7393, 15275)[1] + [sp(7393, 15275)[0]]))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Twin Emperors fight One: the first teleport swap, Blizzard and Heal Brother", a, c)
    card("aq-twins-fight", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' first swap, Blizzard and Heal Brother", Z.finish(st, [fight]), hold + 90,
         ["SHEET rows TE-M2, TE-M3, TE-M4 (first times only; shared health TE-M1, bugs TE-M5, Double Attack TE-M6 and the yells are other cards).",
          "UNVERIFIED: the Twins stay in range of each other (Heal Brother fires) and the first swap is read from the wire as `spell 26638` by either twin; the old b294p8 pulled from the Scarab platform and waited 88 s for two swaps."])


def card_twin_one(cid, row, title, windows, hold, header):
    """One Twin Emperors mechanic per card: the pull of Vek'lor (Vek'nilash joins), One a god on the keep hold, the listed windows read from the pull.
    windows: (quote, spell id, caster entry, lo, hi, forbid_before) with forbid_before = seconds before which the cast must not come (0 = none)."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent)]
    for quote, spid, who, lo, hi, nobefore in windows:
        if nobefore == "trace":   # a triggered self-cast (a passive aura) has no wire line: the server trace has it (q436: 32 `spell_go` lines, none on the wire)
            c.append(Z.E("spell_go by %d on %d %d" % (who, who, spid), "trace", after="pw", within=hi, mn=1,
                         any_=["spell_start by %d on %d %d" % (who, who, spid)], quote=quote))
            continue
        txt, alt = sp(spid, who)
        if nobefore:
            c.append(Z.F(txt, "wire", after="pw", within=nobefore, any_=alt, quote="%s: not before %d s" % (row, nobefore)))
        c.append(Z.W(tl, txt, lo, hi, quote, any_=alt))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Twin Emperors fight One: %s" % row, a, c)
    card(cid, "Twin-Emperors", title, Z.finish(st, [fight]), hold + 90,
         ["SHEET row %s (one mechanic per card; the bundled aq-twins-fight reads it together with others)." % row] + header)


def card_twins_swap_cadence():
    """TE-M2b: the interval between the teleport swaps (the C++ timer, 30000-40000 ms, counts through the 2 s freeze: boss_twinemperors.cpp:654-658, :410-422). The probe reads four swaps in a row on both worlds;
    the window of each interval is loose (28..44 s) so a run reads a measurement, not a statistical red. On w1 the trace carries the drawn value of each repeat (the last column of the `fire 1527644` line),
    the interval minus that value is the pause the freeze adds (about 2 s if the hold pauses the timers, 0 if not)."""
    name, ent, guid, hold = "Emperor Vek'lor", 15276, 88077, 175
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    txt, alt = sp(26638, ent)
    c = [Z.prem_att(ent), Z.E(txt, "wire", after="pw", within=44, mn=1, any_=alt, quote="TE-M2b the first swap (spell 26638 by Vek'lor) within 44 s of the pull")]
    for k, (lo, hi) in enumerate(((58, 90), (88, 132), (118, 172)), 2):
        c.append(Z.E(txt, "wire", after="pw+%d" % lo, within=hi - lo, mn=1, any_=alt,
                     quote="TE-M2b swap %d comes %d..%d s after the pull (the rule's own 30..40 s apart, boss_twinemperors.cpp:654-658)" % (k, lo, hi)))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Twin Emperors fight One for four swaps: the intervals", a, c)
    card("aq-twins-swap-cadence", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' swap cadence", Z.finish(st, [fight]), hold + 90,
         ["SHEET row TE-M2b. PROBE: the verdict only holds the loose windows; the measurement is in the wire (the `start 26638 by 15276` times, the interval of each pair) and, on w1, in the trace (`fire 1527644` and the drawn value in its last column: interval - drawn value = the pause of the freeze, expected 2 s on the rows' COMBAT_HOLD with PAUSE_TIMERS, 0 on the module).",
          "Not judged: the 30..40 s bound itself on w1 (a statistical red before the fix, never after it)."])


def card_twins_swap():
    card_twin_one("aq-twins-swap", "TE-M2", "Temple of Ahn'Qiraj: the Twin Emperors' teleport swap",
                  [("TE-M2 Vek'lor's first teleport swap 26638 at 30..40 s (boss_twinemperors.cpp:425-440)", 26638, 15276, 29, 44, 27),
                   ("TE-M2 Vek'nilash teleports in the same swap (spell 26638 by both)", 26638, 15275, 29, 44, 0)], 55,
                  ["UNVERIFIED: the freeze and the threat to the nearest are not judged, only the cast of both."])


def card_twins_healbrother():
    card_twin_one("aq-twins-healbrother", "TE-M3", "Temple of Ahn'Qiraj: the Twin Emperors' Heal Brother",
                  [("TE-M3 Heal Brother 7393 within 60 yd, tried every update, cast every 1.5 s (boss_twinemperors.cpp:670-681)", 7393, 15276, 0, 12, 0)], 20,
                  ["UNVERIFIED: that Vek'lor casts it while the pair is in range; only his own line is read."])


def card_twins_doubleattack():
    card_twin_one("aq-twins-doubleattack", "TE-M6", "Temple of Ahn'Qiraj: Vek'nilash's Double Attack",
                  [("TE-M6 Vek'nilash Double Attack 18943 kept up in the fight (boss_twinemperors.cpp:846-847)", 18943, 15275, 0, 15, "trace")], 25,
                  ["UNVERIFIED: that Vek'nilash reaches One's melee in the first 15 s and that the aura's self-cast (a passive, triggered cast) is a trace `spell_go` line by 15275: q436 had none on the wire and 32 in the trace."])


def card_twins_cadence():
    """TE-M4 with TWO players on Vek'lor's threat list (the normal list): one Blizzard 26607 per 15..20 s and never two within a few seconds (boss_twinemperors.cpp:698-710,
    :584; the random player but the top one is found at once). The One-alone card (aq-twins-fight) proves the single-entry gap; this one proves the rows' two event-gated
    rules (1527648 more than one entry / 1527652 at most one) never fire together or back to back: a Blizzard channeled for ~10 s must not be followed by another at once."""
    names = ["Two"]
    name, ent, guid, hold = "Emperor Vek'lor", 15276, 88077, 75
    pre = raid_steps(names, "Setup: a new instance at Emperor Vek'lor, Two joins", name, guid, join_spot=None, ai=True, summon=True, near=False)  # q814 w1: Twoc was already fighting the twins away from One at the read (alive, god, 1 hp): the premise that matters is Two on the threat list (the Fight step)
    a = Z.pull_boss(ent, name, guid, wait_after="pt")  # q740: the summoned bot Two may pull him before One does (about 1 s before the god-on answer); the pull line is read from the Join step on
    # q356 w1: `Bot Twoh could not execute attack.` right after the pull (One was still in the air), so Two never joined the list and the old rows' step 0 had no
    # second entry; the order is repeated until a `.list threat` read shows Two on his list
    a += [Z.w(5)]
    for k in range(3):
        a += [Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target (he must be on the list); said again, a refused order is lost"), Z.w(2.5)]
    a += [Z.mark("tr"), Z.pick(name, every=0.5, mx=10), Z.say(".list threat", "FALLBACK, a GM read: Two on his threat list"), Z.w(2), Z.mark("cw")]
    a += [Z.keep_hold("trtA", hold, name), Z.w(1)]
    txt, alt = sp(26607, 15276)
    c = [Z.prem_att(ent, mk_after="pt", within=60),
         Z.E("- Player Two", "chat", after="tr", within=8, mn=1, premise=True,
             quote="Premise: Two is on Vek'lor's threat list (a `.list threat` line); otherwise the normal-list cadence cannot be judged"),
         Z.E(txt, "wire", after="pw", within=70, mn=2, any_=alt,
             quote="TE-M4 with two on the list: at least two Blizzards 26607 in 70 s of the pull (first 15..20 s, then every 15..20 s; boss_twinemperors.cpp:584, :698-710)"),
         Z.F(txt, "wire", anchor=txt, anchor_log="wire", after="pw", plus=0.5, within=9.5, any_=alt,
             quote="TE-M4 one Blizzard per 15..20 s: no second Blizzard within 10 s of one (a rule that re-fires at once on a false gate shows here)")]
    fight = Z.Step("Fight", "Vek'lor is pulled with two players on his list: one Blizzard per 15..20 s", a, c)
    card("aq-twins-cadence", "Twin-Emperors", "Temple of Ahn'Qiraj: Vek'lor's Blizzard cadence with two players on the list", Z.finish(pre[0], pre[1:] + [fight]), hold + 130,
         ["SHEET row TE-M4 (cadence with two on the list; the single-entry gap is aq-twins-fight). Green on the C++ world already; on rows it proves the event-gated pair of rules of the package aq-twins-blizzard-single after the apply.",
          "UNVERIFIED: that Two stays on the threat list (the bot attacks One's target) and that the wire prints a Blizzard as `start 26607 by 15276` once per cast."],
         companion=names)
    CARDS[-1].raid = True


def card_twins_swap_in_combat():
    """TE-M2 + TE-M4 across the swap (rows package aq-twins-swap-in-combat/1196): both twins swap 30..40 s after the pull with Two on Vek'lor's list; a twin out of
    combat is not frozen (the core must not log "not in combat, skipping"), and the swap must not leave the two Blizzard rules out of phase (a second Blizzard within 10 s)."""
    names = ["Two"]
    name, ent, guid, hold = "Emperor Vek'lor", 15276, 88077, 85
    pre = raid_steps(names, "Setup: a new instance at Emperor Vek'lor, Two joins", name, guid, join_spot=None, ai=True, summon=True, near=False)
    a = Z.pull_boss(ent, name, guid, wait_after="pt")
    a += [Z.w(5)]
    for k in range(3):
        a += [Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target (he must be on the list); said again, a refused order is lost"), Z.w(2.5)]
    a += [Z.mark("tr"), Z.pick(name, every=0.5, mx=10), Z.say(".list threat", "FALLBACK, a GM read: Two on his threat list"), Z.w(2), Z.mark("cw")]
    a += [Z.keep_hold("trtA", hold, name), Z.w(1)]
    bl, balt = sp(26607, 15276)
    sw, salt = sp(26638, 15276)
    c = [Z.prem_att(ent, mk_after="pt", within=60),
         Z.E("- Player Two", "chat", after="tr", within=8, mn=1, premise=True,
             quote="Premise: Two is on Vek'lor's threat list (a `.list threat` line)"),
         Z.E(sw, "wire", after="pw", within=60, mn=1, any_=salt,   # the first swap: the Join pull starts his combat before pw, so a window counted from an attack line floats (w1 q913: the line after pw was 30 s into the fight, the swap 12 s later)
             quote="TE-M2: Vek'lor's first teleport swap 26638 comes within 60 s of the pull (boss_twinemperors.cpp:425-440)"),
         Z.E(sw, "wire", anchor=salt[0], anchor_log="wire", plus=29, within=12, mn=1, any_=salt,   # w1 q913 37.3 s and w2 q909 37.6 s between the first and the second swap
             quote="TE-M2: the second swap 26638 follows the first by 30..40 s (the 30..40 s timer of boss_twinemperors.cpp:425-440, read between two swaps: the start of his combat is not on the wire's first line)"),
         Z.E(bl, "wire", anchor=salt[0], anchor_log="wire", plus=0, within=45, mn=1, any_=balt,   # the swap prints as a `spell` line only
             quote="TE-M4 after the swap: a Blizzard 26607 within 45 s of it (w1 q913: 37.3 s, the rows Blizzard step has no eligible target for ~20 s after a swap; w2 shows a 34 s gap too; the clause only guards against a Blizzard gated for good) (the threat wipe must not leave the Blizzard rules gated for good; boss_twinemperors.cpp:698-710)"),
         Z.F(bl, "wire", anchor=bl, anchor_log="wire", after="pw", plus=0.5, within=9.5, any_=balt,
             quote="TE-M4 / no second Blizzard within 10 s of one, before or after the swap"),
         Z.F("not in combat, skipping", "console", after="pw", within=hold,
             quote="a swap with a twin out of combat must not log 'not in combat, skipping' (COMBAT_HOLD on a twin not in combat)")]
    fight = Z.Step("Fight", "Vek'lor is pulled with two players on his list: the swap, then the Blizzards", a, c)
    card("aq-twins-swap-in-combat", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' swap while fighting, and the Blizzards after it", Z.finish(pre[0], pre[1:] + [fight]), hold + 130,
         ["SHEET rows TE-M2 and TE-M4 (package aq-twins-swap-in-combat, delta 20261230250000: condition 509001 on step 4 of rule 1527644 + the Blizzard re-arm). Proof of the rows on w1; the C++ world is the baseline.",
          "UNVERIFIED: that the 'not in combat, skipping' line (rows only) reaches the console log at all on a release, and that Arcane Burst 568 needs a player within 10 yd (not judged here)."],
         companion=names)
    CARDS[-1].raid = True


def card_ouro_spawner_probe():
    """q241: on w2 Ouro came up ~10 s after `.gm off`, on w1 not in 30 s. The spawner's summon is a line-of-sight event (C++ MoveInLineOfSight, rows OOC_LOS 1595702,
    temple_of_ahnqiraj.py:270): it needs the player to MOVE into the spawner's view. This card says whether `.gm off` alone does it (u1: a still player, 14 s), then One
    hops to the spawner again (a real move: u2, 14 s). No wait_for: every line is a plain window, so a world that never summons still judges."""
    name, ent, guid = "Ouro", 15517, 88073
    a0 = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at Ouro's spawner") + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the run keeps it")]
    st = Z.setup_step("Setup: a new instance at Ouro's spawner", a0, [])
    a = [Z.lua("TargetByName('Ouro Spawner', true) return 'spawner ' .. tostring(UnitName('target'))", "the spawner is selected"), Z.w(1), Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of the spawner's AI"), Z.w(2), Z.mark("aie"),
         Z.mark("u0"), Z.say(".gm off", "One is a player beside the spawner, standing still"), Z.w(1), Z.say(".gm visible on"), Z.w(14), Z.mark("u1"),
         Z.say(".go creature 88073", "FALLBACK: One hops to the spawner again, a real move"), Z.w(14), Z.mark("u2")]
    c = Z.ai_checks("Ouro Spawner") + [
         Z.E("seen 15517 hp", "wire", after="u0", before="u1", mn=1, quote="q248/q249: on the C++ world Ouro comes up within 1 s of `.gm off` (a still player: the cast 26061 by 15957 at the same ms); on the rows world it never did, neither then nor after the hop"),
         Z.E("seen 15517 hp", "wire", after="u0", before="u2", mn=1, quote="OBSERVATION: Ouro comes up at all in 28 s, still or after the hop")]
    fight = Z.Step("Probe", "One is a player at the spawner: does Ouro come up without a move, and after one", a, c)
    card("aq-ouro-spawner-probe", "Ouro", "Temple of Ahn'Qiraj: Ouro's spawner, still player and a move", Z.finish(st, [fight]), 120,
         ["Probe for q241 (w1 rows: no Ouro in 30 s; w2 C++: Ouro 10 s after `.gm off`); the read is the run's wire log: the line `seen 15517 hp` and its time in relation to marks u0, u1, u2."])


def card_boss(cid, group, name, ent, guid, hold, wins, header):
    counts = COUNTS.get(cid, [])
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    anc = wins[0][5] if len(wins[0]) > 5 else ent    # a window may name another caster (the Royal Guards 15984): the first one is the clock's anchor
    tl = Z.TL("trtA", "t", anchor=(Z.att(anc), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent)]
    for win in wins:
        quote, spid, lo, hi, cite = win[:5]
        who = win[5] if len(win) > 5 else ent
        txt, alt = sp(spid, who)
        if spid == 4801:   # the Blink is one of three spells (boss_skeram.cpp:30-32)
            alt = alt + [sp(w, ent)[0] for w in (8195, 20449)] + [sp(w, ent)[1][0] for w in (8195, 20449)]
        if spid == 720:   # the three webs are shuffled at every Reset (boss_fankriss.cpp:249-253): the first one is any of them (q150 w2: 731/1121 came)
            alt = alt + [sp(w, ent)[0] for w in (731, 1121)] + [sp(w, ent)[1][0] for w in (731, 1121)]
        c.append(Z.W(tl, txt, lo, hi, "%s (%s)" % (quote, cite), any_=alt))
    for quote, txt, mn, mx, cite in counts:
        c.append(Z.E(txt, "wire", after="pw", within=hold, mn=mn, **({"mx": mx} if mx else {}), quote="%s (%s)" % (quote, cite)))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "%s fights One: the first casts at their first times" % name, a, c)
    card(cid, group, "Temple of Ahn'Qiraj: %s's timers" % name, Z.finish(st, [fight]), hold + 75,
         ["Layer 3: the boss's own rows only (spell ids, first times, target rule). No lab aid: the GM hops to the boss in a fresh instance.",
          "One is a god and the keep hold hits the boss a little every second so One stays his victim (the keep hold of the ZG and MC cards).",
          "UNVERIFIED: the boss's AI is the module's on a C++ world and EventAI on a rows world; the window sizes follow the shared timer ranges, not a wire run."] + header)


# The trio: Kri 15511 is pulled, Yauj 15543 and Vem 15544 join (they share the pull), so the casts are read by their own entries.
TRIO = [(15511, "Kri"), (15543, "Yauj"), (15544, "Vem")]


def card_trio_timers():
    name, ent, guid, hold = "Lord Kri", 15511, 87602, 75
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent)]
    for quote, spid, who, lo, hi, cite in [
            ("BT-M1 Kri: Thrash 3391 on himself, first at 4..7 s", 3391, 15511, 3, 8, "boss_bug_trio.cpp:269"),
            ("BT-M1 Kri: Cleave 19983 at the victim, first at 4..8 s", 19983, 15511, 3, 9, "boss_bug_trio.cpp:251"),
            ("BT-M5 Yauj: Ravage 24213 at the victim, first at 4..9 s", 24213, 15543, 3, 10, "boss_bug_trio.cpp:366"),
            ("BT-M1 Kri: Toxic Volley 25812 on himself, first at 8..10 s", 25812, 15511, 7, 11, "boss_bug_trio.cpp:260"),
            ("BT-M3 Yauj: Fear 19408 on herself, first at 10..20 s", 19408, 15543, 9, 21, "boss_bug_trio.cpp:338"),
            ("BT-M9 Vem: Knockback 18813 at the victim, first at 15..20 s", 18813, 15544, 14, 21, "boss_bug_trio.cpp:431")]:
        txt, alt = sp(spid, who)
        c.append(Z.W(tl, txt, lo, hi, "%s (%s)" % (quote, cite), any_=alt))
    for q, spid, who, mn, mx in [("Kri's Cleave 19983 repeats: at least 3 in 75 s", 19983, 15511, 3, None), ("Kri's Toxic Volley 25812 repeats: 3..10 in 75 s", 25812, 15511, 3, 10),
                                 ("Kri's Thrash 3391 repeats: at least 4 in 75 s", 3391, 15511, 4, None), ("Yauj's Fear 19408 repeats: 2..5 in 75 s", 19408, 15543, 2, 5),
                                 ("Yauj's Heal 25807 comes at least once in 75 s (the keep hold's hits hurt Kri)", 25807, 15543, 1, None), ("Yauj's Ravage 24213 repeats: 2..6 in 75 s", 24213, 15543, 2, 6),
                                 ("Vem's Knockback 18813 repeats: 2..7 in 75 s", 18813, 15544, 2, 7)]:
        c.append(Z.E("start %d by %d" % (spid, who), "wire", after="pw", within=hold, mn=mn, **({"mx": mx} if mx else {}),
                     quote="BT-M1/M3/M4/M5/M9 %s (boss_bug_trio.cpp; the old b294p4's cadence count)" % q))
    txt = sp(19128, 15544)[0]    # the `start` line only: the any_ `spell` line of the same cast would count it twice (q814: 8 and 10 lines for 4 and 5 casts)
    c.append(Z.E(txt, "wire", after="pw", within=hold, mn=2, mx=5,
                 quote="BT-E1 Vem: Knockdown 19128 is cast 2..5 times in the 75 s after the pull (boss_bug_trio.cpp:438-447; the old b294p4's count)"))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The trio fights One: each bug's first casts at their first times", a, c)
    card("aq-bugtrio-timers", "Bug-Trio", "Temple of Ahn'Qiraj: the Bug Trio's timers", Z.finish(st, [fight]), hold + 75,
         ["SHEET rows BT-M1, BT-M3, BT-M5, BT-M9 (first casts; the three share the pull). Not here: Charge (BT-M8, needs range), Heal (BT-M4, needs a hurt ally), the Knockdown target (BT-E1, the known C++/rows difference; its cast count 2..5 is judged here), the death yells and slot (BT-M2, M6, M7).",
          "One is a god; the keep hold hits Kri so One stays his victim. UNVERIFIED: that Yauj and Vem reach One's melee inside the first 20 s; a miss reads red on Vem's Knockback only."])


def card_sartura_cleave_hold():
    """SA-M8 (rows only): Sundering Cleave's countdown stands still while she whirls (the module counts the timer only outside the Whirlwind, boss_sartura.cpp:198-231):
    a `held` trace line when the Whirlwind starts, a `released` one when it ends (EFLAG_TIMER_COUNT_COND on event 1551612)."""
    name, ent, guid, hold = "Battleguard Sartura", 15516, 87648, 45
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    txt, alt = sp(26083, ent)
    c = [Z.prem_att(ent), Z.W(tl, txt, 7, 13, "SA-M1 premise: the Whirlwind comes (boss_sartura.cpp:207)", any_=alt)]
    c.append(Z.E("eai by 15516 on 0 1551612 0 held", "trace", after="pw", within=hold, mn=1,
                 quote="SA-M8 Sundering Cleave's timer is held while she whirls (rows event 1551612 flag 0x4000; module boss_sartura.cpp:198-231)"))
    c.append(Z.E("eai by 15516 on 0 1551612 0 released", "trace", after="pw", within=hold, mn=1,
                 quote="SA-M8 and released when the Whirlwind ends (the trace form the Viscidus card proved on w1, q916)"))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Cleave held", "Sartura whirls: the Cleave timer is held, then released", a, c)
    card("aq-sartura-cleave-hold", "Sartura", "Temple of Ahn'Qiraj: Sartura's Sundering Cleave timer stands still in the Whirlwind", Z.finish(st, [fight]), hold + 75,
         ["SA-M8: parity of the Cleave countdown with the module (rows delta 20261230320000). The C++ world has no trace lines of the rows' EventAI, so the step is expected to fail there.",
          "The held/released trace text is the form proved by aq-viscidus-globs on w1 (q916)."])
    CARDS[-1].expect_fail = {"w2": ["Cleave held"]}


def card_sartura_swing_after_whirl():
    """SA-M9: the first swing after the Whirlwind (boss_sartura.cpp:191-193: the haste mod off, the swing timer set to 100 ms). The card measures
    whirlwind end (aura 26083 off) to her first melee on One: within 4.0 s (q947: 2.3 s on w1, 1.2 s on w2; the 100 ms timer is not wire-measurable behind her Cleave and her walk to the new victim); the rows have no command for the swing timer."""
    name, ent, guid, hold = "Battleguard Sartura", 15516, 87648, 45
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    c = [Z.prem_att(ent),
         Z.E("aura- 15516 26083", "wire", after="pw", within=hold, mn=1, premise=True, quote="Premise: the first Whirlwind (15 s) comes and goes within the hold"),
         Z.E("melee by 15516 on player", "wire", anchor="aura- 15516 26083", anchor_log="wire", plus=0, within=4.0, mn=1,
             quote="SA-M9 her first swing comes within 4.0 s of the Whirlwind's end (the module sets the swing timer to 100 ms, boss_sartura.cpp:192-193; q947: +2.29 s on w1 and +1.19 s on w2, q993: +0.37 s on w1 and +3.62 s on w2, her Cleave and the walk to the new victim come first; without the step there was no swing at all before the next Whirlwind)")]
    samp = ("if UnitName('target') ~= 'Battleguard Sartura' then TargetByName('Battleguard Sartura', true) end "
            "local d = (CheckInteractDistance('target', 3) and 'le10') or (CheckInteractDistance('target', 2) and 'le11') or (CheckInteractDistance('target', 4) and 'le30') or 'far' "
            "local aspd, aspo = UnitAttackSpeed('target') return 'sa9 dist=' .. d .. ' victim=' .. tostring(UnitName('targettarget')) .. ' asp=' .. tostring(aspd) .. '/' .. tostring(aspo) .. ' combat=' .. tostring(UnitAffectingCombat('target')) .. ' hp=' .. tostring(UnitHealth('target'))")
    for n in range(hold):
        a += [Z.lua(samp, "PROBE: One's distance class to Sartura and her victim, every second"), Z.FACE if n % 4 == 0 else Z.w(0.1), Z.w(0.9)]
    a += [Z.w(1)]
    fight = Z.Step("Fight", "Sartura whirls and swings again", a, c)
    card("aq-sartura-swing-after-whirl", "Sartura", "Temple of Ahn'Qiraj: Sartura swings again within 4.0 s of the Whirlwind's end", Z.finish(st, [fight]), hold + 75,
         ["SHEET row SA-M9 / limit SA-L2: a measuring card. The gap from `aura- 15516 26083` to her first `melee by 15516 on player` is the number to read on both worlds.",
          "UNVERIFIED: the wire form `aura- 15516 26083` for her own Whirlwind and that her melee is on the wire (aq-viscidus uses `melee by <entry> on player`)."])


def card_sartura_victims():
    """SA-M2: Battleguard Sartura takes a random threat target every 1..2 s in a whirlwind and every 3..7 s outside one (boss_sartura.cpp:144-152,
    :177-221). Two bots (2 million hp each) and One in a raid; Two pulls her; her target's target is read every second for 40 s and the card
    wants at least three changes of that name (the old b294p5 measure)."""
    names = ["Two", "Three"]
    pre = raid_steps(names, "Setup: a new instance at Battleguard Sartura, the bots join", "Battleguard Sartura", 87648, join_spot=None, ai=True)
    pick = "if UnitName('target') ~= 'Battleguard Sartura' then TargetByName('Battleguard Sartura', true) return false end "
    a = [Z.mark("pull")] + [x for nm in names for x in (
              Z.lua("for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, '%s') then TargetUnit(u) return '%s targeted' end end return '%s not found'" % (nm, nm, nm), "%s is selected" % nm),
              Z.say(".modify hp 2000000", "FALLBACK: %s has 2 million health (the .modify hp sets health AND max)" % nm), Z.w(1))] + [
         Z.say(".bot attack Two", "the player's own bot command: Two attacks Sartura (the pull)"), Z.w(1),
         Z.until(pick + "return UnitAffectingCombat('target') == 1", every=1, mx=25, mk="a1", c="Sartura is in combat: the pull"),
         Z.mark("v0"), Z.lua("trtv = nil trtn = 0 return 'sa2 sampling'", "the victim sample starts"),
         Z.until(pick + "local n = UnitName('targettarget') if n and n ~= trtv then if trtv then trtn = trtn + 1 end trtv = n end return false", every=1, mx=40, c="the victim name is sampled every second for 40 s"),
         Z.lua("return 'sa2 victim ' .. (trtn >= 3 and 'changed' or ('stuck ' .. tostring(trtn)))", "the changes counted"), Z.w(2)]
    c = [Z.E("Battleguard Sartura", "combat", after="pull", within=40, mn=1, premise=True, quote="Sartura is in combat (Two pulled her); otherwise cannot judge"),
         Z.E("sa2 victim changed", "lua", after="v0", within=48, mn=1,
             quote="SA-M2: Sartura changes her victim at least three times in 40 s (a random threat pick every 1..2 s in a whirlwind, every 3..7 s outside; boss_sartura.cpp:144-152, :177-221)")]
    fight = Z.Step("Fight", "Sartura fights Two and One: her victim changes", a, c)
    card("aq-sartura-victims", "Sartura", "Temple of Ahn'Qiraj: Battleguard Sartura's random victim", Z.finish(pre[0], pre[1:] + [fight]), 200,
         ["SHEET row SA-M2. Port of the old b294p5's victim sample without its Royal Guard clauses (those are aq-sartura-guards).",
          "UNVERIFIED: that her target's target reads as a name in the sample (a bot or One); the first lab run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_skeram_imagedeath():
    """SK-M7: the images die at once when the real Skeram is dead (boss_skeram.cpp:197-200: an image whose instance slot is DONE kills itself;
    rows:L569-571). He is taken under 75 %, the images exist (a lua count of Skeram units near One), then the real one dies by `.die`; four seconds
    later the same count is 0. UNVERIFIED: the lua count (the images may stay targetable as corpses; the count skips dead units) and that `.die`
    reaches the real one (selected by max health 466375, like real_push)."""
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    st = setup("Setup: a new instance at Skeram's spot, selected", name, guid)
    n = Z.esc(name)
    cnt = ("local c = 0 ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == '%s' and not UnitIsDead('target') then c = c + 1 end end return 'live=' .. c" % n)
    a = Z.pull_boss(ent, name, guid)
    a += [Z.w(3)] + Z.stop_melee() + Z.hop_to(guid, "One beside the REAL Skeram", wait=3) + real_push(name, 74, "q1", "sk0") + [Z.w(3), Z.mark("sk1"), Z.lua(cnt, "the live Skeram units near One before his death (the real one and his images)"), Z.w(1)]
    a += [Z.until("local ok = UnitName('target') == '%s' and UnitHealthMax('target') == 466375 "
                  "if not ok then ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == '%s' and UnitHealthMax('target') == 466375 then ok = true break end end end "
                  "return ok" % (n, n), every=0.5, mx=16, c="the REAL Skeram is selected again"),
          Z.mark("kd"), Z.say(".die", "FALLBACK: the real Skeram dies"), Z.w(4), Z.mark("sk2"), Z.lua(cnt, "the live Skeram units near One after his death"), Z.w(2)]
    c = [Z.prem_att(ent),
         Z.E("live=", "lua", after="sk1", before="kd", mn=1, premise=True, quote="the count read; otherwise cannot judge"),
         Z.F("live=0", "lua", after="sk1", before="kd", premise=True, quote="Premise: after the split under 75 % at least one Skeram unit is alive near One"),
         Z.E("live=0", "lua", after="sk2", within=6, mn=1,
             quote="SK-M7: four seconds after the real Skeram's death no image of him is alive (an image kills itself while the slot is DONE, boss_skeram.cpp:197-200, rows:L569-571)")]
    fight = Z.Step("Fight", "Skeram splits under 75 %, then the real one dies: the images die with him", a, c)
    card("aq-skeram-imagedeath", "Skeram", "Temple of Ahn'Qiraj: Skeram's images die with him", Z.finish(st, [fight]), 150,
         ["SHEET row SK-M7 (replaces the flat b294pc12's image part). One split, then `.die` on the real one; the live-unit count goes to 0.",
          "UNVERIFIED: the lua count of live Skeram units; a first lab run is the probe."])


def thr_hook():
    """The old cards' lua capture (chat clocks, `.list threat` into TRTV): the first step of BlackwingLair/_ported/vaelastrasz-intro.src.toml."""
    import tomllib
    h = tomllib.load(open(os.path.join(ROOT, "BlackwingLair", "_ported", "vaelastrasz-intro.src.toml"), "rb"))["step"][0]
    return Z.Step(h["name"], h["card_text"], [(d, None) for d in h["actions"]], [], True)


def thr_read(mk):
    expr = "local s = 'th %s One=' .. tostring(TRTV['One']) return s" % mk
    return [Z.mark(mk), Z.lua("trtord = {} TRTV = {} return 'th reset %s'" % mk, "the threat capture is cleared before the read"),
            Z.say(".list threat", "FALLBACK, a GM read: the boss's threat list"), Z.w(2), Z.lua(expr, "One's threat value on the list")]


def card_skeram_threatwipe():
    """SK-M4 (threat wiped) and SK-M5 (the split yell at the last split): One's threat on the real Skeram is nonzero after a GM hit, 0 after the first
    split's unison blink (DoResetThreat, boss_skeram.cpp:372, rows 5311002; the entry stays on the list with 0), and the third split (under 25 %)
    makes him yell (SAY_SPLIT only when NextSplitPercent < 26, :274-275). One does not hit after the wipe: MELEE_OFF, and the push stops under the percent."""
    name, ent, guid = "The Prophet Skeram", SKERAM_E, SKERAM_GUID
    st = setup("Setup: a new instance at Skeram's spot, selected", name, guid)
    hook = thr_hook()
    a = Z.pull_boss(ent, name, guid)
    a += [Z.w(3)] + Z.stop_melee() + Z.hop_to(guid, "One beside the REAL Skeram", wait=3)
    a += [Z.mark("ds0")] + real_push(name, 99, "ps0", "ds1") + [Z.say(".damage 1000", "FALLBACK: a hit of 1000 for One's threat"), Z.w(1)] + thr_read("t0")
    a += real_push(name, 74, "q1", "ds2") + [Z.w(3)] + Z.hop_to(guid, "One beside the REAL Skeram again", wait=3)
    a += [Z.until("local ok = UnitName('target') == '%s' and UnitHealthMax('target') == 466375 "
                  "if not ok then ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == '%s' and UnitHealthMax('target') == 466375 then ok = true break end end end "
                  "return ok" % (Z.esc(name), Z.esc(name)), every=0.5, mx=16, c="the REAL Skeram is selected for the read")] + thr_read("t1")
    a += real_push(name, 49, "q2", "ds3") + [Z.w(3)] + Z.hop_to(guid, "One beside the REAL Skeram", wait=3) + real_push(name, 24, "q3", "ds4") + [Z.mark("y3"), Z.w(8)]
    c = [Z.prem_att(ent),
         Z.E("th t0 One=", "lua", after="t0", within=6, mn=1, premise=True, quote="the first threat read answered"),
         Z.F("One=nil", "lua", after="t0", within=6, premise=True, quote="Premise: One is on the list before the split"),
         Z.F("One=0", "lua", after="t0", within=6, premise=True, quote="Premise: One's threat is nonzero before the split (a GM hit of 1000)"),
         Z.E("th t1 One=0", "lua", after="t1", within=6, mn=1,
             quote="SK-M4: after the first split's unison blink One's threat on him is 0 (DoResetThreat; the entry stays, boss_skeram.cpp:372, rows 5311002)"),
         Z.E("The Prophet Skeram yells", "chat", after="q3", within=12, mn=1,
             quote="SK-M5: the split under 25 % makes him yell (SAY_SPLIT, boss_skeram.cpp:274-275); the text is not compared")]
    fight = Z.Step("Fight", "Skeram: threat before and after the first split, the yell at the third", a, c)
    card("aq-skeram-threatwipe", "Skeram", "Temple of Ahn'Qiraj: Skeram's threat wipe at the split, the split yell", Z.finish(st, [hook, fight]), 260,
         ["SHEET rows SK-M4 (threat wipe) and SK-M5 (split yell); replaces the flat b294p2, b294p12 and b294pc12 readings of the same two things.",
          "UNVERIFIED: the TRTV capture reads One's value on the real Skeram's list (the old cards' lua), that 1000 damage leaves a nonzero value, and that the 25 % split's yell reaches the chat."])


def _huhuran_down():
    """Princess Huhuran killed from a fresh instance: her gate 21783 (the Twins' entrance door) opens (HU-M6)."""
    return (Z.pull_boss(15509, "Princess Huhuran", 88014) + [Z.w(2), Z.MELEE_OFF, Z.pick("Princess Huhuran", every=0.5, mx=12), Z.mark("hk"),
            Z.say(".die", "FALLBACK: Huhuran dies, the Twins' entrance door opens"), Z.w(4)])


def card_twins_doors():
    """TE-M9: the Twins' entrance door 21783 (shut by the pull, open again on the evade, shut by the second pull, open on their death) and the exit door 21784
    (shut until their death): boss_twinemperors.cpp:309-318, :332-335; instance_temple_of_ahnqiraj.cpp:374-390. Huhuran is killed first (it opens 21783)."""
    st = setup("Setup: a new instance at Huhuran, selected", "Princess Huhuran", 88014)
    def rd(mk, guid, why):
        return [Z.mark(mk), Z.say(".gobject info %d" % guid, "FALLBACK, a GM read: " + why), Z.w(2.5)]
    a = _huhuran_down() + rd("d1", 21783, "the entrance door after Huhuran's death")
    a += [Z.say(".gm on", "One may hop to the Twins"), Z.w(1)] + rd("e0", 21784, "the exit door before the fight")
    a += Z.pull_boss(15276, "Emperor Vek'lor", 88077, pw="pwt", mk="at") + [Z.w(2), Z.mark("sl1"), Z.say(".debug instancedata 4", "FALLBACK, a GM read: slot 4 after the pull"), Z.w(2)]
    a += rd("d2", 21783, "the entrance door while they fight")
    a += [Z.MELEE_OFF, Z.mark("ev"), Z.say(".gm on", "One is a GM: nobody to fight, the Twins evade"),
          Z.wait_for("wire", "attack stop by 15276", 60, after="ev", c="the Twins give up and go home"), Z.w(25), Z.mark("sl2"),
          Z.say(".debug instancedata 4", "FALLBACK, a GM read: slot 4 after the evade"), Z.w(2)]
    a += rd("d3", 21783, "the entrance door after the evade") + rd("e2", 21784, "the exit door after the evade")
    a += Z.pull_boss(15276, "Emperor Vek'lor", 88077, pw="pw2", mk="a2") + [Z.w(2)] + rd("d4", 21783, "the entrance door at the second pull")
    a += [Z.MELEE_OFF, Z.pick("Emperor Vek'lor", every=0.5, mx=12), Z.mark("kd"), Z.say(".die", "FALLBACK: Vek'lor dies, his brother with him"), Z.w(4),
          Z.mark("sl3"), Z.say(".debug instancedata 4", "FALLBACK, a GM read: slot 4 after their death"), Z.w(2)]
    a += rd("d5", 21783, "the entrance door after their death") + rd("e1", 21784, "the exit door after their death")
    c = [Z.E("GO State: 0", "chat", after="d1", within=5, mn=1, premise=True, quote="Premise: Huhuran's death opened the entrance door 21783; otherwise cannot judge"),
         Z.E("GO State: 1", "chat", after="e0", within=5, mn=1, premise=True, quote="Premise: the exit door 21784 is shut before the fight; otherwise cannot judge"),
         Z.E("attack start by 15276 on ", "wire", after="d1", within=60, mn=1, premise=True, quote="Premise: Vek'lor fights One; otherwise cannot judge"),
         Z.E("Instance data 4 = 1", "chat", after="sl1", within=5, mn=1, quote="TE-M9 the pull: slot 4 = IN_PROGRESS"),
         Z.E("GO State: 1", "chat", after="d2", within=5, mn=1, quote="TE-M9 the pull shuts the entrance door 21783 (boss_twinemperors.cpp:313-318, rows 1527501 / 1527611)"),
         Z.E("Instance data 4 = 2", "chat", after="sl2", within=5, mn=1, quote="TE-M9 after the evade slot 4 = FAIL (2)"),
         Z.E("GO State: 0", "chat", after="d3", within=5, mn=1, quote="TE-M9 the evade opens the entrance door again (instance_temple_of_ahnqiraj.cpp:381-384, rows 1527502 / 1527612)"),
         Z.E("GO State: 1", "chat", after="e2", within=5, mn=1, quote="TE-M9 the exit door 21784 stays shut after the evade"),
         Z.E("GO State: 1", "chat", after="d4", within=5, mn=1, quote="TE-M9 the second pull shuts the entrance door again"),
         Z.E("Instance data 4 = 3", "chat", after="sl3", within=5, mn=1, quote="TE-M9 their death: slot 4 = DONE (3)"),
         Z.E("GO State: 0", "chat", after="d5", within=5, mn=1, quote="TE-M9 their death opens the entrance door (instance :385-388, rows 1527503 / 1527613)"),
         Z.E("GO State: 0", "chat", after="e1", within=5, mn=1, quote="TE-M9 their death opens the exit door 21784 (instance :385-388)")]
    fight = Z.Step("Fight", "Huhuran dead, the Twins pulled, evaded, pulled again and killed: the two doors", a, c)
    card("aq-twins-doors", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' two doors", Z.finish(st, [fight]), 330,
         ["TE-M9 (SHEET-twin-emperors.md): the entrance door 21783 and the exit door 21784 across the pull, the evade, the second pull and their death.",
          "UNVERIFIED: that the Twins evade when One is a GM (no target) within 60 s; that `.gobject info` of the spawn guids answers in this instance (21783 is proven by aq-huhuran-slot); that `.die` on Vek'lor ends both."])


def card_temple_triggers():
    """Audit rows 'Sartura and twins-intro area triggers': 4052 (a box 19.4 x 48.1 at -8176.8 1673.4 -32.2, rows script 5310042 / C++ DoHandleTempleAreaTrigger) puts
    Battleguard Sartura in combat with the zone while she is NOT_STARTED or FAIL (she then walks the 160 yd from her spot to One); 4047 (a sphere r 20 at -8968.0 1312.6 -104.7,
    script 5310043) starts the twins' intro once per instance (the Eye's emote, then Vek'lor's and Vek'nilash's lines). One hops to a spot outside each trigger and walks in."""
    st = setup("Setup: a new instance at Huhuran, selected", "Princess Huhuran", 88014)
    a = [Z.say(".go xyz -8145.0 1673.4 -34.0 531", "FALLBACK: One just outside the Sartura trigger box, 8 yd east of its east edge (the box is 48.1 yd along x and 19.4 along y, turned 11 degrees, DBC 4052: q1016 showed that the hop 17 yd east of the centre was INSIDE it and woke Sartura on both worlds), 160 yd from Sartura. # floor-ok: trt drops a hop onto the floor"), Z.mark("h1"), Z.w(10),
         Z.say(".gm off", "One is a player (a game master never fires the rows' trigger)"), Z.say(".gm visible on"), Z.w(6), Z.mark("w1"),
         Z.walk_to(-8176.8, 1673.4, "One walks west into the Sartura trigger box"), Z.mark("in1"), Z.w(0.5), Z.lua("TargetUnit('player') return 'self'", "One selected"), Z.say(".gps", "FALLBACK, a GM read: One's spot right after the walk, inside the box? (q1025: Sartura reached him 7 s after he stepped in and knocked him 27 yd away, so a read 10 s later saw the wrong spot and the first swing came before the mark)"), Z.w(45), Z.mark("e1"),
         Z.say(".gm on", "One is a GM again"), Z.w(1),
         Z.say(".go creature 88072", "FALLBACK: One at the Master's Eye in the twins' chamber, 79 yd from the intro sphere (q1005: the sphere's own centre has no floor, One fell through it)"), Z.mark("h2"), Z.w(6),
         Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(1), Z.mark("w2"),
         Z.walk_to(-8967.96, 1312.6, "One walks into the twins' intro sphere"), Z.mark("in2"), Z.w(35), Z.mark("e2"),
         Z.say(".go creature 88072", "FALLBACK: One back at the Master's Eye, out of the sphere"), Z.w(4), Z.mark("w3"),
         Z.walk_to(-8967.96, 1312.6, "One walks in a second time: the intro does not run again"), Z.w(20), Z.say(".gps", "FALLBACK, a GM read: a chat line inside the window, so the forbid is judged on a window with chat"), Z.w(4), Z.mark("e3")]
    c = [Z.E("Y: 167", "chat", after="in1", within=6, mn=1, any_=["Y: 166", "Y: 168", "Y: 165", "Y: 169"], premise=True,
             quote="Premise: One stands inside the Sartura trigger box (y 1649..1697, x -8186..-8167) after the walk: the .gps y is 165x-169x; q1006 read y 1645 at the mark, the walk was not done"),
         Z.E("melee by 15516 on player", "wire", after="in1", before="e1", mn=1,
             quote="SA trigger 4052: Sartura is put in combat with the zone and walks to One, 160 yd away (rows 5310042 / DoHandleTempleAreaTrigger): her first swing on One within 40 s of the walk-in"),
         Z.F("melee by 15516 on player", "wire", after="h1", before="w1",
             quote="SA trigger 4052: premise of the read, One 160 yd from her and outside the box is not attacked"),
         Z.E("Only flesh and bone", "chat", after="in2", before="e2", mn=1,
             quote="TE trigger 4047: the twins' intro starts when One enters the sphere (rows 5310043, DoHandleTempleAreaTrigger): Vek'lor's line within 35 s"),
         Z.F("Only flesh and bone", "chat", after="w3", before="e3",
             quote="TE trigger 4047: once per instance, the intro does not start again on a second entry (TwinsDialogueStartedOrDone, rows condition 531028)")]
    fight = Z.Step("Fight", "One walks into Sartura's trigger box, then into the twins' intro sphere, then again", a, c)
    eye = Z.Step("Eye line", "The Master's Eye says nothing of the Monty Python line in the intro", [Z.w(0.5)],
                 [Z.F("repressed", "chat", after="in2", before="e2", any_=["Help help"],
                      quote="TE trigger 4047: the intro's step markers (1 turn around, 2 rise) are not texts; the module said them as broadcast texts, so the Master's Eye said \"Help help! I'm being repressed!\" (broadcast text 1) and logged broadcast text 2 missing (w2 only): no such line in the intro window")])
    card("aq-temple-triggers", "Instance", "Temple of Ahn'Qiraj: the Sartura and twins-intro area triggers", Z.finish(st, [fight, eye]), 160,
         ["SHEET rows TR-U (audit 'Sartura and twins-intro area triggers').", "UNVERIFIED: that the walk reaches both trigger volumes on foot (the floor points are the DBC centres: the box is 26 yd tall); that the chat line is routed to One as a chat line and not an emote; the first run is the probe."])

def card_twins_leash():
    """TE-M7: a Twin evades when its victim stands above z -95 (boss_twinemperors.cpp:410-414; rows 1527545 / 1527645, condition 531510). The only ground above -95 is the
    corridor behind the entrance door (-8894 1392 -97.8 is below, -8890 1436 -89.5 above). Huhuran is killed first so the door is open. PROBE: that the Twin follows through."""
    st = setup("Setup: a new instance at Huhuran, selected", "Princess Huhuran", 88014)
    a = _huhuran_down() + [Z.say(".gm on", "One may hop to the Twins"), Z.w(1)] + Z.pull_boss(15275, "Emperor Vek'nilash", 88076, pw="pwt", mk="at") + [Z.w(3), Z.MELEE_OFF,
          Z.mark("la"), Z.say(".go xyz -8894 1392 -97.8 531", "FALLBACK: One below the leash line, in the corridor behind the entrance door (z -97.8)"),
          Z.wait_for("wire", "melee by 15275 on player", 45, after="la", mk="la2", c="Vek'nilash comes through the door and fights One"), Z.w(10), Z.mark("lb"),
          Z.say(".go xyz -8890 1436 -89.5 531", "FALLBACK: One above the leash line (z -89.5)"), Z.w(25), Z.mark("lc"),
          Z.say(".gm on", "One is a GM"), Z.w(5), Z.say(".debug instancedata 4", "FALLBACK, a GM read: slot 4 after the leash"), Z.w(2)]
    c = [Z.E("melee by 15275 on player", "wire", after="la", within=45, mn=1, premise=True, quote="Premise: Vek'nilash fights One at z -97.8; otherwise the leash cannot be judged"),
         Z.E("attack stop by 15275", "wire", after="la", within=60, mn=1, quote="TE-M7 a Twin whose OWN z is above -95 evades with its brother (boss_twinemperors.cpp:409-413, rows 1527545 / condition 531510; the trigger is the Twin's z, not One's, so how far it paths after One is a world's pathing, and the no-evade-below read was dropped, q865/q866)"),
         Z.E("attack stop by 15276", "wire", after="la", within=60, mn=1, quote="TE-M7 and his brother with him (EnterEvadeMode of the other boss, boss_twinemperors.cpp:411-412)"),
         Z.E("Instance data 4 = 2", "chat", after="lc", within=12, mn=1, quote="TE-M7 the leash sets slot 4 = FAIL (2)")]
    fight = Z.Step("Fight", "Huhuran dead; Vek'nilash fights One below z -95, then One hops above it: both evade", a, c)
    card("aq-twins-leash", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' leash above z -95", Z.finish(st, [fight]), 200,
         ["TE-M7 (SHEET-twin-emperors.md): a probe run first. If the Twin does not follow One through the door (Phase A premise fails on both worlds), record TE-M7 in READ-ONLY.md instead.",
          "UNVERIFIED: that the Twin paths through the open door to -8894 1392; that no other evade (unreachable, template leash) fires first; the Defender packs at 88017/88018 may disturb the read (One is a god)."])


def card_slot(cid, group, name, ent, guid, slot, row, cite, yell=None, gate=None, gate_note=', entry 180636', aggro_yell=False):
    """A boss's instance slot: IN_PROGRESS (1) after the pull, DONE (3) after his death; the aggro/death yells when named."""
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(2), Z.mark("sl1"), Z.say(".debug instancedata %d" % slot, "FALLBACK, a GM read: the slot after the pull"), Z.w(1.5)]
    if gate:
        a += [Z.mark("g1"), Z.say(".gobject info %d" % gate, "FALLBACK, a GM read: the gate while he fights"), Z.w(2)]
    a += [Z.MELEE_OFF, Z.pick(name, every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: %s dies (the selected boss)" % name), Z.w(4), Z.mark("sl3"),
         Z.say(".debug instancedata %d" % slot, "FALLBACK, a GM read: the slot after his death"), Z.w(2)]
    if gate:
        a += [Z.mark("g3"), Z.say(".gobject info %d" % gate, "FALLBACK, a GM read: the gate after his death"), Z.w(2)]
    c = [Z.prem_att(ent),
         Z.E("Instance data %d = 1" % slot, "chat", after="sl1", within=5, mn=1,
             quote="%s: slot %d is IN_PROGRESS (1) after the pull (%s)" % (row, slot, cite)),
         Z.E("Instance data %d = 3" % slot, "chat", after="sl3", within=5, mn=1,
             quote="%s: slot %d is DONE (3) after his death (%s)" % (row, slot, cite))]
    if gate:
        c += [Z.E("GO State: 1", "chat", after="g1", within=5, mn=1, premise=True, quote="%s: the gate (spawn guid %d%s) is closed while he fights; otherwise cannot judge" % (row, gate, gate_note)),
              Z.E("GO State: 0", "chat", after="g3", within=5, mn=1, quote="%s: the gate (spawn guid %d%s) opens on his death (%s)" % (row, gate, gate_note, cite))]
    if yell:
        c.append(Z.E("%s yells" % name, "chat", after="kd", within=10, mn=1,
                     quote="%s: the death yell (%s); the text is not compared, a yell by his name is" % (row, cite)))
    if aggro_yell:
        c.append(Z.E("%s yells" % name, "chat", after="a", within=8, mn=1,
                     quote="%s: the aggro yell on his attack start (%s); the text is not compared, a yell by his name is (the old b294p1's three lines)" % (row, cite)))
    fight = Z.Step("Fight", "%s: the slot after the pull and after his death" % name, a, c)
    card(cid, group, "Temple of Ahn'Qiraj: %s's instance slot%s" % (name, " and yells" if yell else ""), Z.finish(st, [fight]), 110,
         ["SHEET row %s. One is a god; `.die` on the selected boss kills him." % row,
          "UNVERIFIED: that `.debug instancedata %d` answers `Instance data %d = N` on both worlds in this instance; that `.die` kills the selected boss." % (slot, slot)])


def card_sentinel_transfer():
    """TR-M2: a Sentinel dies with a living buddy: it casts Transfer 2400 and Heal Brethren 26565 on the buddy (mob_anubisath_sentinel.cpp:290-313)."""
    name, ent, guid = "Anubisath Sentinel", 15264, 87564
    st = setup("Setup: a new instance at a Sentinel, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(3), Z.MELEE_OFF, Z.pick(name, every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Sentinel dies while its buddies live"), Z.w(5), Z.mark("ke")]
    c = [Z.prem_att(ent),
         Z.E("spell 2400 by 15264", "wire", after="kd", before="ke", mn=1, any_=["start 2400 by 15264"],
             quote="TR-M2: the dying Sentinel casts Transfer 2400 on a living buddy (mob_anubisath_sentinel.cpp:302)"),
         Z.E("spell 26565 by 15264", "wire", after="kd", before="ke", mn=1, any_=["start 26565 by 15264"],
             quote="TR-M2: and Heal Brethren 26565 (mob_anubisath_sentinel.cpp:303)"),
         Z.E("aura+ 15264 %d" % PAIR_AURAS[0], "wire", after="kd", within=10, mn=3, per_unit=True, any_=["aura+ 15264 %d" % i for i in PAIR_AURAS[1:]],
             quote="TR-M2: each of the three living Sentinels gets the dead one's ability aura (the old b294p3's per-unit 3; mob_anubisath_sentinel.cpp:290-313)"),
         Z.E("shares his powers", "chat", after="kd", before="ke", mn=1,
             quote="TR-M2: the transfer emote when a buddy lives (text -1388101, mob_anubisath_sentinel.cpp:312)")]
    fight = Z.Step("Fight", "A Sentinel dies: its ability and heal go to a buddy", a, c)
    card("aq-sentinel-transfer", "_trash", "Temple of Ahn'Qiraj: a dying Sentinel transfers its ability and heals its buddies", Z.finish(st, [fight]), 120,
         ["SHEET row TR-M2. One is a god; `.die` on the selected Sentinel kills it. UNVERIFIED: that 4 buddies stand within the Sentinel's call range at guid 87564 (b294p3 uses it); the transfer is read as spells by 15264 on the trace."])


def card_sentinel_chunk():
    """TR-M9: a dying Anubisath Sentinel leaves an Obsidian chunk, the small 181068 (10 in 11) or the large 181069 (1 in 11), at its spot
    (instance_temple_of_ahnqiraj.cpp:290-298; rows: gameobject spawn at death, weights 91/9). One kill proves that a chunk of either size stands; the
    weights are statistics and are not judged."""
    name, ent, guid = "Anubisath Sentinel", 15264, 87564
    st = setup("Setup: a new instance at a Sentinel, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(3), Z.MELEE_OFF, Z.pick(name, every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Sentinel dies"), Z.w(3), Z.mark("gn"),
         Z.say(".gobject near 25", "FALLBACK, a GM read: the objects within 25 yd after the death"), Z.w(2.5), Z.mark("ge")]
    c = [Z.prem_att(ent),
         Z.E("Entry 181068", "chat", after="gn", before="ge", mn=1, any_=["Entry 181069"],
             quote="TR-M9: an Obsidian chunk, the small 181068 or the large 181069, stands near the dead Sentinel (instance_temple_of_ahnqiraj.cpp:297; the `.gobject near` reply is read as an `Entry <id>` line, the form the Ashenvale cards use)")]
    fight = Z.Step("Fight", "A Sentinel dies: an Obsidian chunk is left", a, c)
    card("aq-sentinel-chunk", "_trash", "Temple of Ahn'Qiraj: a dying Sentinel leaves an Obsidian chunk", Z.finish(st, [fight]), 100,
         ["SHEET row TR-M9. One is a god; `.die` on the selected Sentinel kills it. UNVERIFIED: that `.gobject near` lists the chunk by `Entry <id>` on both worlds (the chunk is a spawned object with a respawn time of -1 on the C++ world); the first run is the probe."])


_UNIT_AFTER_RESPAWN = "if not UnitExists('target') then return 'unit none' end return 'unit ' .. (UnitIsDead('target') and 'dead' or 'alive') .. ' ' .. UnitHealth('target')"


def card_trash_gone_skeram():
    """TR-E1 (probe): with Skeram DONE a Sentinel that respawns is removed (OnCreatureRespawn, instance_temple_of_ahnqiraj.cpp:235-239; rows 712 / 720-721). One kills Skeram
    (slot 0 = DONE), kills a Sentinel, `.respawn`s the area and no Sentinel shows up again. UNVERIFIED: that `.respawn` runs the instance's respawn hook (the probe)."""
    sk, sent = ("The Prophet Skeram", SKERAM_E, SKERAM_GUID), ("Anubisath Sentinel", 15264, 87564)
    st = setup("Setup: a new instance at Skeram's spot, selected", sk[0], sk[2])
    a = Z.pull_boss(sk[1], sk[0], sk[2]) + [Z.w(2), Z.MELEE_OFF, Z.mark("kk0"), Z.say(".die", "FALLBACK: Skeram dies (slot 0 = DONE)"), Z.w(4),
         Z.say(".debug instancedata 0", "FALLBACK, a GM read: the Skeram slot is DONE"), Z.w(1.5), Z.mark("sd0")]
    a += Z.pull_boss(sent[1], sent[0], sent[2], pw="pw2", mk="a2") + [Z.w(2), Z.MELEE_OFF, Z.pick(sent[0], every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Sentinel dies"), Z.w(3), Z.mark("rs1"),
         Z.say(".respawn", "FALLBACK, a GM respawn: the creatures near One come back, the module removes the Sentinel again"), Z.w(6), Z.mark("rd1"), Z.say(".npc info", "FALLBACK, a GM read: the server's selected creature after the respawn: its entry, or the error that the selection is gone (removed)"), Z.w(1.5), Z.mark("re1")]
    c = [Z.E("Instance data 0 = 3", "chat", after="kk0", before="sd0", mn=1, premise=True,
             quote="TR-E1 premise: Skeram's slot is DONE (3) before the respawn; otherwise cannot judge"),
         Z.F("Entry: 15264.", "chat", after="rd1", before="re1",
             quote="TR-E1: with Skeram DONE the respawned Sentinel is removed (instance_temple_of_ahnqiraj.cpp:235-239; rows 712 / 720-721): `.npc info` on the server's selection, the killed Sentinel, finds no creature any more (its reply is the 'select a creature' error, never an `Entry: 15264.` line); the control aq-trash-back-control gets that line")]
    fight = Z.Step("Fight", "Skeram dies, a Sentinel dies and respawns: it is removed", a, c)
    card("aq-trash-gone-skeram", "_trash", "Temple of Ahn'Qiraj: with Skeram done a respawning Sentinel is removed", Z.finish(st, [fight]), 150,
         ["SHEET row TR-E1 (probe). One is a god; `.die` kills the selected boss. UNVERIFIED: that `.respawn` runs the instance's respawn hook and that `seen 15264 hp` appears only for a Sentinel that stands (the first run is the probe)."])


def card_trash_back_control():
    """TR-E1 control: the same Sentinel kill and `.respawn` with Skeram NOT done: the Sentinel comes back (a full-health `seen 15264 hp` line). Without it the
    forbid of aq-trash-gone-skeram could be green because `.respawn` revives nothing at all."""
    sent = ("Anubisath Sentinel", 15264, 87564)
    st = setup("Setup: a new instance at a Sentinel, selected", sent[0], sent[2])
    a = Z.pull_boss(sent[1], sent[0], sent[2]) + [Z.w(2), Z.MELEE_OFF, Z.pick(sent[0], every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Sentinel dies"), Z.w(3), Z.mark("rs1"),
         Z.say(".respawn", "FALLBACK, a GM respawn: the creatures near One come back"), Z.w(6), Z.mark("rd1"), Z.say(".npc info", "FALLBACK, a GM read: the server's selected creature after the respawn: its entry, or the error that the selection is gone (removed)"), Z.w(1.5), Z.mark("re1")]
    c = [Z.prem_att(sent[1]),
         Z.E("Entry: 15264.", "chat", after="rd1", within=4, mn=1,
             quote="TR-E1 control: with Skeram NOT done `.respawn` on the selected corpse brings the Sentinel back alive (Commands.cpp:5010-5023), so the clause of aq-trash-gone-skeram can tell removed from not respawned")]
    fight = Z.Step("Fight", "A Sentinel dies and respawns: it comes back", a, c)
    card("aq-trash-back-control", "_trash", "Temple of Ahn'Qiraj: control, a respawning Sentinel comes back while Skeram lives", Z.finish(st, [fight]), 100,
         ["SHEET row TR-E1 (control of aq-trash-gone-skeram). One is a god; `.die` kills the selected Sentinel; `.respawn` brings it back."])


def card_trash_gone_sartura():
    """TR-E1, Sartura branch: with Sartura DONE (slot 1) a Vekniss Guardian that respawns is removed (OnCreatureRespawn, instance_temple_of_ahnqiraj.cpp:240-246).
    The twin of aq-trash-gone-skeram; its control aq-trash-back-guardian is the same kill and `.respawn` with Sartura alive."""
    bs, tr = ("Battleguard Sartura", 15516, 87648), ("Vekniss Guardian", 15233, 87618)
    st = setup("Setup: a new instance at Sartura, selected", bs[0], bs[2])
    a = Z.pull_boss(bs[1], bs[0], bs[2]) + [Z.w(2), Z.MELEE_OFF, Z.mark("kk0"), Z.say(".die", "FALLBACK: Sartura dies (slot 1 = DONE)"), Z.w(4),
         Z.say(".debug instancedata 1", "FALLBACK, a GM read: the Sartura slot is DONE"), Z.w(1.5), Z.mark("sd0")]
    a += Z.pull_boss(tr[1], tr[0], tr[2], pw="pw2", mk="a2") + [Z.w(2), Z.MELEE_OFF, Z.pick(tr[0], every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Guardian dies"), Z.w(3), Z.mark("rs1"),
         Z.say(".respawn", "FALLBACK, a GM respawn of the selected corpse: the module removes the Guardian again"), Z.w(6), Z.mark("rd1"), Z.say(".npc info", "FALLBACK, a GM read: the server's selected creature after the respawn: its entry, or the error that the selection is gone (removed)"), Z.w(1.5), Z.mark("re1")]
    c = [Z.E("Instance data 1 = 3", "chat", after="kk0", before="sd0", mn=1, premise=True,
             quote="TR-E1 premise: Sartura's slot is DONE (3) before the respawn; otherwise cannot judge"),
         Z.F("Entry: 15233.", "chat", after="rd1", before="re1",
             quote="TR-E1: with Sartura DONE the respawned Vekniss Guardian is removed (instance_temple_of_ahnqiraj.cpp:240-246; rows 712 / 720-721): `.npc info` on the server's selection finds no creature any more; the control aq-trash-back-guardian gets the `Entry: 15233.` line")]
    fight = Z.Step("Fight", "Sartura dies, a Guardian dies and respawns: it is removed", a, c)
    card("aq-trash-gone-sartura", "_trash", "Temple of Ahn'Qiraj: with Sartura done a respawning Vekniss Guardian is removed", Z.finish(st, [fight]), 150,
         ["SHEET row TR-E1 (Sartura branch). One is a god; `.die` kills the selected boss. UNVERIFIED: that guid 87618's pack engages One while Sartura's slot is DONE."])


def card_trash_back_guardian():
    """TR-E1, control of the Sartura branch: the same Guardian kill and `.respawn` with Sartura alive: the Guardian comes back alive."""
    tr = ("Vekniss Guardian", 15233, 87618)
    st = setup("Setup: a new instance at a Vekniss Guardian, selected", tr[0], tr[2])
    a = Z.pull_boss(tr[1], tr[0], tr[2]) + [Z.w(2), Z.MELEE_OFF, Z.pick(tr[0], every=0.5, mx=12), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Guardian dies"), Z.w(3), Z.mark("rs1"),
         Z.say(".respawn", "FALLBACK, a GM respawn of the selected corpse"), Z.w(6), Z.mark("rd1"), Z.say(".npc info", "FALLBACK, a GM read: the server's selected creature after the respawn: its entry, or the error that the selection is gone (removed)"), Z.w(1.5), Z.mark("re1")]
    c = [Z.prem_att(tr[1]),
         Z.E("Entry: 15233.", "chat", after="rd1", within=4, mn=1,
             quote="TR-E1 control: with Sartura NOT done `.respawn` on the selected corpse brings the Guardian back alive (Commands.cpp:5010-5023), so aq-trash-gone-sartura can tell removed from not respawned")]
    fight = Z.Step("Fight", "A Guardian dies and respawns: it comes back", a, c)
    card("aq-trash-back-guardian", "_trash", "Temple of Ahn'Qiraj: control, a respawning Vekniss Guardian comes back while Sartura lives", Z.finish(st, [fight]), 100,
         ["SHEET row TR-E1 (control of aq-trash-gone-sartura). One is a god; `.die` kills the selected Guardian; `.respawn` brings it back."])


def card_guardian_charge():
    """TR-M10 / TR-M11 / TR-M3: the Vekniss Guardian pack (guid 87618's six, one pull). C++ mob_vekniss_guardianAI (boss_sartura.cpp:435-595) against the rows (15233):
    MoveInLineOfSight pulls the whole pack from 50 yd (rows event 1523330); DamageTaken tests GetHealthPercent() < 25 BEFORE the hit, so the hit that crosses 25 % calls
    nobody and the next hit does (rows: EVENT_T_DAMAGE_TAKEN with condition 531144); every other living guardian within 45 yd in sight gets ImpaleAssist: its run speed
    x2.5 (a speed line on the rows' wire only: the C++ sets it through the silent forced call, SetSpeedRateReal, so no `spd` line is a clause), a run to the hurt one (`move 15233 run to`), Impale 26025 at the arrival;
    the frenzy 8599 at < 30 %. Hits (spell form, GM) are HEALTH-DRIVEN: 6000 at a time while the guardian is at 25 % or more (the last of them crosses 30 % for the Frenzy and then 25 %: the crossing hit), then 500 (the call). Fixed hits of 30000 and 20000 were not used: Smite 585 is a holy spell and this creature resists it in steps (q1032 runs 2026-12-21: -7500 and -5000 for 30000 and 20000, -15000/-7500 in another; green on 12-19 was a lucky roll), so a fixed hit may never get it under 30 %; the hitting stops at the crossing so the card does not overshoot."""
    name, ent, guid = "Vekniss Guardian", 15233, 87618
    st = setup("Setup: a new instance at a Vekniss Guardian, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(2), Z.pick(name, every=0.5, mx=16)] + Z.stop_melee() + [Z.mark("g0"),
         Z.until("if UnitName('target') ~= 'Vekniss Guardian' then TargetByName('Vekniss Guardian', true) return false end "
                 "local h = UnitHealth('target') / UnitHealthMax('target') if h < 0.25 then return true end SendChatMessage('.damage 6000 1 585', 'SAY') return false", every=2, mx=14),
         Z.mark("g1"),
         Z.say(Z.GM_HIT % 500, "FALLBACK: a GM hit of 500: the first hit taken while under 25 %"), Z.w(1), Z.mark("g2"), Z.w(8), Z.mark("ge")]
    c = [Z.prem_att(ent),
         Z.E("attack start by 15233", "wire", after="a", before="g0", mn=6,
             quote="TR-M3: the whole pack of six is pulled at once from 50 yd (MoveInLineOfSight, boss_sartura.cpp:466-474; rows event 1523330)"),
         Z.F("start 26025 by 15233", "wire", after="g0", before="g1",
             quote="TR-M10: the hit that crosses 25 % calls nobody (DamageTaken tests the health before the hit, boss_sartura.cpp:507; rows EVENT_T_DAMAGE_TAKEN with condition 531147): no Impale before the next hit"),
         Z.E("start 8599 by 15233", "wire", after="g0", before="g1", mn=1,
             quote="TR-M10: the Frenzy 8599 under 30 % (boss_sartura.cpp:559-566; rows event 1523302)"),
         Z.E("move 15233 walk to", "wire", after="g1", within=2, mn=5,
             quote="TR-M10: the five WALK to the hurt guardian within 2 s of the hit (ImpaleAssist raises the run rate silently, then MovePoint walks, boss_sartura.cpp:490-495; rows 5310041 a MOVE_TO without the run flag; the player sees a walk on both worlds, q1076 w2)"),
         Z.E("sound object 3330 at 15233", "wire", after="g1", within=2, mn=5,
             quote="TR-M10: the charge sound 3330 once for each of the five (boss_sartura.cpp:493; rows 5310041)"),
         Z.E("start 26025 by 15233", "wire", after="g1", before="ge", mn=5,
             quote="TR-M10: each arrival casts Impale 26025 on itself (MovementInform, boss_sartura.cpp:497-505; rows event 1523333)"),
         Z.E("emits a strange noise", "chat", after="a", before="ge", mn=1,
             quote="TR-M11: the Guardian's emote 10755 \"emits a strange noise\" 2.5 s after the aggro of one of the eight listed guardians (boss_sartura.cpp:427, :433 aEmoteGUIDs, :459-470; guid 87618 is in the list; rows 5310040)")]
    fight = Z.Step("Fight", "The pack pulls at once; the crossing hit calls nobody; the next hit makes the five walk to it and Impale", a, c)
    card("aq-guardian-charge", "_trash", "Temple of Ahn'Qiraj: a hurt Vekniss Guardian calls the others, they walk to it and Impale", Z.finish(st, [fight]), 150,
         ["SHEET rows TR-M3, TR-M10, TR-M11. One is a god; GM hits (the spell form) take the guardian under 25 % in 6000 steps, health-driven (585 is resisted in steps by this creature: a fixed 30000/20000 landed as 7500/5000 on 2026-12-21), the last step is the crossing hit, then 500 (the call). Needs the six guardians of guid 87618's pack alive at the pull."])


def card_twins_shared_health():
    """TE-M1: the Twins share one health pool (boss_twinemperors.cpp:282, :349): Vek'lor is hit below 60 %, then below 30 %; after each the two health
    percents are read by name and may differ by at most 3 points."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    other = Z.esc("Emperor Vek'nilash")
    # the read comes right after the push (the Twins heal each other to full with Heal Brother within seconds, q490), and only counts while Vek'lor is still below the threshold
    rd = lambda tag, th: ("local a = trtpct('%s') local b = trtpct('%s') if not a or not b then return 'twins %s unread' end "
                          "return 'twins %s ' .. ((math.abs(a - b) <= 3 and a < %d) and 'ok' or 'bad') .. ' a=' .. string.format('%%.1f', a) .. ' b=' .. string.format('%%.1f', b)"
                          % (Z.esc(name), other, tag, tag, th))
    a = (Z.pull_boss(ent, name, guid) + [Z.w(3)] + Z.push_to(name, 60, mk="p1", pre="p10", flat=True, dmg=300000) + [Z.mark("r1"),
          Z.lua(rd("one", 60), "the two health percents right after the first push, only Vek'lor was hit (the flat GM hit: the spell form runs the AI's DamageTaken twice, the Twins' mirror then doubles on the C++ world, q490)"), Z.w(1)]
         + Z.push_to(name, 30, mk="p2", pre="p20", flat=True, dmg=300000) + [Z.mark("r2"), Z.lua(rd("two", 30), "the two health percents right after the second push"), Z.w(1), Z.mark("fin")])
    c = [Z.prem_att(ent),
         Z.E("twins one ok", "lua", after="r1", within=6, mn=1, quote="TE-M1: below 60 % both Twins show the same health within 3 points (boss_twinemperors.cpp:282, :349)"),
         Z.E("twins two ok", "lua", after="r2", within=6, mn=1, quote="TE-M1: below 30 % both Twins show the same health within 3 points")]
    fight = Z.Step("Fight", "Vek'lor is hit down: Vek'nilash's health follows", a, c)
    card("aq-twins-shared-health", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors share one health pool", Z.finish(st, [fight]), 200,
         ["SHEET row TE-M1. One is a god; GM hits (the spell form) take Vek'lor down. UNVERIFIED: that trtpct can select Vek'nilash by name from One's spot while the Twins fight (they stand together); both deaths together (TE-M8) are another card."])


PAIR_AURAS = [2147, 9347, 2148, 13022, 19595, 25777, 2834, 21737, 812]


def card_sentinel_pair():
    """TR-M1: the Sentinels of a pack each get one of nine abilities at the pull, no two alike (mob_anubisath_sentinel.cpp:70-160); the one
    with Knock Away buff 21737 casts Knock Away 25778 every 13 s (:316-324)."""
    name, ent, guid = "Anubisath Sentinel", 15264, 87564
    st = setup("Setup: a new instance at a Sentinel, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(1), Z.mark("a1"), Z.w(31), Z.mark("a2")]
    # the wipe (the old b294p3): out of the instance with GM on for 30 s, longer than the evade, so the draw resets; then the second pull
    a += Z.stop_melee() + [Z.say(".gm on", "FALLBACK: One out of the fight, the Sentinels evade"), Z.w(1), Z.mark("wipe"),
                           Z.say(".go xyz -8290 1950 123.5 1", "FALLBACK: One to Silithus, the Sentinels evade and the draw resets"), Z.w(30)]
    a += Z.pull_boss(ent, name, guid, pw="pw2", mk="b") + [Z.w(12), Z.mark("b2")]
    ab = ["aura+ 15264 %d" % i for i in PAIR_AURAS]
    c = [Z.prem_att(ent),
         Z.E(ab[0], "wire", after="pw", within=12, mn=4, per_unit=True, any_=ab[1:],
             quote="TR-M1: four Sentinels each get an ability aura from the nine at the pull (mob_anubisath_sentinel.cpp:70-160)")]
    for t in ab:
        c.append(Z.E(t, "wire", after="pw", within=12, mn=0, mx=1, per_unit=True,
                     quote="TR-M1: no two Sentinels of a pack share an ability (%s at most once per Sentinel)" % t))
    c.append(Z.E(ab[0], "wire", after="pw2", within=12, mn=4, per_unit=True, any_=ab[1:],
                 quote="TR-M1 after a wipe: the re-pull deals four Sentinels an ability each again (the draw resets on evade; the old b294p3's second pull)"))
    for t in ab:
        c.append(Z.E(t, "wire", after="pw2", within=12, mn=0, mx=1, per_unit=True,
                     quote="TR-M1 after a wipe: no two Sentinels share an ability (%s at most once per Sentinel)" % t))
    fight = Z.Step("Fight", "A Sentinel pack is pulled: the nine abilities are dealt out, four each, none shared", a, c)
    card("aq-sentinel-pair", "_trash", "Temple of Ahn'Qiraj: the Sentinel pack's dealt abilities", Z.finish(st, [fight]), 60,
         ["SHEET row TR-M1. One is a god and holds melee on the selected Sentinel at guid 87564 (the b294p3 pack of four). Knock Away 25778 every 13 s is not judged here (q818: the buff 21737 is a random draw, absent on w1): the card aq-sentinel-knockaway forces the draw and reads it."])


def card_mindslayer_death():
    """TR-U1: a Qiraji Mindslayer casts Mana Burn 26049 on the closest player only when it dies, never alive (temple_of_ahnqiraj_mindslayer.cpp:28-52)."""
    name, ent, guid = "Qiraji Mindslayer", 15246, 93766
    st = setup("Setup: a new instance at a Mindslayer, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(3), Z.MELEE_OFF, Z.pick(name, every=0.5, mx=12), Z.w(14), Z.mark("kd"),
         Z.say(".die", "FALLBACK: the selected Mindslayer dies"), Z.w(5), Z.mark("ke")]
    c = [Z.prem_att(ent),
         Z.F("26049 by 15246", "wire", after="pw", before="kd", any_=["26049 by 15246"],
             quote="TR-U1: no Mana Burn 26049 while the Mindslayer lives"),
         Z.E("spell 26049 by 15246", "wire", after="kd", before="ke", mn=1, any_=["start 26049 by 15246"],
             quote="TR-U1: on death Mana Burn 26049 on the closest player (temple_of_ahnqiraj_mindslayer.cpp:51)")]
    fight = Z.Step("Fight", "A Mindslayer lives 14 s, then dies: Mana Burn only at death", a, c)
    card("aq-mindslayer-death", "_trash", "Temple of Ahn'Qiraj: a dying Qiraji Mindslayer's Mana Burn", Z.finish(st, [fight]), 60,
         ["SHEET row TR-U1. One is a god; `.die` on the selected Mindslayer kills it. The old a29w2 also read Mind Flay and Mind Blast on the one player there; the first casts are in aq-mindslayer-timers. With one player random and top-aggro target are the same, so the Flay-random vs Blast-victim split is not separated here."])


def card_phase(cid, group, name, ent, guid, pct, row, sp_id, cite, emote, text_quote, after_forbids=None):
    """A health-percent gate: the boss is hit below `pct` by GM hits (the spell form, push_to), the gate's spell is read, and the emote."""
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(2)] + Z.push_to(name, pct, mk="g", pre="g0") + [Z.w(3), Z.mark("ge")]
    if after_forbids:
        a += [Z.w(30)] + Z.gps_probe("h30") + [Z.w(18), Z.mark("h50")]
    c = [Z.prem_att(ent)]
    for kind, txt, log, quote in (after_forbids or []):
        c.append((Z.E if kind == "alive" else Z.F)(txt, log, after="h30", before="h50", **({"mn": 1, "premise": True} if kind == "alive" else {}), quote=quote))
    if sp_id:
        txt, alt = sp(sp_id, ent)
        c.append(Z.E(txt, "wire", after="g0", before="ge", mn=1, any_=alt,
                     quote="%s %s: the spell %d at %s%% (%s)" % (row, name, sp_id, pct, cite)))
    if emote:
        c.append(Z.E(emote, "chat", after="g0", before="ge", mn=1, quote="%s %s" % (row, text_quote)))
    fight = Z.Step("Fight", "%s is hit below %s %%: the gate fires" % (name, pct), a, c)
    card(cid, group, "Temple of Ahn'Qiraj: %s below %s %%" % (name, pct), Z.finish(st, [fight]), 150,
         ["SHEET row %s. The boss is hit down by GM spell-form hits; One is a god. UNVERIFIED: the emote line is read from the chat log by its text in the old card (a wire-less read)." % row])


def card_fankriss_worms():
    name, ent, guid, hold = "Fankriss the Unyielding", 15510, 87911, 75
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    txt, alt = sp(26662, 15630)
    c = [Z.prem_att(ent),
         Z.F("seen 15630 hp", "wire", after="pw", within=19, quote="FK-M4 no Spawn of Fankriss before 20 s (the first wave at 20..30 s; the old b294p6's early-worm forbid)"),
         Z.F("26662", "wire", after="pw", within=34, quote="FK-M5 no worm Berserk 26662 in the first 34 s (the first worm spawns at 20 s and enrages 15 s later; the old b294p6)"),
         Z.E("seen 15630 hp", "wire", after="pw", within=75, mn=2, per_unit=True, quote="FK-M4 at least two worms by 75 s (the later waves; the old b294p6)"),
         Z.W(tl, "seen 15630 hp", 19, 31, "FK-M4 the first Spawn of Fankriss comes 20..30 s after the pull (Reset, boss_fankriss.cpp:174; the 18..23 s is the LATER waves, :425; q155 w2: 29.5 s)"),
         Z.E(txt, "wire", anchor="seen 15630 hp", anchor_log="wire", plus=14, within=3, mn=1, any_=alt,
             quote="FK-M5 the first worm of a wave enrages with Berserk 26662 15 s after it spawns (boss_fankriss.cpp:418)")]
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Fankriss fights One: the first wave of Spawn of Fankriss and its berserk", a, c)
    card("aq-fankriss-worms", "Fankriss", "Temple of Ahn'Qiraj: Fankriss's first worm wave", Z.finish(st, [fight]), hold + 75,
         ["SHEET rows FK-M4, FK-M5 (the first spawn at 20..30 s and the first worm's berserk; later waves are 1..3 worms with 18..37 s gaps and enrage timers 15/20/25 s by index).",
          "UNVERIFIED: the first worm of the first wave is the one anchored on (a wave of 2..3 spawns the later worms 4..8 s after it); the anchor takes the first `seen 15630`."])


def card_fankriss_webs():
    name, ent, guid, hold = "Fankriss the Unyielding", 15510, 87911, 105
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    allw = [sp(w, ent)[0] for w in (720, 731, 1121)]    # the `start` lines only: a `spell` line of the same cast would count it twice (q322: 6)
    c = [Z.prem_att(ent), Z.F(allw[0], "wire", after="pw", within=9, any_=allw[1:],
                              quote="FK-M2 no web (720, 731 or 1121) in the first 9 s after the pull: the first is at 10..26 s (boss_fankriss.cpp:259; the old b294p6's early-web forbid)")]
    for w in (720, 731, 1121):
        t, alt = sp(w, ent)
        c.append(Z.E(t, "wire", after="pw", within=60, mn=1, any_=alt,
                     quote="FK-M2 the web %d is cast once in the first round (the three are shuffled over the windows 10..26, 23..36 and 33..53 s after the pull: Reset adds 8 s, boss_fankriss.cpp:184, :259-261)" % w))
        c.append(Z.E(t, "wire", after="pw", within=102, mn=2, any_=alt,
                     quote="FK-M3 the web %d is cast again in the second round (the rotation timer is 45 s + 8 s, :262, :332-335; the second windows are about 55..98 s after the pull)" % w))
    c.append(Z.E(allw[0], "wire", after="pw", within=52, mn=1, mx=3, any_=allw[1:],
                 quote="FK-M3 not more than three webs in the first 53 s (one per spell; the rotation re-arms them only after 45 s + 8 s, :262, :332)"))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Fankriss fights One for two web rounds", a, c)
    card("aq-fankriss-webs", "Fankriss", "Temple of Ahn'Qiraj: Fankriss's web rounds", Z.finish(st, [fight]), hold + 75,
         ["SHEET rows FK-M2 and FK-M3 (replace the flat b294p6 and b294pc6). Each of the three webs 720, 731, 1121 comes once in the first 60 s and a second time by 102 s; at most three in the first 52 s.",
          "UNVERIFIED: that One survives and stays the victim for 105 s (a god, the keep hold); that the second round starts at about 53 s (the reinit needs all three webs cast, so a late web 3 moves it); the window is 102 s."])


def card_fankriss_hatchlings():
    name, ent, guid, hold = "Fankriss the Unyielding", 15510, 87911, 45
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent),
         Z.E("seen 15962 hp", "wire", after="pw", within=hold, mn=1, premise=True,
             quote="FK-M6 premise: the first web ported a player and the Vekniss Hatchlings were summoned"),
         Z.E("seen 15962 hp", "wire", after="pw", within=hold, mn=6, per_unit=True,
             quote="FK-M6 a web's batch of at least six Vekniss Hatchlings is seen (the old b294p6's count of six)"),
         Z.F(Z.att(15962), "wire", anchor="seen 15962 hp", anchor_log="wire", plus=0, within=2.0,
             quote="FK-M6 a hatchling is held and starts no attack in the first 2 s after it appears (HATCHLINGS_ATTACK_DELAY 2500, temple_of_ahnqiraj_hatchling.cpp:43-79)"),
         Z.E(Z.att(15962), "wire", anchor="seen 15962 hp", anchor_log="wire", plus=2.0, within=2.0, mn=1,
             quote="FK-M6 then the hatchlings go for the nearest player: the first attack start is 2.5 s after they appear (:76-91)")]
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Fankriss ports One into a web: the hatchlings' 2.5 s hold, then their attack", a, c)
    card("aq-fankriss-hatchlings", "Fankriss", "Temple of Ahn'Qiraj: Fankriss's hatchlings", Z.finish(st, [fight]), hold + 60,
         ["SHEET row FK-M6. One is a player (no hit on the hatchlings), so the hold ends by its timer only, never by AttackedBy.",
          "UNVERIFIED: `seen 15962 hp` is the first sighting of any hatchling of the first web (the batch appears in one tick); the first attack start may be a different hatchling than the one anchored on."])


def card_fankriss_hatchling_cap():
    name, ent, guid, hold = "Fankriss the Unyielding", 15510, 87911, 300
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    hn = "Vekniss Hatchling"
    a += [Z.w(85), 
          Z.mark("dl"),
          Z.lua("TRTM = 0 return 'sweep armed'", "the miss counter of the removal"),
          Z.until("local n = UnitName('target') if n == '%s' then TRTM = 0 SendChatMessage('.npc delete', 'SAY') return false end TRTM = (TRTM or 0) + 1 TargetByName('%s', true) return TRTM >= 3" % (hn, hn),
                  every=0.6, mx=70,
                  c="FALLBACK, a GM removal: `.npc delete` only while the selection IS a hatchling (the name is read a frame after TargetByName, so each pass reads the pick of the pass before); three passes with no hatchling selected end it (q941: a delete on a stale selection removed Fankriss himself). Every hatchling goes with no death, the way an out-of-combat despawn takes them, so the cap of 20 stays full on a counter that only a death or a recount frees"),
          Z.pick(name, every=0.5, mx=16), Z.w(1), Z.mark("dd")]
    c = [Z.prem_att(ent),
         Z.E("seen 15962 hp", "wire", after="pw", within=85, mn=10, per_unit=True, premise=True,
             quote="FK-M6b premise: the webs summoned hatchlings, the cap of 20 is near full"),
         Z.E("seen 15962 hp", "wire", after="dd", within=150, mn=2, per_unit=True,
             quote="FK-M6b after the hatchlings are gone a web still summons new ones (boss_fankriss.cpp RecountHatchlings: the cap of 20 counts live hatchlings only; a batch that despawns with no death must not stay counted)")]
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Fankriss fights One: his hatchlings are removed and new ones keep coming", a, c)
    card("aq-fankriss-hatchling-cap", "Fankriss", "Temple of Ahn'Qiraj: Fankriss's hatchling cap counts only live hatchlings", Z.finish(st, [fight]), hold + 75,
         ["SHEET row FK-M6b. With ALWAYS_HATCHLINGS_IN_3_LOCATIONS each web summons at the three spots; the old counter only fell on a hatchling's death, so a batch that despawned out of combat (TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, no hook) stayed counted and the cap of 20 was reached for good.",
          "q938: with One a god at the boss all 20 hatchlings stay in combat on him, so none ever despawns; the card removes them itself with `.npc delete` 85 s after the pull (AddObjectToRemoveList, no death) and expects new hatchlings from later webs.",
          "UNVERIFIED: that `.npc delete` on a summoned hatchling takes the same road as the out-of-combat despawn (no SummonedCreatureJustDied); that 'Vekniss Hatchling' is the exact name; that a web goes out within 150 s of the removal (the webs repeat every 45 s or less). The old w2 build should read red here, the rebuilt one green; the rows world has no counter and should be green on both."])


def card_trio_yauj_tongues():
    name, ent, guid = "Lord Kri", 15511, 87602
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(6), Z.MELEE_OFF, Z.pick("Princess Yauj", every=0.5, mx=16), Z.mark("ct"),
         Z.say(".cast 1714 triggered", "FALLBACK, a GM cast: Curse of Tongues 1714 (a casting-speed slow) on the selected Yauj"), Z.w(1.5),
         Z.say(".cast 1714 triggered", "FALLBACK, a GM cast again: the curse is resistable, one of four lands"), Z.w(1.5),
         Z.say(".cast 1714 triggered", "FALLBACK, a GM cast again"), Z.w(1.5),
         Z.say(".cast 1714 triggered", "FALLBACK, a GM cast again"), Z.w(3), Z.mark("ce")] + Z.rehold(name)
    c = [Z.prem_att(ent),
         Z.E("aura_add by 0 on 15543 1714", "trace", after="ct", before="ce", mn=1,
             quote="BT-M6 the aura 1714 comes on Yauj (the cast landed on her, not on Kri: q265 hit Kri because her name is Princess Yauj)"),
         Z.E("aura_remove by 0 on 15543 1714", "trace", after="ct", before="ce", mn=1, any_=["aura_remove by 15543 on 15543 1714"],
             quote="BT-M6 Yauj sheds it at once: the aura goes off again within the 4 s (boss_bug_trio.cpp:297-302)")]
    fight = Z.Step("Fight", "Curse of Tongues is cast on Yauj: she sheds it", a, c)
    card("aq-bugtrio-yauj-tongues", "Bug-Trio", "Temple of Ahn'Qiraj: Yauj sheds Curse of Tongues", Z.finish(st, [fight]), 120,
         ["SHEET row BT-M6. One is a god; Kri is pulled and Yauj joins at once.",
          "The curse is resistable (q726 w1 resisted the one cast), so it is cast four times 1.5 s apart. UNVERIFIED: the aura_remove line's caster column (0 or Yauj herself; q265 gave only the aura_add shape: caster entry, guid, target entry, guid, spell); the first lab run is the probe. Also that `.cast 1714 triggered` takes the selection as its target."])


def card_viscidus_freeze():
    """VI-M3: the frost hits 100 / 150 / 200 give Slowed, Slowed More and the freeze with their emotes (boss_viscidus.cpp:302-358); the thaw
    (no physical hit) puts the count back to zero. The frost is Frostbolt 116 cast triggered by One at 20 a second (b294p7)."""
    st = setup("Setup: a new instance at Viscidus, selected", "Viscidus", 87938)
    burst = Z.lua("for i = 1, 20 do SendChatMessage('.cast 116 triggered', 'SAY') end return 'burst 116'",
                  "FALLBACK, a GM cast: twenty triggered Frostbolts 116 on the selected Viscidus (one frost hit each, a few miss)")
    a = Z.pull_boss(15299, "Viscidus", 87938) + [Z.w(2), Z.mark("v0")]
    for _ in range(16):
        a += [burst, Z.w(1)]
    a += [Z.mark("v1"), Z.w(2), Z.w(40), Z.mark("v2")]
    for _ in range(7):
        a += [burst, Z.w(1)]
    a += [Z.mark("v3"), Z.w(2)]
    c = [Z.prem_att(15299),
         Z.E("begins to slow!", "chat", after="v0", before="v1", mn=1, quote="VI-M3 the first frost emote at 100 hits (boss_viscidus.cpp:348-355)"),
         Z.E("is freezing up!", "chat", after="v0", before="v1", mn=1, quote="VI-M3 the second emote at 150 hits (boss_viscidus.cpp:340-347)"),
         Z.E("is frozen solid!", "chat", after="v0", before="v1", mn=1, quote="VI-M3 the third emote and the freeze at 200 hits (boss_viscidus.cpp:331-339)"),
         Z.F("is frozen solid!", "chat", after="v0", within=8, quote="VI-M3 no freeze before 8 s (200 hits at 20 a second need 10 s)"),
         Z.E("start 26034 by 15299", "wire", after="v0", before="v1", mn=1, any_=["spell 26034 by 15299"], quote="VI-M3 Slowed 26034 between hit 100 and 150"),
         Z.E("start 26036 by 15299", "wire", after="v0", before="v1", mn=1, any_=["spell 26036 by 15299"], quote="VI-M3 Slowed More 26036 between hit 150 and 200"),
         Z.E("start 25937 by 15299", "wire", after="v0", before="v1", mn=1, any_=["spell 25937 by 15299"], quote="VI-M3 Freeze 25937 at 200 hits"),
         Z.E("begins to slow!", "chat", after="v2", before="v3", mn=1, quote="VI-M3 after the thaw the count is zero again: the first emote at hit 100 again (boss_viscidus.cpp:331-336, count := 0)"),
         Z.F("is freezing up!", "chat", after="v2", before="v3", quote="VI-M3 after the thaw ~140 hits are not the second emote (the count restarted at zero, not at 200)")]
    fight = Z.Step("Fight", "Viscidus is frozen by frost hits, thaws, and the count starts from zero", a, c)
    card("aq-viscidus-freeze", "Viscidus", "Temple of Ahn'Qiraj: Viscidus's frost hits, freeze and thaw", Z.finish(st, [fight]), 120,
         ["SHEET row VI-M3 (frost hits 100 / 150 / 200: Slowed, Slowed More, Freeze, the emotes; the thaw resets the count). Layer 3: one fight; no physical hit, so he thaws by time.",
          "The hits are `.cast 116 triggered` from One's chat at 20 a second (b294p7's burst); a few miss, so the emotes read as windows, not counts. The globs, the shatter and the 1 % floor are other rows (VI-M5..M7)."])


def card_viscidus_globs():
    """VI-M5, VI-M6, VI-M7: after the freeze 150 physical hits shatter him (the emotes at 50 and 100, the Explode trigger 25938 at 150); a glob per full
    5 % of his health (15 or more, boss_viscidus.cpp:276-299); one glob is killed (Shrinks 27934: his health comes back 5 % smaller), the rest run to the
    centre and Rejoin (25896), each makes him grow (25897, the wire's `scale` lines); with no glob left he is reset. Back on him, plain hits take him to
    1 %: a hit smaller than 1 % of his max never kills him (the clamp, :182-193). The frost is Frostbolt 116 and the physical hit Heroic Strike 78, both
    `.cast <id> triggered` from One's chat at 20 a second (the old b294p7). 27934 and 25897 are triggered casts with no spell visual: never on the wire, only
    their effects (the health 5 % below full, the `scale` lines)."""
    st = setup("Setup: a new instance at Viscidus, selected", "Viscidus", 87938)
    def burst(spid, kind):
        return Z.lua("for i = 1, 20 do SendChatMessage('.cast %d triggered', 'SAY') end return 'burst %d'" % (spid, spid),
                     "FALLBACK, a GM cast: twenty triggered %s %d on the selected Viscidus (one hit each, a few miss)" % (kind, spid))
    sel = "if UnitName('target') ~= 'Viscidus' then TargetByName('Viscidus', true) return false end return true"
    a = Z.pull_boss(15299, "Viscidus", 87938) + [Z.w(2), Z.mark("g0")]
    for _ in range(14):     # q331: 9 s only reached "begins to slow"; q330's freeze came after ~13 s of continuous frost
        a += [burst(116, "Frostbolt"), Z.w(1)]
    # q330: the freeze lasts ~15 s and only hits while he is frozen count; the strikes start AT the freeze emote, two bursts a second (~28 hits/s)
    a += [Z.wait_for("chat", "is frozen solid!", 12, after="g0", mk="g1", c="the freeze emote: the strikes start now")]
    a += [Z.mark("g2")]
    for _ in range(8):
        a += [burst(78, "Heroic Strike"), Z.w(0.5), burst(78, "Heroic Strike"), Z.w(0.5)]
    a += [Z.mark("g3"), Z.w(5),
          Z.until("if UnitName('target') ~= 'Glob of Viscidus' then TargetByName('Glob of Viscidus', true) return false end return true", every=1, mx=8, c="a glob is selected"),
          Z.mark("g4"), Z.say(".damage 99999", "FALLBACK: one glob dies (Shrinks 27934)"), Z.w(1), Z.mark("g5"), Z.w(25), Z.mark("g6"),
          Z.until(sel, every=1, mx=8, c="Viscidus is selected again"),
          Z.mark("g7"),
          # q333: the client's reading of him after the reset is stale on w1 (UnitHealth 0, UnitIsDead true while the server has him at 94 %), so the
          # floor is walked blind from the wire's numbers (his health after the globs is 1891727 +- a few on both worlds): 12 x 150000 leaves 4.6 %,
          # then 15000 a hit: five of them stand at 0.8 % (under 1 %), the sixth is the hit that meets the floor
          ] + [Z.say(".damage 150000", "FALLBACK: a plain hit of 150000 (12 of them: 94 % down to 4.6 %)") if k % 2 == 0 else Z.w(1) for k in range(24)] + [
          Z.mark("g7b")] + [x for _ in range(6) for x in (Z.say(".damage 15000", "FALLBACK: a plain hit of 15000, under 1 % of his max"), Z.w(1))] + [Z.w(3), Z.mark("g8")]
    c = [Z.prem_att(15299),
         Z.E("is frozen solid!", "chat", after="g0", before="g1", mn=1, premise=True, quote="Premise: the frost froze him; otherwise the shatter cannot be judged"),
         Z.E("begins to crack", "chat", after="g2", before="g3", mn=1, quote="VI-M5 the emote at 50 physical hits (boss_viscidus.cpp:304-312)"),
         Z.E("looks ready to shatter", "chat", after="g2", before="g3", mn=1, quote="VI-M5 the emote at 100 physical hits"),
         Z.E("start 25938 by 15299", "wire", after="g2", before="g4", mn=1, any_=["spell 25938 by 15299"], quote="VI-M5 Explode 25938 after 150 physical hits (boss_viscidus.cpp:276-299)"),
         Z.E("seen 15667", "wire", after="g2", before="g4", mn=15, quote="VI-M5 a glob per full 5 % of his health: at least 15 (his health is nearly full)"),
         Z.E("seen 15299 hp ", "wire", after="g4", before="g6", mn=1, quote="VI-M6 after the globs he is back in sight with his health"),
         Z.F("seen 15299 hp 1998600/1998600", "wire", after="g4", before="g6", quote="VI-M6 he does not come back with full health: the dead glob took 5 % for good (Shrinks 27934, :229-243)"),
         Z.E("start 25896 by 15667", "wire", after="g4", before="g6", mn=10, any_=["spell 25896 by 15667"], quote="VI-M6 the globs reach the centre and cast Rejoin 25896 (:244-262)"),
         Z.F("scale 15299 1.50 [", "wire", after="g4", before="g6", quote="VI-M6 he does not come back in his original size 1.50: the glob killed after the hide costs him 0.04 for good (Shrinks 27934; the old b294p11's size forbid; the wire's `scale` first-sight line)"),
         Z.E("scale 15299 ", "wire", after="g4", before="g6", mn=10, quote="VI-M6 he grows by 0.04 for every glob that rejoins (25897, the `scale` lines of the wire)"),
         Z.E("hp- 15299 ", "wire", after="g7", before="g8", mn=10,
             quote="VI-M7 the plain hits land on him (one `hp-` line each; at least 10 of the 18)"),
         Z.F("hp- 15299 0/1998600", "wire", after="g7b", before="g8",
             quote="VI-M7 a plain hit smaller than 1 % of his max never kills him: no `hp- 15299 0/` line (the clamp, boss_viscidus.cpp:182-193; the read is the wire's, the client's health of him is stale after the reset)")]
    c.append(Z.F("melee by 15299 on player", "wire", anchor="spell 25938 by 15299", anchor_log="wire", plus=0, within=12, quote="VI-M5/M6 (he is back in sight 13.7 s after the explosion on both worlds, q865/q866: the swing at +14 s is the return, not the hide) while he is exploded into globs he does not swing at One (the module hides him and takes him out of combat, boss_viscidus.cpp:276-299; the rows only hide him, script 5314003); One stands at his spot"))
    fight = Z.Step("Fight", "Viscidus frozen, shattered by physical hits, a glob killed, the rest rejoin, the floor at 1 %", a, c)
    # VI-M10 (boss_viscidus.cpp:435, rows 1529911-1529913 with EFLAG_TIMER_COUNT_COND): his Toxin, Poison Shock and Volley timers stand still outside his normal phase. The rows world's
    # server trace prints `held` when such a timer is held; the module world has no EventAI rows, so the step is expected to fail there (its C++ returns before the timers).
    held = Z.Step("Timers held", "the rows hold his three timers while he is frozen and shattered (the module's UpdateAI returns before them)", [Z.w(1)],
        [Z.E("eai by 15299 on 0 %d 0 held" % ev, "trace", after="g0", before="g7", mn=1,   # the core writes `held` once, when the hold starts (the freeze, ~4 s before g2): so from g0
             quote="VI-M10 the timer %d (%s) is held while he is not in his normal phase (boss_viscidus.cpp:435; EFLAG_TIMER_COUNT_COND). A Poison Shock timer standing at 0 for a refused cast writes no `held` line: rare, a red there is a rerun" % (ev, nm))
         for ev, nm in ((1529911, "Toxin"), (1529912, "Poison Shock"), (1529913, "Poison Bolt Volley"))]
        + [Z.E("eai by 15299 on 0 %d 0 released" % ev, "trace", after="g4", before="g8", mn=1,
               quote="VI-M10 the timer %d (%s) is released once he is back in his normal phase (the globs rejoined)" % (ev, nm))
           for ev, nm in ((1529911, "Toxin"), (1529913, "Poison Bolt Volley"))])
    card("aq-viscidus-globs", "Viscidus", "Temple of Ahn'Qiraj: Viscidus shatters into globs, the globs rejoin, the floor at 1 %", Z.finish(st, [fight, held]), 200,
         ["SHEET rows VI-M5, VI-M6, VI-M7 (replace the flat b294p7, b294pc7, b294pc11). One fight: freeze, 150 physical hits, a glob killed, rejoin, the 1 % floor.",
          "UNVERIFIED: that the 9 s of Heroic Strike bursts reach 150 hits on both worlds (the old card's note: a few miss); that the `.damage` of the 1 % floor test holds as in b294p7."])
    CARDS[-1].expect_fail = {"w2": ["Timers held"]}


def card_viscidus_toxin():
    """VI-M2: a Toxin trigger (26575) is summoned under a random player in sight every 30..40 s; the cloud 25989 follows 3 s later
    (boss_viscidus.cpp:454-479, rows:L535). One fights him with no hit (a god); the first Toxin is inside 46 s (the old a29w5's window)."""
    st = setup("Setup: a new instance at Viscidus, selected", "Viscidus", 87938)
    a = Z.pull_boss(15299, "Viscidus", 87938) + [Z.mark("to0"), Z.w(46)]
    c = [Z.prem_att(15299),
         Z.E("Toxin", "combat", after="to0", within=46, mn=1,
             quote="VI-M2 the first Toxin 30..40 s after the pull, the cloud 3 s later (boss_viscidus.cpp:454-479, rows:L535); the old a29w5's window of 46 s")]
    fight = Z.Step("Fight", "Viscidus fights One for 46 s: his Toxin", a, c)
    card("aq-viscidus-toxin", "Viscidus", "Temple of Ahn'Qiraj: Viscidus's Toxin cloud", Z.finish(st, [fight]), 120,
         ["SHEET row VI-M2 (replaces the flat a29w5 and its twin a29w5c): the first Toxin within 46 s of the pull, read in the combat log as the old card did.",
          "UNVERIFIED: that `Toxin` is the combat-log text of the cast on both worlds (the old a29w5's check); the wire id 26575 is not asserted."])


def card_viscidus_home():
    """VI-M8: Viscidus evades and reaches home: his slot 7 goes to FAIL (2) (boss_viscidus.cpp:168-174; the globs' despawn is not read: none exist)."""
    st = setup("Setup: a new instance at Viscidus, selected", "Viscidus", 87938)
    a = Z.pull_boss(15299, "Viscidus", 87938) + [Z.w(2), Z.mark("ev"),
        Z.say(".gm on", "FALLBACK: One is a GM, so the boss has no one to fight and evades"), Z.w(1),
        Z.wait_for("wire", "attack stop by 15299", 30, after="ev", c="the evade: Viscidus stops attacking One"), Z.w(10),
        Z.mark("d2"), Z.say(".debug instancedata 7", "FALLBACK, a GM read: instance slot 7 (Viscidus)"), Z.w(1.5)]
    c = [Z.prem_att(15299),
         Z.E("attack stop by 15299", "wire", after="ev", within=30, mn=1, premise=True, quote="Viscidus evades (a GM is no one to fight); otherwise the home reset cannot be judged"),
         Z.E("Instance data 7 = 2", "chat", after="d2", within=5, mn=1,
             quote="VI-M8: reaching home writes slot 7 = FAIL (2) (boss_viscidus.cpp:168-174, rows:L530)")]
    fight = Z.Step("Home", "Viscidus is pulled and then evades: back home his slot is FAIL", a, c)
    card("aq-viscidus-home", "Viscidus", "Temple of Ahn'Qiraj: Viscidus evades home, slot FAIL", Z.finish(st, [fight]), 100,
         ["VI-M8 (SHEET.md): the home reset writes slot 7 = 2 (FAIL). The despawn of the globs 25916 is not judged (none were made).",
          "UNVERIFIED: that the evade ends with JustReachedHome (he stands at his home, so it may be reached at once) and that the slot is not rewritten to 0 by Reset after the FAIL."])


KRI, YAUJ, VEM = (15511, 87602, "Lord Kri"), (15543, 87601, "Princess Yauj"), (15544, 87603, "Vem")
NOT_LOOT = ["Dynamic Flags: 1.", "Dynamic Flags: 3.", "Dynamic Flags: 5.", "Dynamic Flags: 7.", "Dynamic Flags: 9.", "Dynamic Flags: 11.", "Dynamic Flags: 13.", "Dynamic Flags: 15."]


def trio_start(cid_text):
    st = setup("Setup: a new instance at Lord Kri, selected", "Lord Kri", 87602)
    return st, Z.pull_boss(15511, "Lord Kri", 87602) + [Z.w(3), Z.MELEE_OFF]


def kill(who, mk, loot=False):
    """One picks the bug and kills it. `.die` kills with no killer (no loot recipient: the corpse's flags are 0 whatever the script does, q341 last-death),
    so a card that reads the corpse's loot uses `loot=True`: a GM `.damage 500000` that One deals."""
    if loot:
        return [Z.pick(who[2], every=0.5, mx=16), Z.mark(mk), Z.say(".damage 500000", "FALLBACK: %s dies by a GM hit of One's (a killer, so a loot recipient)" % who[2])]
    return [Z.pick(who[2], every=0.5, mx=16), Z.mark(mk), Z.say(".die", "FALLBACK: %s dies by a GM line (his JustDied runs)" % who[2])]


def card_trio_kri_death():
    """BT-M2 + BT-M11: Kri dies first. His JustDied casts the Poison Cloud 25786; the first death of the trio has no loot, is forced
    away after 4 s with the emote, and the survivors run to the corpse, cast nothing for 4 s and come back at full health
    (boss_bug_trio.cpp:97-145, :182-200, :238-241)."""
    st, a = trio_start("kri")
    a += [Z.pick("Vem", every=0.5, mx=16), Z.say(".damage 40000", "FALLBACK: Vem is hurt, so that a heal to full shows"), Z.w(1),
          Z.lua("return 'bt vem before pct=' .. math.floor(UnitHealth('target')*100/UnitHealthMax('target'))", "Vem's health before the devour"), Z.w(1)]
    a += kill(KRI, "k0", loot=True) + [Z.w(0.5), Z.pick("Lord Kri", every=0.3, mx=3), Z.mark("n1"), Z.say(".npc info", "FALLBACK, a GM read: the corpse's dynamic flags (0 = no loot)"), Z.w(9),
          Z.pick("Vem", every=0.5, mx=8),
          Z.lua("return 'bt vem after pct=' .. math.floor(UnitHealth('target')*100/UnitHealthMax('target'))", "Vem's health after the devour"), Z.w(1), Z.mark("k9")]
    txt, alt = sp(25786, 15511)
    survivors = ["start 19408 by 15543", "start 25807 by 15543", "start 24213 by 15543", "start 26561 by 15544", "start 18813 by 15544", "start 19128 by 15544"]
    c = [Z.prem_att(15511),
         Z.E(txt, "wire", after="k0", within=4, mn=1, any_=alt, quote="BT-M2 Kri's Poison Cloud 25786 at his death (boss_bug_trio.cpp:238-241, rows:L671)"),
         Z.E("Entry: 15511", "chat", after="n1", within=3, mn=1, premise=True, quote="Premise: the `.npc info` read is on Kri's corpse, not on another creature; otherwise the flags are not judged"),
         Z.E("Dynamic Flags: 0.", "chat", after="n1", within=3, mn=1, quote="BT-M11 the first dead bug has no loot: the corpse's dynamic flags are 0 (boss_bug_trio.cpp:101-103, rows:L655)"),
         Z.F(NOT_LOOT[0], "chat", after="n1", within=3, any_=NOT_LOOT[1:], quote="BT-M11 the first corpse is not lootable (no bit 1 in its flags)"),
         Z.E("move 15543 run", "wire", after="k0", within=6, mn=1, any_=["move 15544 run"], quote="BT-M11 the survivors run to the corpse (TriggerDevour, boss_bug_trio.cpp:111-125)"),
         Z.E("spd 15543 40.", "wire", after="k0", within=6, mn=1, any_=["spd 15544 40."], quote="BT-M11 the survivors sprint at 2.7 x 15 = 40.5 yd/s (q1008 w1: 40.53); w2 showed NO raise: Unit::UpdateSpeed has `main_speed_mod *= ratio` commented out (Unit.cpp:7670), so the module's UpdateSpeed(MOVE_RUN, true, 2.7) is a no-op in the core. A run-speed change of each survivor on the wire right at the death (TriggerDevour UpdateSpeed(MOVE_RUN, true, 2.7), boss_bug_trio.cpp:141; needs the trt wire `spd` line)"),
         Z.E("spd 15543 ", "wire", after="k0", within=14, mn=2, any_=["spd 15544 "], quote="BT-M11 and the speed is taken off again after the 4 s (UpdateSpeed(MOVE_RUN, false), :191): at least two `spd` lines across the two survivors in the devour window: the raise and the reset (the clause counts lines, it does not compare values; the yd/s of the sprint is read off the first run)"),
         Z.F(survivors[0], "wire", after="k0", anchor="hp- 15511 0/", within=3, any_=survivors[1:], quote="BT-M11 while they devour (4 s) the survivors cast nothing, counted from the death on the wire (q341 w1: a Ravage began 0.2 s BEFORE the death line, after the k0 mark; boss_bug_trio.cpp:182-200)"),
         Z.E("is devoured!", "chat", after="k0", within=14, mn=1, mx=1, quote="BT-M11 the corpse goes with its emote, once, after 4 s (boss_bug_trio.cpp:103-106, :180-183)"),
         Z.E("bt vem before pct=9", "lua", before="k0", mn=1, any_=["bt vem before pct=8"], quote="x"),
         Z.E("bt vem after pct=100", "lua", after="k0", within=16, mn=1, any_=["bt vem after pct=99", "bt vem after pct=98", "bt vem after pct=97", "bt vem after pct=96"],
             quote="BT-M11 after the devour the survivor is at full health again (SetHealth to max, boss_bug_trio.cpp:187-190)")]
    fight = Z.Step("Kri dies", "Kri dies first: his cloud, no loot, the devour and the full-health survivors", a, c)
    card("aq-bugtrio-kri-death", "Bug-Trio", "Temple of Ahn'Qiraj: the Bug Trio's first death (Kri): cloud, no loot, devour", Z.finish(st, [fight]), 60,
         ["SHEET rows BT-M2, BT-M11 (replace the flat b294p4b, b294p4, b294pc4b, b294pc4's Kri half). One is a god; `.die` on the picked Kri.",
          "UNVERIFIED: that the cloud's 25786 writes a `start`/`spell` line on the wire; that `.npc info` on the corpse still answers within 1 s of the death (the corpse is forced away at 4 s)."])


def card_trio_yauj_brood():
    """BT-M7: Yauj's JustDied summons ten Yauj Brood 15621 in the room (boss_bug_trio.cpp:304-330)."""
    st, a = trio_start("yauj")
    a += kill(YAUJ, "y0") + [Z.w(1), Z.mark("n2"), Z.say(".npc info", "FALLBACK, a GM read: the corpse's dynamic flags (0 = no loot)"), Z.w(14), Z.mark("y9")]
    c = [Z.prem_att(15511),
         Z.E("seen 15621 hp", "wire", after="y0", within=16, mn=10, mx=10, quote="BT-M7 Yauj's death summons exactly ten Yauj Brood 15621 (boss_bug_trio.cpp:304-330, rows:L677-678)"),
         Z.E("Dynamic Flags: 0.", "chat", after="n2", within=3, mn=1, quote="BT-M11 the second dead bug has no loot either (the flags are 0)")]
    fight = Z.Step("Yauj dies", "Yauj dies while Kri and Vem live: ten brood", a, c)
    card("aq-bugtrio-yauj-brood", "Bug-Trio", "Temple of Ahn'Qiraj: Yauj's ten brood on her death", Z.finish(st, [fight]), 50,
         ["SHEET row BT-M7 (replaces the flat b294pc4 and b294p4's brood step). The wall test is the core's line of sight, not read on the wire (a brood behind a wall would be the 11th sighting).",
          "UNVERIFIED: that the brood are first sighted inside 16 s of the death on both worlds (old runs: all ten inside the window)."])


def card_trio_yauj_heal():
    """BT-M4: Yauj heals herself (25807) when at 93 % or less, else the most hurt friend (boss_bug_trio.cpp:345-360)."""
    st, a = trio_start("heal")
    a += [Z.pick("Princess Yauj", every=0.5, mx=16), Z.mark("y1"), Z.say(".damage 30000", "FALLBACK: Yauj is hurt by a tenth, so that her heal is due"), Z.w(25), Z.mark("y9")]
    txt, alt = sp(25807, 15543)
    c = [Z.prem_att(15511),
         Z.E(txt, "wire", after="y1", within=25, mn=1, any_=alt, quote="BT-M4 Yauj heals (25807) at <= 93 % health: herself first, else the most hurt friend (boss_bug_trio.cpp:345-360, rows:L673-674)")]
    fight = Z.Step("Heal", "Yauj is hurt by a tenth: her Heal", a, c)
    card("aq-bugtrio-yauj-heal", "Bug-Trio", "Temple of Ahn'Qiraj: Yauj heals when hurt", Z.finish(st, [fight]), 60,
         ["SHEET row BT-M4 (replaces the flat b294p4's heal clause). `.damage 30000` on her, one heal in 25 s.",
          "UNVERIFIED: that 30000 is more than 7 % of her health (the old card read a heal at that damage) and that she is not Feared away before the heal."])


def card_trio_vem_vengeance():
    """BT-M10: Vem's JustDied casts Vengeance 25790 (boss_bug_trio.cpp:394-398)."""
    st, a = trio_start("vem")
    a += kill(VEM, "v0") + [Z.w(5), Z.mark("v9")]
    txt, alt = sp(25790, 15544)
    c = [Z.prem_att(15511),
         Z.E(txt, "wire", after="v0", within=4, mn=1, any_=alt, quote="BT-M10 Vem's Vengeance 25790 at his death (boss_bug_trio.cpp:394-398, rows:L683)")]
    fight = Z.Step("Vem dies", "Vem dies first: Vengeance", a, c)
    card("aq-bugtrio-vem-vengeance", "Bug-Trio", "Temple of Ahn'Qiraj: Vem's Vengeance on his death", Z.finish(st, [fight]), 40,
         ["SHEET row BT-M10 (replaces the flat b294pc4b). One is a god; `.die` on the picked Vem.",
          "UNVERIFIED: that the cast writes a `start`/`spell` line (it is triggered)."])


def card_trio_last_death():
    """BT-M12 (+ BT-M11's last corpse): the third death sets slot 6 DONE and keeps its loot (instance_temple_of_ahnqiraj.cpp:349-360)."""
    st, a = trio_start("last")
    a += kill(VEM, "d1", loot=True) + [Z.w(7)] + kill(KRI, "d2", loot=True) + [Z.w(7)] + kill(YAUJ, "d3", loot=True) + [Z.w(0.5), Z.pick("Princess Yauj", every=0.3, mx=3), Z.mark("n3"),
          Z.say(".npc info", "FALLBACK, a GM read: the last corpse's dynamic flags (lootable)"), Z.w(2),
          Z.say(".debug instancedata 6", "FALLBACK, a GM read: the instance slot 6 (the Bug Trio)"), Z.w(2), Z.mark("d9")]
    c = [Z.prem_att(15511),
         Z.E("Entry: 15543", "chat", after="n3", within=3, mn=1, premise=True, quote="Premise: the `.npc info` read is on Yauj's corpse (the last to die), not on another creature; otherwise the flags are not judged"),
         Z.E("Dynamic Flags: 1.", "chat", after="n3", within=3, mn=1, any_=NOT_LOOT[1:], quote="BT-M11 the last of the three keeps its loot: lootable bit in the flags (boss_bug_trio.cpp:97-103)"),
         Z.E("Instance data 6 = 3", "chat", after="d3", within=8, mn=1, quote="BT-M12 the third death sets slot 6 to DONE (instance_temple_of_ahnqiraj.cpp:349-360, rows:L1225)"),
         Z.F("Instance data 6 = 3", "chat", after="d1", before="d3", quote="BT-M12 the slot is not DONE before the third death")]
    fight = Z.Step("Three deaths", "Vem, Kri and Yauj die one after the other: the last one has loot, slot 6 is DONE", a, c)
    card("aq-bugtrio-last-death", "Bug-Trio", "Temple of Ahn'Qiraj: the third death of the trio: loot and slot DONE", Z.finish(st, [fight]), 80,
         ["SHEET row BT-M12 (and the last-corpse half of BT-M11); replaces the flat b294p4b. One is a god; `.die` on each picked bug, 7 s apart (the first two are devoured after 4 s).",
          "UNVERIFIED: that `.debug instancedata 6` answers `Instance data 6 = 3` (the MC rune card read slot 0 the same way); that the third pick still finds Yauj after the devours (the devourers heal and walk, the pick is by name)."])


def card_trio_vem_charge():
    """BT-M8: Vem Charges (26561) a player on his threat list who is out of melee range (boss_bug_trio.cpp:413-423).
    The old b294p4's way: Two (a bot, held with +stay) is summoned 14 yd west of the bugs, One stands at Vem's feet as his victim."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at Lord Kri, Two joins at the temple's entrance", "Lord Kri", 87602,
                     join_spot=".go xyz -8221.35 2014.34 129.07 531", ai=True)
    a = [Z.say(".bot strategy +stay Two", "FALLBACK: Two holds where he stands"), Z.w(1), Z.mark("b0"),
         Z.say(".go xyz -8548.1 2169.4 -3.2 531", "FALLBACK: One (GM) 14 yd west of the bugs"), Z.w(3),
         Z.say(".summon Two", "FALLBACK: Two to One's spot: he is the pull"), Z.w(6),
         Z.say(".bot strategy +stay Two", "FALLBACK: a summon restores the follow; Two holds here"), Z.w(1),
         Z.say(".go creature 87603", "FALLBACK: One to Vem's live spot"), Z.w(2),
         Z.say(".gm off", "One is a player at Vem's feet"), Z.say(".gm visible on"), Z.w(1),
         Z.pick("Vem", every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON, Z.w(62), Z.MELEE_OFF, Z.mark("b9")]
    txt, alt = sp(26561, 15544)
    c = [Z.E("attack start by 15544", "wire", after="b0", within=30, mn=1, premise=True, any_=["attack start by 15511", "attack start by 15543"],
             quote="Premise: the bugs are in the fight (the bot's arrival pulled them); otherwise cannot judge"),
         Z.E(txt, "wire", after="b0", within=75, mn=1, any_=alt,
             quote="BT-M8 Vem Charges (26561) a player out of melee range, Two held 14 yd away (boss_bug_trio.cpp:413-423, rows:L679)")]
    fight = Z.Step("Charge", "Two stands out of Vem's melee, One is his victim: Vem Charges Two", a, c)
    card("aq-bugtrio-vem-charge", "Bug-Trio", "Temple of Ahn'Qiraj: Vem's Charge at a player out of melee", Z.finish(pre[0], pre[1:] + [fight]), 170,
         ["SHEET row BT-M8 (replaces the flat b294p4's Charge clause). Two is the bot, held with +stay 14 yd west of the bugs; One non-GM at Vem's feet.",
          "UNVERIFIED: that the bugs choose One over Two as the victim (the old card had Two/Three/Kleri held out of reach with +stay and read Charge min 1 in 75 s); that Charge writes a `start`/`spell` line."],
         companion=names)
    CARDS[-1].raid = True


def ouro_fight(hold, up_after="pw"):
    """The cycle card's fight (q242): One pulls Ouro out of the sand at his spawner, the Sweep throws him out of melee, Ouro submerges."""
    name, ent, guid = "Ouro", 15517, 88073
    a0 = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at Ouro's spawner") + [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the run keeps it")]
    st = Z.setup_step("Setup: a new instance at Ouro's spawner", a0, [])
    # rows: the spawner's summon is an OOC_LOS event, so a player must MOVE into its sight after `.gm off` (q248/q249, the spawner probe: a still player never
    # summons him on the rows world). The old b294p9 did it this way: GM 22 yd away, `.gm off`, one yard of real walking.
    a = [Z.say(".go xyz -9188.45 2113.5 -64.17 531", "FALLBACK: One, still a GM, 22 yd from the spawner (inside its 25 yd)"), Z.w(4),
         Z.mark("pw"), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5),
         Z.say(".go xyz -9188.45 2112.5 -64.17 531", "FALLBACK: a real move into the spawner's sight (its summon is a line-of-sight event)"), Z.w(1),
         Z.wait_for("wire", OURO_UP, 30, after=up_after, mk="a", c="the spawner calls Ouro: his first line on the wire"),
         Z.stamp("trtA"), Z.pick(name, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON]
    return st, a


def card_ouro_mounds():
    """OU-M7: when Ouro submerges five Dirt Mounds 15712 and the trigger 15717 appear (Summon Ouro Mounds 26058, Trigger 26284); the mounds follow a player or move at
    random and after 30 s they turn into Ouro Scarabs 15718 (temple_of_ahnqiraj_ouro_mounds.cpp:121-166). The fight is aq-ouro-cycle's: the first Sweep (+37 s) throws One
    out of melee, Ouro submerges ~5 s later."""
    st, a = ouro_fight(140)
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie")]
    tl = Z.TL("trtA", "t", anchor=(OURO_UP, "wire", "pw"), keep="Ouro")
    tl.m(130)
    a += tl.acts() + [Z.w(1)]
    c = [Z.prem_att(15517, within=45, att_text=OURO_UP),
         Z.E("start 26063 by 15517", "wire", after="pw", within=100, mn=1, premise=True, any_=["spell 26063 by 15517"],
             quote="Premise: Ouro submerged (the cycle card's OU-M3); otherwise there are no mounds to judge"),
         Z.E("seen 15712", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=0, within=12, mn=5,
             quote="OU-M7 the submerge puts five Dirt Mounds 15712 into the room (Summon Ouro Mounds 26058, rows:L501-507)"),
         Z.E("seen 15717", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=0, within=12, mn=1,
             quote="OU-M7 the submerge puts the trigger 15717 where he comes up (Summon Ouro Trigger 26284)"),
         Z.E("move 15712 ", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=0, within=25, mn=3,
             quote="OU-M7 the mounds move: follow a player, or at random without one (temple_of_ahnqiraj_ouro_mounds.cpp:140-163)"),
         Z.E("seen 15718", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=0, within=45, mn=1,
             quote="OU-M7 after 30 s a mound becomes scarabs 15718 (:124, :156-160, rows:L501-507)")]
    fight = Z.Step("Mounds", "Ouro submerges: five mounds and the trigger, the mounds move, after 30 s scarabs", a, c)
    card("aq-ouro-mounds", "Ouro", "Temple of Ahn'Qiraj: Ouro's Dirt Mounds and their scarabs", Z.finish(st, [fight]), 250,
         ["SHEET row OU-M7 (replaces the flat b294pc14 and b294p9's mound clauses; the mound whose target dies is not judged any more: a threshold the old card itself called provisional).",
          "q364: the C++ Ouro submerged ~70 s after the engage (the first Sweep is not at +37 s there), so the premise window is 100 s and the hold 140 s.",
          "UNVERIFIED: that the mounds do not despawn before 12 s (each lives 30 s) and that `seen 15718` shows within 45 s of the submerge on both worlds."])


def card_ouro_timer():
    """OU-U1: Ouro submerges every 90 s of the fight (SUBMERGE_TIMER 90000, boss_ouro.cpp:74, :322-327, :403) when a player stays in his melee. q242: with One alone the
    first Sweep (+37 s) throws him out of melee and Ouro submerges at +42 s by the no-melee rule (OU-M3), so the 90 s timer is never reached; here Two (a warrior bot) is
    ordered back into melee and the first submerge is judged at 85..100 s after he is up. A submerge before 80 s is the no-melee path (Two knocked out too): red,
    and the card then says the timer cannot be reached by this fight."""
    names = ["Two"]
    name, ent, guid, hold = "Ouro", 15517, 88073, 115
    pre = raid_steps(names, "Setup: a new instance at Ouro's spawner, Two joins", name, guid, join_spot=None, ai=False, summon=True)  # q370: Ouro is not spawned in the Setup, `.npc aiinfo` has no unit
    # q617: the factor left by an aborted lab run was still on when Ouro rose in the Setup (his combat starts at the rise: every timer armed then is divided by it), so the clear goes
    # into the Setup, right after the login acts
    n0 = len(Z.start_acts())
    pre[0].actions = list(pre[0].actions[:n0]) + [Z.say(".debug timescale clear", "FALLBACK: a world factor left by an aborted run goes before Ouro can rise (q617 w1: his 90 s submerge came at 60 s)"), Z.w(1)] + list(pre[0].actions[n0:])
    st, a = ouro_fight(hold, up_after="ub")
    a = [Z.say(".debug timescale clear", "FALLBACK: a world factor left by an aborted run (q613: w1 ran at 1.5 after the cut-short Berserk run, 90 s came at 60 s) goes first"), Z.w(1)] + a
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie")]
    a += [Z.say(".bot attack Two", "the player's own bot command: Two attacks One's target and stays in Ouro's melee"), Z.w(1)]
    tl = Z.TL("trtA", "t", keep=name)
    txt, alt = sp(26063, ent)
    c = [Z.prem_att(ent, within=45, att_text=OURO_UP)] + Z.ai_checks(name)
    c.append(Z.F(txt, "wire", after="a", within=80, any_=alt,
                 quote="OU-U1 no submerge before 80 s after his rise: an earlier one is the no-melee rule (OU-M3), the melee was lost (boss_ouro.cpp:230-266)"))
    c.append(Z.E(txt, "wire", after="a", within=100, mn=1, any_=alt,
                 quote="OU-U1 the first submerge 26063 at 90 s of the fight with a player in his melee (boss_ouro.cpp:74, :322-327; q613 w2: 89.3 s after his first line)"))
    # Ouro does not move before his first submerge (q612: he stands at -9188.5 2091.6); each Sweep 26103 throws the melee out of reach, the Sand Blast 26102 takes all the
    # threat of the player it hits, and 3 s with nobody on his list in reach make him submerge (boss_ouro.cpp:231-262, :340-362): One and Two are put back and sent to attack every 2 s
    back = [Z.say(".go xyz -9188.5 2094.0 -64.17 531", "FALLBACK: One back in Ouro's melee reach after a Sweep knock-back (he stands still until his first submerge)"),
            Z.say(".summon Two", "FALLBACK, a GM summon: Two beside One, in the melee reach"),
            Z.say(".bot attack Two", "the player's own bot command: Two attacks again (q615: the Sand Blast took Two's threat at +31 s, he turned to One, who was not on his list, and submerged 3 s later)"),
            Z.lua("TargetByName(\"Ouro\", true) AttackTarget() return 'ouro swing'", "FALLBACK: One swings again (benilla AttackTarget): both are on his threat list after every Sand Blast, so one of them is always in reach")]
    for t in range(2, 100, 2):
        tl.do(t, back)
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Ouro fights One and Two in melee: the first submerge comes with the 90 s timer", a, c)
    card("aq-ouro-timer", "Ouro", "Temple of Ahn'Qiraj: Ouro's 90 s submerge timer", Z.finish(pre[0], pre[1:] + [fight]), hold + 130,
         ["SHEET row OU-U1 (replaces the 90 s part of b294p9 / b294pc9).",
          "UNVERIFIED: that Two stays in Ouro's melee through the Sweeps (it knocks every player back) and that the wire shows the 90 s submerge as `start 26063 by 15517`; the first run is the probe, a submerge before 80 s means the fight cannot reach the timer."],
         companion=names)
    CARDS[-1].raid = True


def card_ouro_slot():
    """OU-M8 (the DONE half): Ouro's slot 8 is IN_PROGRESS after the pull and DONE after his death (instance_temple_of_ahnqiraj.cpp:391-398)."""
    st, a = ouro_fight(10)
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie"), Z.w(2), Z.mark("sl1"), Z.say(".debug instancedata 8", "FALLBACK, a GM read: the slot after the pull"), Z.w(1.5), Z.MELEE_OFF,
          Z.pick("Ouro", every=0.5, mx=12), Z.mark("kd"), Z.say(".die", "FALLBACK: Ouro dies (the selected boss)"), Z.w(4), Z.mark("sl3"),
          Z.say(".debug instancedata 8", "FALLBACK, a GM read: the slot after his death"), Z.w(2)]
    c = [Z.prem_att(15517, within=45, att_text=OURO_UP),
         Z.E("Instance data 8 = 1", "chat", after="sl1", within=5, mn=1, quote="OU-M8 slot 8 is IN_PROGRESS (1) after the pull"),
         Z.E("Instance data 8 = 3", "chat", after="sl3", within=5, mn=1, quote="OU-M8 slot 8 is DONE (3) after his death")]
    fight = Z.Step("Fight", "Ouro: the slot after the pull and after his death", a, c)
    card("aq-ouro-slot", "Ouro", "Temple of Ahn'Qiraj: Ouro's instance slot", Z.finish(st, [fight]), 110,
         ["SHEET row OU-M8 (DONE half). One is a god; `.die` on the selected Ouro.",
          "UNVERIFIED: that Ouro is selectable the moment he is up (he is after `seen 15517 hp`), and that `.die` on him writes slot 8 (the same as the other bosses' slot cards)."])


def card_ouro_fail_spawner():
    """OU-M8 (the FAIL half): when the fight is lost (no attacker left) the spawner is respawned and calls Ouro again (instance_temple_of_ahnqiraj.cpp:391-398).
    One leaves the instance as a GM (Ouro has no attacker), comes back to the spawner, and the spawner casts Summon Ouro 26061 again."""
    st, a = ouro_fight(10)
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie"), Z.w(6), Z.MELEE_OFF, Z.mark("fl"), Z.say(".gm on", "FALLBACK: One is a GM, out of Ouro's reach"), Z.w(1),
          Z.say(".go xyz -8290 1950 125 1", "FALLBACK: One leaves the instance: Ouro has no attacker and goes home (FAIL)"), Z.w(16),
          Z.say(".go creature 88073", "FALLBACK: One back to the spawner, GM"), Z.w(8),
          Z.say(".go xyz -9188.45 2113.5 -64.17 531", "FALLBACK: 22 yd from the spawner"), Z.w(4), Z.mark("b1"),
          Z.say(".gm off", "One is a player again"), Z.say(".gm visible on"), Z.w(1), Z.say(".go xyz -9188.45 2112.5 -64.17 531", "FALLBACK: a real move into its sight"), Z.w(12), Z.mark("b9")]
    c = [Z.prem_att(15517, within=45, att_text=OURO_UP),
         Z.E("start 26061 by 15957", "wire", after="b1", before="b9", mn=1, any_=["spell 26061 by 15957"],
             quote="OU-M8 after the fail the spawner is back and calls Ouro again (Summon Ouro 26061; instance_temple_of_ahnqiraj.cpp:391-398, rows:L625-627)"),
         Z.E("seen 15517 hp", "wire", after="b1", before="b9", mn=1, quote="OU-M8 the second Ouro comes up")]
    fight = Z.Step("Fail", "The fight is lost (One leaves): the spawner calls Ouro again", a, c)
    card("aq-ouro-fail-spawner", "Ouro", "Temple of Ahn'Qiraj: Ouro's spawner is back after a lost fight", Z.finish(st, [fight]), 120,
         ["SHEET row OU-M8 (FAIL half; replaces b294p9's fail part). Ported from b294p9: GM on, `.go` to Silithus, back to the spawner, `.gm off`.",
          "UNVERIFIED: that Ouro has reset (FAIL) in the 16 s One is away; the old card read the same chain and the second Ouro in combat."])


def card_ouro_rupture():
    """OU-M4 (the Ground Rupture half): when Ouro comes up again after 30 s under the sand he casts Ground Rupture 26100 on every player of his threat list within
    20 yd of him (boss_ouro.cpp:376-400). The fight is aq-ouro-cycle's; One (a god, non-GM, on the threat list) is not moved, and the trigger that picks the emerge place
    followed him (old b294p9: 'the emerge at the trigger that followed One')."""
    st, a = ouro_fight(85)
    a += [Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the class of Ouro's AI"), Z.w(2), Z.mark("aie")]
    tl = Z.TL("trtA", "t", anchor=(OURO_UP, "wire", "pw"), keep="Ouro")
    tl.m(85)
    a += tl.acts() + [Z.w(1)]
    c = [Z.prem_att(15517, within=45, att_text=OURO_UP),
         Z.E("start 26063 by 15517", "wire", after="pw", within=90, mn=1, premise=True, any_=["spell 26063 by 15517"],
             quote="Premise: Ouro submerged (OU-M3); otherwise he does not come up again"),
         Z.E("seen 15517 hp", "wire", anchor="start 26063 by 15517", anchor_log="wire", plus=27, within=10, mn=1, premise=True,
             quote="Premise: Ouro is up again 30 s after the submerge (OU-M4)"),
         Z.E("spell_hit by 15517 on 0 26100", "trace", anchor="start 26063 by 15517", anchor_log="wire", plus=27, within=12, mn=1, any_=["spell_go by 15517 on 0 26100"],
             quote="OU-M4 the Ground Rupture 26100 at One, who stands within 20 yd of the place he comes up at (boss_ouro.cpp:376-400, rows:L639)")]
    fight = Z.Step("Rupture", "Ouro comes up again where the trigger is: the Ground Rupture on One", a, c)
    card("aq-ouro-rupture", "Ouro", "Temple of Ahn'Qiraj: Ouro's Ground Rupture at the emerge", Z.finish(st, [fight]), 190,
         ["SHEET row OU-M4 (the Ground Rupture half; the Birth is aq-ouro-cycle). Replaces the old b294p9 / b294pc9 combat-log read of 'Ground Rupture'.",
          "The Rupture is read in the server trace (spell_hit by 15517 on 0 26100): the wire log does not print it (run w2-20261207-112835: trace.tsv has the cast, wire.log has none). One stood 13 yd from the emerge place there."])


def card_trio_leash():
    """BT-M13: a bug that leaves the room (y < 2060 and x > -8600) makes all three evade (boss_bug_trio.cpp:147-175, :208-215).
    One, the victim, goes by `.go xyz` to the spot below the room; the bugs chase and the 2.5 s check fires. No creature is moved."""
    name, ent, guid = "Lord Kri", 15511, 87602
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(5), Z.MELEE_OFF, Z.mark("lv"),
         Z.say(".go xyz -8582 1970 -1.4 531", "FALLBACK: One (the victim) leaves the room to the south; the bugs follow and cross y 2060"), Z.w(16)]
    c = [Z.prem_att(ent)]
    for e, who in [(15511, "Kri"), (15543, "Yauj"), (15544, "Vem")]:
        c.append(Z.E("attack stop by %d" % e, "wire", after="lv", within=20, mn=1,
                     quote="BT-M13 %s evades when a bug has left the room (boss_bug_trio.cpp:147-175, :208-215, rows:L656)" % who))
    fight = Z.Step("Leash", "One leaves the room with the trio on him: all three evade", a, c)
    card("aq-bugtrio-leash", "Bug-Trio", "Temple of Ahn'Qiraj: the Bug Trio's leash", Z.finish(st, [fight]), 100,
         ["SHEET row BT-M13 (the evade part; the respawn of a dead bug needs a kill first: open).",
          "UNVERIFIED: that the spot -8582 1970 -1.4 531 is south of y 2060 and that the bugs path out to it before the card ends (a card that stays red on all three would mean they never crossed the line)."])


def card_trio_respawn():
    """BT-M13 (the respawn half): a bug that is dead when the trio is leashed is respawned (boss_bug_trio.cpp:97-115, :147-175).
    Yauj is killed with the trio still alive (she is force-despawned after 4 s, the others devour), then One leaves the room."""
    name, ent, guid = "Lord Kri", 15511, 87602
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(3), Z.MELEE_OFF, Z.pick("Princess Yauj", every=0.5, mx=16), Z.mark("kd"),
         Z.say(".die", "FALLBACK: Princess Yauj dies while Kri and Vem live (force-despawned after 4 s)"), Z.w(8), Z.mark("gn"), Z.w(1),
         Z.mark("lv"), Z.say(".go xyz -8582 1970 -1.4 531", "FALLBACK: One leaves the room to the south: the leash respawns the dead bug"), Z.w(20), Z.mark("rs")]
    c = [Z.prem_att(ent),
         Z.E("gone 15543", "wire", after="kd", within=10, mn=1, premise=True, quote="Yauj is gone after her death (force-despawn, boss_bug_trio.cpp:97-107); otherwise cannot judge"),
         Z.E("seen 15543 hp", "wire", after="lv", within=24, mn=1,
             quote="BT-M13 the leash respawns the dead Yauj (boss_bug_trio.cpp:147-175)")]
    fight = Z.Step("Respawn", "Yauj is killed, then One leaves the room: the dead bug respawns", a, c)
    card("aq-bugtrio-respawn", "Bug-Trio", "Temple of Ahn'Qiraj: the Bug Trio's leash respawns a dead bug", Z.finish(st, [fight]), 120,
         ["SHEET row BT-M13 (the respawn half; the evade half is aq-bugtrio-leash).",
          "UNVERIFIED: that `.die` on the selected Yauj kills her; that the wire shows `gone 15543` and a new `seen 15543 hp` after the respawn (a force-despawned creature may respawn only on the next map update); that the bugs reach y 2060 within 24 s."])


def card_cthun_claw_taunt_two():
    """CT-M5 (taunt branch, the forbid on Two): in the first 8 s after the first claw tentacle (15725) is born only that one claw exists (the P1 respawn
    clock is 8 s: boss_cthun.cpp:303, rows event 1572709), so a bite on Two in that window can only be the taunted claw's. One stands on Two's spot
    before the birth (the claw is born within 0.5 yd of its target: boss_cthun.cpp:1859-1880, rows 5317006), taunts in the 3 s birth
    (boss_cthun.cpp:332) and the claw must not bite Two from the taunt to 7.5 s after the birth."""
    names = ["Two"]
    pre = raid_steps(names, "Setup: a new instance at the Eye of C'Thun, Two joins", EYE, EYE_G, join_spot=None, ai=True)
    two = "for i = 1, GetNumRaidMembers() do local u = 'raid' .. i local n = UnitName(u) if n and string.find(n, 'Two') then %s end end return 'Two not found'"
    a = [Z.mark("pull"),
         Z.lua(two % "TargetUnit(u) return 'Two targeted'", "Two is selected for the next GM line"), Z.w(1),
         Z.say(".modify hp 2000000", "FALLBACK: Two has 2 million health, so the beams and the glare do not kill him"), Z.w(1),
         Z.say(".bot attack Two", "the player's own bot command: Two attacks the Eye (the pull)"), Z.w(1),
         Z.w(2),   # q2: the raid-unit combat poll took up to 11 s, the first claw (8 s after the pull) was 7 s old at the taunt; no poll, the pull is the mark above
         Z.say(".bot stay Two", "the player's own bot command: Two holds his place"), Z.w(1),
         # r1 rerun 20261222-011811: Two is visible when the raid forms and the Eye takes him on sight at once, so a claw is born 3.6 s before this step
         # starts (01:19:33.9) and bites Two through the taunt window; it is killed here (One is still a GM) and the next claw, 8 s after it, is the one the card judges
         Z.lua("TargetByName('Claw Tentacle', true) return 'early claw ' .. tostring(UnitName('target'))", "the claw born on sight of Two is selected"), Z.w(0.3),
         Z.say(".damage 99999", "FALLBACK, a lab aid: the claw born before the pull mark is killed, so the taunted claw is the only one in the window"), Z.w(0.5),
         # One (a GM, never a spawn candidate: boss_cthun.cpp:231-244) onto Two's own spot before the first claw (8 s after the pull) is born
         # there: a taunter out of the claw's melee reach has his threat reset instead (boss_cthun.cpp:473-485, q643)
         Z.wait_for("wire", "seen 15725 hp", 30, after="pull", mk="cl1", c="the first claw tentacle is born (its 3 s birth starts)"),
         Z.say(".appear Two", "FALLBACK: One (a GM) onto Two's spot after the birth (q2: Two walked 17 yd from where One stood before it), where the claw stands: inside its melee reach"), Z.w(1.0),
         Z.say(".go xyz -8568.5 1987 103.3 531", "FALLBACK: One 3 yd east of the claw and 9.5 yd from the exit spot -8578 1986.8: outside the 7 yd ring of area trigger 4036, whose knockback (26230) would fling a player there off the claw once he is not a GM"), Z.w(0.5),
         Z.say(".gm off", "One is a player: a taunt candidate"), Z.say(".gm visible on"), Z.w(0.5),
         Z.lua("TargetByName('Claw Tentacle', true) return 'claw ' .. tostring(UnitName('target'))", "the one claw is selected"), Z.w(0.3), Z.mark("tn"),
         Z.say(".cast 355 triggered", "FALLBACK: Taunt 355 on the claw, still in its birth"), Z.w(0.3),
         Z.mark("pg"), Z.lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read: One himself (`.gps` reads the selection)"), Z.say(".gps", "FALLBACK, a GM read: One's position at the taunt"), Z.w(0.7),
         Z.lua("TargetByName('Claw Tentacle', true) return 'claw ' .. tostring(UnitName('target'))", "the claw is selected again"), Z.say(".gps", "FALLBACK, a GM read: the claw's position at the taunt (the swing needs it inside melee reach of One: boss_cthun.cpp:457-485)"),
         Z.say(".npc info", "FALLBACK, a GM read: the claw's state, victim and speed at the taunt"), Z.w(0.5),
         Z.say(".cast 355 triggered", "FALLBACK: Taunt again"), Z.w(1.5),
         Z.say(".cast 355 triggered", "FALLBACK: Taunt again (the three taunts cover the window to the next claw)"), Z.w(3), Z.mark("tf"),
         Z.lua("TargetUnit('player') return 'self'", "One selected for the closing read"), Z.say(".gps", "FALLBACK, a GM read: One's position at the end of the window (his distance to the claw, with the next read, is the witness for a red)"),
         Z.lua("TargetByName('Claw Tentacle', true) return 'claw ' .. tostring(UnitName('target'))", "a claw is selected for the closing read"), Z.say(".gps", "FALLBACK, a GM read: the selected claw's position at the end of the window"), Z.w(0.5),
         Z.say(".gm on", "One is a GM again"), Z.w(1)]
    c = [Z.E("seen 15725 hp", "wire", after="pull", within=30, mn=1, premise=True, quote="the first claw tentacle (15725) is born; otherwise cannot judge"),
         Z.E("seen 15725 hp", "wire", after="pull", before="cl1+7.5", mn=1, mx=1, per_unit=True, premise=True,
             quote="one claw only from the pull to 7.5 s after the first claw's birth (the next comes 8 s after it: boss_cthun.cpp:303, rows event 1572709), so a bite in the window is the taunted claw's; otherwise cannot judge"),
         Z.E("attack start by 15725 on player-", "wire", after="pull", before="tn", mn=1, any_=["target 15725 -> player-"], premise=True,
             quote="the claw is born attacking Two (One is a GM, no candidate: boss_cthun.cpp:1859-1880); otherwise cannot judge"),
         Z.E("attack start by 15725 on player [", "wire", after="tn", within=5, mn=1,
             quote="CT-M5 taunt: after Taunt 355 the claw starts attacking One"),
         Z.E("melee by 15725 on player ", "wire", after="tn", before="tf", mn=1,
             quote="CT-M5 taunt: in the window of the taunt the claw hits One"),
         Z.F("spell 26230 by 15800 hit on player", "wire", after="tn", before="tf",
             quote="CT-M5 position: the exit knockback does not carry One away from the claw in the taunt window (One stands outside the 7 yd ring of area trigger 4036); otherwise the bite on Two is not the taunted claw's"),
         Z.F("melee by 15725 on player-", "wire", after="tn+1", before="cl1+10.5",
             quote="CT-M5 taunt: the taunted claw does not bite Two from the taunt to 10.5 s after its birth: the second claw is born 8 s after the first and swings only after its own 3 s birth (cl1+11), so a bite on Two in the window is the taunted claw's (q1012: tn came 7 s after cl1, the old end cl1+7.5 left no window)"),
         Z.FERR("pull")]
    fight = Z.Step("Fight", "Two pulls the Eye, One stands on his spot, the first claw is born there and One taunts it", a, c)
    card("aq-cthun-claw-taunt-two", "CThun", "Temple of Ahn'Qiraj: C'Thun's taunted claw tentacle does not bite Two", Z.finish(pre[0], pre[1:] + [fight]), 80,
         ["SHEET row CT-M5 (taunt branch, the forbid on Two the aq-cthun-claw-taunt card could not carry). Real time. QUEUE ON w2 ONLY: the Eye of C-Thun has no creature row on either world, it exists only as the module's summon (boss_cthun.cpp DoSpawnCreature), so on w1 the Setup finds nothing to read (q882/q887: by-name NO MATCH).",
          "TIME-based: the P1 claw clock is 8 s (boss_cthun.cpp:303, :1675-1676; rows event 1572709), so from the first claw's birth to 7.5 s after it one claw exists; the premise counts the claw units seen and the card is 'cannot judge' with two. One stands on Two's spot before the birth (`.appear Two`), the claw is born within 0.5 yd of Two (boss_cthun.cpp:1859-1880; rows 5317006), so the taunter is in reach (boss_cthun.cpp:441-510).",
          "q998 (w1): the first claw was born 8 s after the Eye's first attack, 8 s before the `pulled` mark was set (the raid-unit poll is late), so the second claw (born 15 yd away) became `cl1` and the taunt hit it: every window here counts from `pull`, the mark of the pull itself. UNVERIFIED (never run): that a taunt cast in the 3 s birth (boss_cthun.cpp:332) holds when the birth ends (three taunts 1.5 s apart cover it); that the rows send the attack start on Two before the taunt (else the premise reads 'cannot judge' on w1); that Two does not walk off between the pull and `.bot stay`."],
         companion=names)
    CARDS[-1].raid = True


def card_sentinel_knockaway():
    """TR-M1 (Knock Away): the Sentinel with the Knock Away buff 21737 casts Knock Away 25778 at its victim every 13 s
    (mob_anubisath_sentinel.cpp Reset 13000, UpdateAI; rows event 1526451, 13000 / 13000). The first-attacked Sentinel's own ability draw is forced to 7
    (the buff 21737) by `.lab roll force 15264 0 8 7 1`: the C++ draw is urand(0, 8) under a LabRoll scope (mob_anubisath_sentinel.cpp:205-247),
    the rows draw is the script 1526441 step 2 (PICK_FREE_BIT of 9, urand(0, 8))."""
    name, ent, guid = "Anubisath Sentinel", 15264, 87564
    st = setup("Setup: a new instance at a Sentinel, selected", name, guid)
    a = [Z.mark("rf"), Z.say(".lab roll force %d 0 8 7 1" % ent, "FALLBACK, a lab aid: the next ability draw urand(0, 8) of a Sentinel is 7 (Knock Away buff 21737), once: the first attacked draws first"), Z.w(1)]
    a += Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"))
    kn = Z.cast(25778, ent)
    c = [Z.E("lab roll force %d 0-8 -> 7 x1" % ent, "chat", after="rf", within=4, mn=1, premise=True,
             quote="the lab aid answered (a TW_LAB_TESTS build with the roll-force overlay and the Sentinel draw under it); otherwise cannot judge"),
         Z.prem_att(ent),
         Z.E("aura+ %d 21737" % ent, "wire", after="pw", within=12, mn=1, mx=1, per_unit=True, premise=True,
             quote="the forced draw landed: one Sentinel of the pack carries the Knock Away buff 21737 (mob_anubisath_sentinel.cpp:100-101; rows 5312001 step 7); otherwise cannot judge"),
         Z.FW(tl, kn["text"], 0, 11.5, "TR-M1 Knock Away: not before 11.5 s (the clock starts at 13 s: mob_anubisath_sentinel.cpp Reset; rows event 1526451)", any_=kn["any_"]),
         Z.W(tl, kn["text"], 12, 16, "TR-M1 Knock Away 25778 at its victim 13 s after the pull", any_=kn["any_"]),
         Z.FW(tl, kn["text"], 17, 24.5, "TR-M1 Knock Away: none between the first and the second (the repeat is 13 s, no faster)", any_=kn["any_"]),
         Z.W(tl, kn["text"], 25, 30, "TR-M1 Knock Away 25778 again 26 s after the pull (every 13 s)", any_=kn["any_"])]
    tl.m(31)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "A Sentinel pack is pulled with the first ability draw forced to the Knock Away buff: Knock Away comes every 13 s", a, c)
    card("aq-sentinel-knockaway", "_trash", "Temple of Ahn'Qiraj: the Sentinel's Knock Away every 13 s", Z.finish(st, [fight]), 60,
         ["SHEET row TR-M1 (Knock Away, the kept gap of aq-sentinel-pair). One is a god and holds melee on the selected Sentinel at guid 87564.",
          "NEEDS the module package land/aq-hotload-pkg (7e1575b72 / d1283584e on 1181dev) BUILT AND DEPLOYED on the world it runs on: before it the C++ draw is rand() % 9 outside any LabRoll scope and the forced roll is never used (the premise on the buff then reads 'cannot judge'). A TW_LAB_TESTS build on both worlds (`.lab roll force`).",
          "The roll is forced once: the first-attacked Sentinel draws first (mob_anubisath_sentinel.cpp:221-247; rows script 1526441 step 2), its brethren draw the rest unforced. Windows from its attack start: 13 s and 26 s (mob_anubisath_sentinel.cpp Reset m_uiKnock_Timer = 13000 and the 13000 repeat; rows event 1526451 13000 / 13000 under condition 531088).",
          "UNVERIFIED (never run): the chat reply text of `.lab roll force` for the range 0-8; that the rows command PICK_FREE_BIT draws inside a LabRoll scope on w1 (Map.cpp:3493 opens one for scripts); that the knock-back of One does not delay the second cast past 30 s."])


TWINS_SCALE = "0.03"   # the hour becomes 108 s, the five-minute repeat 9 s
TWINS_SCALED = """[[scaled]]
what  = "Twins Berserk clock scale"
final = "1.0"
test  = "%s"
where = "cpp: conf mod-temple-of-ahnqiraj.Twins.BerserkScale (boss_twinemperors.cpp:95 ENRAGE_TIMER, :191-198, :319-325, :514-533)"
live  = { mark = "lv", expect = "Twins berserk scale %s" }
guard = { path = "modules/mod-temple-of-ahnqiraj/conf/mod-temple-of-ahnqiraj.conf.dist", line = "mod-temple-of-ahnqiraj.Twins.BerserkScale = 1.0" }""" % (TWINS_SCALE, TWINS_SCALE)


def twins_knob_read(name):
    return [Z.w(1.5), Z.pick(name, every=0.5, mx=16), Z.mark("lv"),
            Z.say(".npc aiinfo", "FALLBACK, a GM read: the live Berserk scale and clock of Emperor Vek'lor (the lab line of boss_twinemperors.cpp:191-198)"),
            Z.wait_for("chat", "Twins berserk scale", 8, after="lv"), Z.w(0.5), Z.mark("lve")]


def card_twins_berserk():
    """TE-U1: each Twin goes Berserk 26662 when its hour runs out and again every five minutes while the aura is off (boss_twinemperors.cpp:95, :514-533).
    tested-scaled: the conf knob Twins.BerserkScale = 0.03 makes the hour 108 s and the repeat 9 s; the card drops the first Berserk by `.unaura 26662`."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    b0, b1 = "aura+ 15276 26662", "aura+ 15275 26662"
    alt0, alt1 = ["spell 26662 by 15276", "start 26662 by 15276"], ["spell 26662 by 15275", "start 26662 by 15275"]
    a = Z.pull_boss(ent, name, guid) + twins_knob_read(name) + [
        Z.hold_until("trtA", 100), Z.mark("q"),
        Z.wait_for("wire", b0, 30, after="q", mk="b1", c="Vek'lor's first Berserk (108 s after the pull at scale 0.03); the mark is its line"),
        Z.pick(name, every=0.5, mx=16),
        Z.say(".unaura 26662", "FALLBACK, a GM command: Vek'lor's Berserk is taken off, so the scaled repeat (9 s) can cast it again (boss_twinemperors.cpp:516: no cast while the aura is on)"),
        Z.w(1), Z.mark("u1"), Z.w(13), Z.mark("e")]
    att = (Z.att(ent), "wire", "pw")
    c = [Z.prem_att(ent),
         Z.E("Twins berserk scale %s, timer 10" % TWINS_SCALE, "chat", after="lv", before="lve", mn=1, premise=True,
             quote="the scaled value is live: `.npc aiinfo` prints \"Twins berserk scale 0.03\" and a clock of 10x xxx ms right after the pull (the scaled hour is 107 999 ms); otherwise cannot judge: scaled value not live"),
         Z.F(b0, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=0, within=104, any_=[b1] + alt0 + alt1,
             quote="TE-U1: no Berserk 26662 on either Twin before 104 s (the scaled hour is 108 s)"),
         Z.E(b0, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=105, within=9, mn=1, any_=alt0,
             quote="TE-U1: Vek'lor goes Berserk 26662 when his scaled hour runs out, 108 s after the pull (to 114 s: the cast waits out a teleport's 2 s freeze, boss_twinemperors.cpp:97, :519)"),
         Z.E(b1, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=105, within=9, mn=1, any_=alt1,
             quote="TE-U1: Vek'nilash goes Berserk 26662 on his own clock, 108 s after the pull (each Twin's Aggro sets its own: boss_twinemperors.cpp:319-325)"),
         Z.E("aura- 15276 26662", "wire", after="b1", before="u1", mn=1, premise=True,
             quote="`.unaura 26662` took Vek'lor's Berserk off inside the scaled repeat; otherwise the repeat cannot be judged"),
         Z.F(b0, "wire", anchor=b0, anchor_log="wire", after="q", plus=1.5, within=5.5, any_=alt0,
             quote="TE-U1 repeat: no second Berserk on Vek'lor before 7 s after the first (the scaled five minutes are 9 s)"),
         Z.E(b0, "wire", anchor=b0, anchor_log="wire", after="q", plus=7.5, within=5.5, mn=1, any_=alt0,
             quote="TE-U1 repeat: with the aura off Vek'lor goes Berserk again when the scaled five minutes (9 s) run out (boss_twinemperors.cpp:523-527)")]
    fight = Z.Step("Fight", "The Twin Emperors fight One with the Berserk clock scaled to 0.03: Berserk at 108 s, and again 9 s later once it is taken off", a, c)
    card("aq-twins-berserk", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' Berserk (scaled clock)", Z.finish(st, [fight]), 215,
         ["SHEET row TE-U1. scaled = what: Twins Berserk clock scale, final: 1.0, test: 0.03, where: cpp (conf mod-temple-of-ahnqiraj.Twins.BerserkScale).",
          "QUEUE ON w2 ONLY (the C++ world), and only on a TW_LAB_TESTS build of the module package land/aq-hotload-pkg (7e1575b72 / d1283584e on 1181dev) BUILT AND DEPLOYED; before the run the lab operator sets `mod-temple-of-ahnqiraj.Twins.BerserkScale = 0.03` in the world's conf and reloads the config (the card cannot set it; the knob is read at each Twin's Aggro: boss_twinemperors.cpp:319-325). The rows world has no knob: its side is the card aq-twins-berserk-rows (lab-only scaled SQL on the events 1527541 / 1527641, run on w1).",
          "One is a god on a held melee (no GM hits: no bots, he is the only target). After the first Berserk the card takes it off Vek'lor alone with `.unaura 26662`; the timer of a Twin still Berserk when its repeat runs out wraps (EnrageTimer -= diff below zero, boss_twinemperors.cpp:529-532), which the evade's Reset clears (:244).",
          "RESTORE: the lab operator sets the knob back to 1.0 and reloads the config; the card aq-twins-berserk-final reads the final value live; then `trt scaled-restore <run-dir> --seen \"Twins Berserk clock scale=1.0\"`. Verdict flag: tested-scaled.",
          "lab = \"any\": the Twins' aiinfo line reads \"Twins berserk scale\", not \"timer scale\" (the judge's lab line), so lab = true would never be met; the scaled premise is the lab proof here.",
          "UNVERIFIED (never run): that the triggered self-cast writes an `aura+ 15276 26662` wire line (the wait and the windows read it; `spell` / `start` lines are the alternates of the windows only); the `aura-` line of `.unaura`; the chat text of the aiinfo line as printed (%.2f of 0.03)."])
    CARDS[-1].anylab = True
    CARDS[-1].scaled_toml = TWINS_SCALED


def card_twins_berserk_final():
    """TE-U1, the restore read of aq-twins-berserk: with the knob back at 1.0 the Twins' Berserk clock is the retail hour (boss_twinemperors.cpp:95)."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + twins_knob_read(name) + [Z.hold_until("trtA", 20), Z.mark("e")]
    att = (Z.att(ent), "wire", "pw")
    c = [Z.prem_att(ent),
         Z.E("Twins berserk scale", "chat", after="lv", before="lve", mn=1, premise=True,
             quote="the lab line of the Twins came (a TW_LAB_TESTS build of the package); otherwise cannot judge"),
         Z.E("Twins berserk scale 1.00, timer 359", "chat", after="lv", before="lve", mn=1,
             quote="TE-U1 restore: the final value is live: scale 1.00 and a clock of 359x xxx ms in the first 10 s after the pull (ENRAGE_TIMER = 60 * 60000, boss_twinemperors.cpp:95)"),
         Z.F("aura+ 15276 26662", "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=0, within=19,
             any_=["aura+ 15275 26662", "spell 26662 by 15276", "spell 26662 by 15275", "start 26662 by 15276", "start 26662 by 15275"],
             quote="TE-U1 restore: no Berserk 26662 in the first 19 s at the final value")]
    fight = Z.Step("Fight", "The Twin Emperors fight One for 20 s: the Berserk clock reads the retail hour", a, c)
    card("aq-twins-berserk-final", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' Berserk clock at its final value", Z.finish(st, [fight]), 110,
         ["SHEET row TE-U1, the restore read of the tested-scaled card aq-twins-berserk: run it on w2 after the lab operator set `mod-temple-of-ahnqiraj.Twins.BerserkScale` back to 1.0 and reloaded the config. A red here with \"scale 0.03\" in the chat means the test value is still live.",
          "QUEUE ON w2 ONLY, on the TW_LAB_TESTS build of the module package (the line is a lab line: boss_twinemperors.cpp:191-198). It reads the restored value back (`verifies_restore`), so the judge runs it while the scaled card's restore is pending and leaves the entry for `trt scaled-restore`.",
          "The full hour is not run (scaled-constant testing, DECISIONS A39); the number itself is the parity read of SHEET TE-U1."])
    CARDS[-1].verifies_restore = "Twins Berserk clock scale"
    CARDS[-1].anylab = True


TWINS_ROWS_EVENTS = "(1527541, 1527641)"
TWINS_ROWS_FINAL = "1527541 3600000 3600000 300000 300000 | 1527641 3600000 3600000 300000 300000"
TWINS_ROWS_TEST = "1527541 108000 108000 9000 9000 | 1527641 108000 108000 9000 9000"
TWINS_ROWS_CHECK = ("SELECT GROUP_CONCAT(CONCAT_WS(' ', id, event_param1, event_param2, event_param3, event_param4) ORDER BY id SEPARATOR ' | ') "
                    "FROM creature_ai_events WHERE id IN " + TWINS_ROWS_EVENTS)
TWINS_ROWS_NAME = "aq-twins-berserk-rows"
TWINS_ROWS_APPLY = """-- Written into this card's folder by aq_cards.py: the APPLY part is this file, the RESTORE part is aq-twins-berserk-rows.restore.sql,
-- the precondition SELECT is `check`/`expect` of the card's [[env.sql]]. Edit aq_cards.py, never this copy.
-- SCALED, LAB ONLY (DECISIONS A39, skill scaled-constant-testing; SHEET row TE-U1, rows side). Never into database_updates/, never into a d6 branch.
-- Apply to the LAB rows world only (mod-temple-of-ahnqiraj not loaded: w1), after the final temple_of_ahnqiraj_as_rows.sql.
-- scaled = what: Twins Berserk clock (rows), final: 3600000 / 300000, test: 108000 / 9000 (x0.03, as the C++ conf Twins.BerserkScale = 0.03), where: db
--   creature_ai_events 1527541 (Vek'nilash 15275) and 1527641 (Vek'lor 15276): params 1-2 the first Berserk (60 minutes), params 3-4 the repeat (5 minutes).
-- Not scaled: anything else of the Twins.
-- THE WORLD CACHES THE EVENTS: after the apply AND after the restore the world must `reload creature_ai_events` (console), and only creatures
-- that spawn afterwards take the rows. The card's Setup sends the reload before it hops into a fresh instance.

-- APPLY (before the run; idempotent), then the precondition SELECT, quoted in the verdict:
UPDATE `creature_ai_events` SET `event_param1` = 108000, `event_param2` = 108000, `event_param3` = 9000, `event_param4` = 9000 WHERE `id` = 1527541 AND `creature_id` = 15275;
UPDATE `creature_ai_events` SET `event_param1` = 108000, `event_param2` = 108000, `event_param3` = 9000, `event_param4` = 9000 WHERE `id` = 1527641 AND `creature_id` = 15276;

-- the lab overlay mark (trt B330): `.trace state` lists it in "overlays" until the RESTORE deletes it
CREATE TABLE IF NOT EXISTS `lab_overlay` (`name` VARCHAR(64) NOT NULL PRIMARY KEY, `applied` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP);
REPLACE INTO `lab_overlay` (`name`) VALUES ('aq-twins-berserk-rows');
"""
TWINS_ROWS_RESTORE = """-- RESTORE: the final values of the rows scaled by aq-twins-berserk-rows.sql, then `reload creature_ai_events` on the world (console).
UPDATE `creature_ai_events` SET `event_param1` = 3600000, `event_param2` = 3600000, `event_param3` = 300000, `event_param4` = 300000 WHERE `id` = 1527541 AND `creature_id` = 15275;
UPDATE `creature_ai_events` SET `event_param1` = 3600000, `event_param2` = 3600000, `event_param3` = 300000, `event_param4` = 300000 WHERE `id` = 1527641 AND `creature_id` = 15276;
DELETE FROM `lab_overlay` WHERE `name` = 'aq-twins-berserk-rows';
"""
TWINS_ROWS_ENV = """[[env.sql]]
file = "sql/aq-twins-berserk-rows.sql"
db = "world"
restore = "sql/aq-twins-berserk-rows.restore.sql"
check = %s
expect = %s""" % (Z.jstr(TWINS_ROWS_CHECK), Z.jstr(TWINS_ROWS_TEST))
TWINS_ROWS_SCALED = """[[scaled]]
what  = "Twins Berserk clock (rows): first 3600000, repeat 300000"
final = "3600000/300000"
test  = "108000/9000"
where = "db: creature_ai_events 1527541 and 1527641 params 1-4 (sql/aq-twins-berserk-rows.sql); the world must `reload creature_ai_events` after the apply and after the restore"
# the live value needs --scaled-proof at run time: the lab operator reads the two events back after the apply (the check SELECT of the order) and passes it; w1 is a shared attached world, trt refuses an [[env.sql]] on it"""
TWINS_ROWS_PRE = ["[preconditions]", 'modules_off = ["mod-temple-of-ahnqiraj"]      # the rows world: the C++ module is not loaded; the card never switches it', ""]


def twins_rows_setup(text, name, guid):
    st = setup(text, name, guid)
    st.actions = [Z.mark("rl"), Z.A({"console": "reload creature_ai_events"}, "FALLBACK, a console order: the world caches the events, the scaled rows count for the creatures that spawn after it"), Z.w(3)] + list(st.actions)
    return st


def card_twins_berserk_rows():
    """TE-U1, rows side: the same Berserk windows as aq-twins-berserk, scaled by SQL on the events 1527541 / 1527641 (108 s hour, 9 s repeat)."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = twins_rows_setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    b0, b1 = "aura+ 15276 26662", "aura+ 15275 26662"
    alt0, alt1 = ["spell 26662 by 15276", "start 26662 by 15276"], ["spell 26662 by 15275", "start 26662 by 15275"]
    a = Z.pull_boss(ent, name, guid) + [Z.w(1.5), Z.pick(name, every=0.5, mx=16),
        Z.hold_until("trtA", 100), Z.mark("q"),
        Z.wait_for("wire", b0, 30, after="q", mk="b1", c="Vek'lor's first Berserk (108 s after the pull at the scaled event); the mark is its line"),
        Z.pick(name, every=0.5, mx=16),
        Z.say(".unaura 26662", "FALLBACK, a GM command: Vek'lor's Berserk is taken off, so the scaled repeat (9 s) can cast it again (the rows' cast carries CF_AURA_NOT_PRESENT)"),
        Z.w(1), Z.mark("u1"), Z.w(13), Z.mark("e")]
    att = (Z.att(ent), "wire", "pw")
    c = [Z.prem_att(ent),
         Z.F(b0, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=0, within=104, any_=[b1] + alt0 + alt1,
             quote="TE-U1 rows: no Berserk 26662 on either Twin before 104 s (the scaled hour is 108 s)"),
         Z.E(b0, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=105, within=9, mn=1, any_=alt0,
             quote="TE-U1 rows: Vek'lor goes Berserk 26662 when his scaled hour runs out, 108 s after the pull (event 1527641 params 1-2; to 114 s as the C++ card)"),
         Z.E(b1, "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=105, within=9, mn=1, any_=alt1,
             quote="TE-U1 rows: Vek'nilash goes Berserk 26662 on his own clock, 108 s after the pull (event 1527541 params 1-2)"),
         Z.E("aura- 15276 26662", "wire", after="b1", before="u1", mn=1, premise=True,
             quote="`.unaura 26662` took Vek'lor's Berserk off inside the scaled repeat; otherwise the repeat cannot be judged"),
         Z.F(b0, "wire", anchor=b0, anchor_log="wire", after="q", plus=1.5, within=5.5, any_=alt0,
             quote="TE-U1 rows repeat: no second Berserk on Vek'lor before 7 s after the first (the scaled five minutes are 9 s: event 1527641 params 3-4)"),
         Z.E(b0, "wire", anchor=b0, anchor_log="wire", after="q", plus=7.5, within=5.5, mn=1, any_=alt0,
             quote="TE-U1 rows repeat: with the aura off Vek'lor goes Berserk again when the scaled five minutes (9 s) run out")]
    fight = Z.Step("Fight", "The Twin Emperors fight One with the Berserk events scaled to 108 s / 9 s: Berserk at 108 s, and again 9 s later once it is taken off", a, c)
    card(TWINS_ROWS_NAME, "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' Berserk, the rows (tested-scaled events 1527541 / 1527641)", Z.finish(st, [fight]), 215,
         ["SHEET row TE-U1, rows side. scaled = what: Twins Berserk clock (rows), final: 3600000 / 300000, test: 108000 / 9000, where: db (creature_ai_events 1527541, 1527641 params 1-4; sql/aq-twins-berserk-rows.sql).",
          "QUEUE ON w1 ONLY (the rows world, mod-temple-of-ahnqiraj not loaded). w1 is a shared attached world, so trt refuses an [[env.sql]] here (q1045): the lab operator applies sql/aq-twins-berserk-rows.sql before the run, reads the two events back (the --scaled-proof) and sends `reload creature_ai_events`, and after the run applies sql/aq-twins-berserk-rows.restore.sql and reloads again. The card's Setup sends the reload too. Queue it with --timeout 545 or more.",
          "The windows are those of the C++ card aq-twins-berserk (w2, conf knob 0.03), so the two worlds are compared on the same numbers: 108 s, 9 s. One is a god on a held melee, the first Berserk is taken off Vek'lor alone with `.unaura 26662`.",
          "UNVERIFIED (never run): that the rows' triggered self-cast (script 1527641, command 15, flags 34) writes an `aura+ 15276 26662` wire line (the windows read it, `spell`/`start` lines are alternates); that `reload creature_ai_events` from the console before the hop is taken by the Twins of the new instance; that the timer event starts at the Twin's combat start like the C++ Aggro."])
    CARDS[-1].timeout = 545   # the card asks 538 s: the queue's --timeout must be at least that
    CARDS[-1].scaled_toml = TWINS_ROWS_SCALED
    CARDS[-1].preconditions = TWINS_ROWS_PRE
    CARDS[-1].sql_files = {"aq-twins-berserk-rows.sql": TWINS_ROWS_APPLY, "aq-twins-berserk-rows.restore.sql": TWINS_ROWS_RESTORE}


def card_twins_berserk_rows_final():
    """TE-U1, rows side, the restore read: after the restore and a reload the first Berserk is the retail hour: nothing in the first 19 s of a fresh fight."""
    name, ent, guid = "Emperor Vek'lor", 15276, 88077
    st = twins_rows_setup("Setup: a new instance at Emperor Vek'lor, selected", name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(1.5), Z.pick(name, every=0.5, mx=16), Z.hold_until("trtA", 20), Z.mark("e")]
    att = (Z.att(ent), "wire", "pw")
    c = [Z.prem_att(ent),
         Z.F("aura+ 15276 26662", "wire", anchor=att[0], anchor_log=att[1], after=att[2], plus=0, within=19,
             any_=["aura+ 15275 26662", "spell 26662 by 15276", "spell 26662 by 15275", "start 26662 by 15276", "start 26662 by 15275"],
             quote="TE-U1 rows restore: no Berserk 26662 in the first 19 s at the final value (a scaled value would be 108 s, so this does not tell scaled from final: the number itself is the lab operator readback of the events)")]
    fight = Z.Step("Fight", "The Twin Emperors fight One for 20 s: no Berserk at the restored values", a, c)
    card(TWINS_ROWS_NAME + "-final", "Twin-Emperors", "Temple of Ahn'Qiraj: the Twin Emperors' Berserk, the rows at their final value", Z.finish(st, [fight]), 110,
         ["SHEET row TE-U1, rows side, the restore read of aq-twins-berserk-rows: run it on w1 after the restore AND a `reload creature_ai_events`. The proof of the restore is the lab operator' readback of the events 1527541 / 1527641 (3600000 3600000 300000 300000 each); this card only plays a fresh fight at them.",
          "While the scaled card's restore is pending on the world the judge refuses other cards: this one is the restore read, so it is played with `--ignore-pending-restore` (UNVERIFIED that the ledger takes it so)."])
    CARDS[-1].preconditions = TWINS_ROWS_PRE


def build():
    card_ouro_spawner_probe()
    card_viscidus_home()
    card_viscidus_globs()
    card_viscidus_toxin()
    card_trio_leash()
    card_trio_respawn()
    card_trio_kri_death()
    card_trio_yauj_brood()
    card_trio_yauj_heal()
    card_trio_vem_vengeance()
    card_trio_last_death()
    card_trio_vem_charge()
    card_ouro_mounds()
    card_ouro_timer()
    card_ouro_slot()
    card_ouro_fail_spawner()
    card_ouro_rupture()
    card_twins_fight()
    card_twins_cadence()
    card_twins_swap_in_combat()
    card_ouro_enrage()
    card_ouro_cycle()
    card_ouro_timers()
    card_trio_timers()
    card_fankriss_worms()
    card_fankriss_hatchling_cap()
    card_fankriss_hatchlings()
    card_fankriss_webs()
    card_trio_yauj_tongues()
    card_viscidus_freeze()
    card_slot("aq-skeram-slot", "Skeram", "The Prophet Skeram", 15263, 88075, 0, "SK-M8/SK-M9", "boss_skeram.cpp:133-178, instance_temple_of_ahnqiraj.cpp:342-347", yell=True, gate=21785, aggro_yell=True)
    card_skeram_imagedeath()
    card_skeram_truefulfillment()
    card_skeram_threatwipe()
    card_sartura_swing_after_whirl()
    card_sartura_victims()
    card_sartura_cleave_hold()
    card_slot("aq-sartura-slot", "Sartura", "Battleguard Sartura", 15516, 87648, 1, "SA-M7", "boss_sartura.cpp:116-136", yell=True)
    card_slot("aq-twins-slot", "Twin-Emperors", "Emperor Vek'lor", 15276, 88077, 4, "TE-M9", "boss_twinemperors.cpp:587, :733; instance_temple_of_ahnqiraj.cpp:374-390")   # slot 4; the entrance door has no spawn guid known here, so only the slot is read
    card_twins_doors()
    card_twins_leash()
    card_temple_triggers()
    card_slot("aq-fankriss-slot", "Fankriss", "Fankriss the Unyielding", 15510, 87911, 2, "FK-M8", "boss_fankriss.cpp:205-220")
    card_phase("aq-sartura-enrage", "Sartura", "Battleguard Sartura", 15516, 87648, 19.5, "SA-M4", 8269, "boss_sartura.cpp:235-241", None, None)
    card_phase("aq-huhuran-berserk", "Huhuran", "Princess Huhuran", 15509, 88014, 29.5, "HU-M5", 26068, "temple_of_ahnqiraj_huhuran.cpp:130-139", "berserker rage", "the berserk emote below 30 % (HU-E1: the emote and the flag come only after the Berserk cast succeeds, a refused cast is retried every update; the cast 26068 and the emote are both judged, cite temple_of_ahnqiraj_huhuran.cpp:129-138)",
              after_forbids=[("alive", "spell 26050 by 15509", "wire", "HU-M5 (live window, 30..50 s after the berserk): she still casts Acid Spit 26050, so the two forbids below are decisive; otherwise cannot judge"),
                             ("forbid", "start 26180 by 15509", "wire", "HU-M5/HU-M2: no Wyvern Sting 26180 after the berserk (not even a cast that misses; temple_of_ahnqiraj_huhuran.cpp:130-139; the old a29w1's forbid)"),
                             ("forbid", "killing frenzy", "chat", "HU-M5/HU-M1: no Frenzy after the berserk (the emote `killing frenzy`; the old a29w1's forbid)")])
    card_slot("aq-huhuran-slot", "Huhuran", "Princess Huhuran", 15509, 88014, 3, "HU-M6", "instance_temple_of_ahnqiraj.cpp:367-372", gate=21783, gate_note="")
    card_phase("aq-sentinel-enrage", "_trash", "Anubisath Sentinel", 15264, 87564, 29.5, "TR-M1", 24318, "mob_anubisath_sentinel.cpp:333-340", "enraged", "the enrage emote (text -1000003, mob_anubisath_sentinel.cpp:337)")
    card_sentinel_transfer()
    card_sentinel_chunk()
    card_guardian_charge()
    card_sentinel_pair()
    card_mindslayer_death()
    card_twins_shared_health()
    card_boss("aq-mindslayer-timers", "_trash", "Qiraji Mindslayer", 15246, 93766, 36, [
        ("TR-U1 Mind Flay 26044 at a random player, first at 5..20 s", 26044, 4, 21, "temple_of_ahnqiraj_mindslayer.cpp:Reset, UpdateAI"),
        ("TR-U1 Mind Blast 26048 at the top-aggro player, first at 12..32 s", 26048, 11, 33, "temple_of_ahnqiraj_mindslayer.cpp:Reset, UpdateAI")],
        ["SHEET row TR-U1. Insanity 26079 (first 5..60 s) is not read: its window is longer than the hold. The death cast 26049 on the nearest player is read by the old a29w2 flat only."])
    card_phase("aq-guardian-frenzy", "_trash", "Vekniss Guardian", 15233, 87618, 29.5, "TR-M3", 8599, "boss_sartura.cpp:562-569", "goes into a frenzy", "the frenzy emote below 30 % (text 10645; rows: legacy rule 1523302, text 1191)")
    for b in BOSSES:
        card_boss(*b)
    card_cthun_claw(after_grab=True)
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_eye_beam()
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_eye_pull()
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_eye_tentacle()
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_eye_ring()
    CARDS[-1].anylab = True
    card_cthun_weakness()
    CARDS[-1].anylab = True
    card_cthun_whisper()
    CARDS[-1].anylab = True
    card_cthun_transition()
    CARDS[-1].anylab = True
    card_cthun_punt()
    CARDS[-1].anylab = True   # the C++ world prints "CThun timer scale 1.00" in .npc aiinfo (q949 w2: lab=false refused the card)
    card_cthun_stomach_exit_spread()
    CARDS[-1].anylab = True   # the C++ world prints "CThun timer scale 1.00" in .npc aiinfo (q949 w2: lab=false refused the card)
    card_cthun_grasp_gone()
    CARDS[-1].anylab = True   # the C++ world prints "CThun timer scale 1.00" in .npc aiinfo (q949 w2: lab=false refused the card)
    CARDS[-1].anylab = True
    card_cthun_claw_hamstring()
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_claw_taunt()
    CARDS[-1].anylab = True   # q833 w2: the C++ world prints "CThun timer scale 1.00" in .npc aiinfo; lab=false read it as a lab build and refused the card
    card_cthun_claw_taunt_two()
    CARDS[-1].anylab = True
    card_sentinel_knockaway()
    card_twins_berserk()
    card_twins_berserk_final()
    card_twins_berserk_rows()
    card_twins_berserk_rows_final()
    card_eradicator_drain()
    card_huhuran_volley()
    card_vekniss_impale()
    card_twins_bugs_death()
    card_cthun_wipe()
    card_cthun_stomach_god()
    card_skeram_explosion()
    card_skeram_two_melee()
    card_skeram_earthshock()
    card_sartura_hardenrage()
    card_twins_swap()
    card_twins_swap_cadence()
    card_twins_healbrother()
    card_twins_doubleattack()
    card_skeram_images()
    card_skeram_images_alone()


def main():
    build()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), Z.with_teardown(render(c)))
        for fn, txt in c.sql_files.items():
            put(os.path.join(HERE, c.group, c.cid, "sql", fn), txt)
    if "--map" in sys.argv:
        update_map()
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:" + "".join("\n  " + d for d in DIRTY))
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
        import subprocess
        r = subprocess.call([sys.executable, "-I", os.path.join(HERE, "aq_table_check.py")])
        if r:
            print("aq_table_check: DIFF rows against the C++")
            sys.exit(r)
    else:
        print("wrote %d cards, changed %d" % (len(CARDS), len(DIRTY)))


if __name__ == "__main__":
    main()
