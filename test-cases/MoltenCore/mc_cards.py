"""Molten Core cards, the ZG way: one card per boss, generated, never hand edited.

Edit this script and run it again, never a card.toml:  python test-cases/MoltenCore/mc_cards.py [--check] [--map]
Spec: test-cases/MoltenCore/SHEET.md (mechanic rows M/E/U/P). C++ tables: sheet-prep/molten-core/<boss>-cpp.md.
Uses the ZG generator's helpers (test-cases/ZulGurub/zg_cards.py). Engine mechanics layer 1 proved (docs/layer1-engine-case-table.md) are not re-proved.
These cards need no lab aid: the GM hops to the boss in a fresh instance and pulls him (`.lab instance done` for map 409 is a later package).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "ZulGurub"))
import zg_cards as Z  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
GENERATED_BY = "core:test-cases/MoltenCore/mc_cards.py"
DUNGEON = "MoltenCore"
DISPLAY = "Molten Core"
RELEASE = "the release named on the day of the run (the TC line is written then)"
DIRTY = []
CARDS = []

Z.UNBIND = ".instance unbind 409"
STREET = ".go xyz -7527 -1225 285.73 0"        # outside Blackrock Spire's lair door, leaves any instance
TRASH = ("the card plays in a fresh instance at its boss; nothing is killed first: the boss's own pack joins the pull and One is a god, "
         "the card reads the boss's casts only")


def to_outside(pre_out=()):
    return list(pre_out) + [Z.say(STREET, "FALLBACK, setup: out of any instance (the street hop)"), Z.w(6),
            Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"),
            Z.w(2), Z.mark("ub"), Z.say(Z.UNBIND, "FALLBACK, setup: the next entry is a new instance"),
            Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


TRACE_SETUP = [Z.say(".trace mark setup", "FALLBACK, a GM read: the server names this instance's trace file, so the harvest finds a trace of map 409 (its `.go xyz` map is 0)"), Z.w(1)]


def setup(text, name, guid, trace=False, hop=None, extra=()):
    a = (Z.start_acts() + to_outside() + ([hop] if hop else Z.hop_to(guid, "into a fresh instance at %s's spot" % name))
         + (TRACE_SETUP if trace else []) + Z.ai_read(name))
    return Z.setup_step(text, a, Z.ai_checks(name) + list(extra))


class C:
    def __init__(self, cid, group, title, steps, est, header, lead="One", companion=None):
        self.cid, self.group, self.title, self.steps, self.est, self.header = cid, group, title, steps, est, header
        self.lead, self.companion = lead, companion or []
        self.setup_extra = None
        self.raid = False
        self.timeout = Z.timeout_of(est)


def card(*a, **k):
    CARDS.append(C(*a, **k))


def spell(i, ent):
    return "start %d by %d " % (i, ent)


# (card id, group, name, entry, guid, hold seconds, [(row, spell, lo, hi, quote, extra any_ or None)], header lines)
BOSSES = [
    ("mc-lucifron-timers", "Lucifron", "Lucifron", 12118, 56605, 42, [
        ("L-M1 Impending Doom 19702: first at 10 s", 19702, 9, 12, "boss_lucifron.cpp:76-83, rows:L188", None),
        ("L-M1 Impending Doom 19702: again 20 s later (30 s)", 19702, 29, 32.5, "boss_lucifron.cpp:76-83", None),
        ("L-M2 Lucifron's Curse 19703: first at 20 s", 19703, 19, 22, "boss_lucifron.cpp:84-91, rows:L189", None),
        ("L-M2 Lucifron's Curse 19703: again 15 s later (35 s)", 19703, 34, 37.5, "boss_lucifron.cpp:84-91", None),
        ("L-M3 Shadow Shock 19460 at the attacker: first at 6 s", 19460, 5, 8, "boss_lucifron.cpp:92-98, rows:L190", None)],
     ["SHEET rows L-M1..L-M3 (the timers). L-E1 (the C++ loses Shadow Shock after one refusal, the rows keep it, D10) is a known delta and is not judged here; one GM target means no refusal.",
      "Not here: slot writes L-M4 and the zone pulse L-U1 (a later card with the chat reads)."]),
    ("mc-magmadar-timers", "Magmadar", "Magmadar", 11982, 56683, 52, [
        ("MG-M3 Panic 19408 on the victim: first at 10 s", 19408, 9, 12.5, "boss_magmadar.cpp:97-103, rows:L197", None),
        ("MG-M2 Frenzy 19451: first at 15 s", 19451, 14, 17.5, "boss_magmadar.cpp:85-94, rows:L196", None),
        ("MG-M4/M5 a Lava Bomb: 19411 on a player without mana (first at 12 s) or 20474 on one with mana (first at 18 s)", 19411, 11, 21, "boss_magmadar.cpp:106-137, rows:L198-199", [spell(20474, 11982)]),
        ("MG-M2 Frenzy 19451: again 15..20 s later (30..35 s)", 19451, 29, 37.5, "boss_magmadar.cpp:85-94", None),
        ("MG-M3 Panic 19408: again 30..35 s later (40..45 s)", 19408, 39, 47, "boss_magmadar.cpp:97-103", None)],
     ["SHEET rows MG-M2, MG-M3, MG-M4/M5 (the bomb is read as either spell: One's mana decides which one the target filter allows).",
      "Not here: Magma Spit on himself (MG-M1, a spawn / evade aura), the 800 ms look (MG-M6), slot writes (MG-M7)."]),
    ("mc-gehennas-timers", "Gehennas", "Gehennas", 12259, 56737, 44, [
        ("GH-M3 Shadow Bolt 19728 at the attacker: first at 3..6 s", 19728, 2.5, 7.5, "boss_gehennas.cpp:102-108, rows:L205", None),
        ("GH-M4 Shadow Bolt 19729 at the victim: first at 3..6 s", 19729, 2.5, 7.5, "boss_gehennas.cpp:111-117, rows:L206", None),
        ("GH-M2 Gehennas' Curse 19716: first at 5..10 s", 19716, 4.5, 11, "boss_gehennas.cpp:93-99, rows:L204", None),
        ("GH-M1 Rain of Fire 19717 at the attacker: first at 6..12 s", 19717, 5.5, 13, "boss_gehennas.cpp:84-90, rows:L203", None),
        ("GH-M2 Gehennas' Curse 19716: again 25..30 s later (30..40 s)", 19716, 29.5, 41.5, "boss_gehennas.cpp:93-99", None)],
     ["SHEET rows GH-M1..GH-M4 (first casts and the curse's repeat); the bolts and the rain repeat every 3..6 / 6..12 s and are covered by their first cast.",
      "Not here: slot writes GH-M5 and the zone pulse GH-U1 (a later card with the chat reads)."]),
    ("mc-garr-timers", "Garr", "Garr", 12057, 56609, 40, [
        ("G-M2 Magma Shackles 19496: first at 10 s", 19496, 9, 12.5, "boss_garr.cpp:147-153, rows:L227", None),
        ("G-M1 Antimagic Pulse 19492: first at 15 s", 19492, 14, 17.5, "boss_garr.cpp:139-145, rows:L226", None),
        ("G-M2 Magma Shackles 19496: again 15 s later (25 s)", 19496, 24, 27.5, "boss_garr.cpp:147-153", None),
        ("G-M1 Antimagic Pulse 19492: again 20 s later (35 s)", 19492, 34, 37.5, "boss_garr.cpp:139-145", None)],
     ["SHEET rows G-M1, G-M2. A fresh instance: slot 4 is not DONE, so Garr fights (never `.lab instance done 4` here: G-E2, no Garr with slot 4 DONE).",
      "Not here: the explosion at 6 min (G-U1, a scaled-constant row), the Firesworn rows (G-M3..G-M7: their own card)."]),
    ("mc-geddon-timers", "Baron-Geddon", "Baron Geddon", 12056, 56655, 50, [
        ("BG-M1 Ignite Mana 19659: first at 10..15 s", 19659, 9, 16.5, "boss_baron_geddon.cpp:140-146, rows:L350", None),
        ("BG-M2 Living Bomb 20475 at a player: first at 15..20 s", 20475, 14, 21.5, "boss_baron_geddon.cpp:108-122, rows:L351", None),
        ("BG-M3 Inferno 19695: first at 18..24 s", 19695, 17, 25.5, "boss_baron_geddon.cpp:148-198, rows:L352", None)],
     ["SHEET rows BG-M1..BG-M3 (the first casts; the Inferno's ticks and root are a later card). Armageddon is its own card (mc-geddon-armageddon)."]),
    ("mc-shazzrah-timers", "Shazzrah", "Shazzrah", 12264, 56608, 38, [
        ("S-M1 Arcane Explosion 19712: first at 2 s", 19712, 1, 4.5, "boss_shazzrah.cpp:86-91, rows:L210", None),
        ("S-M3 Deaden Magic 19714: first at 5 s", 19714, 4, 7.5, "boss_shazzrah.cpp:102-107, rows:L212", None),
        ("S-M2 Shazzrah's Curse 19713: first at 10 s", 19713, 9, 12, "boss_shazzrah.cpp:94-99, rows:L211", None),
        ("S-M4 Counterspell 19715: first at 15 s", 19715, 14, 17.5, "boss_shazzrah.cpp:110-115, rows:L213", None),
        ("S-M5 Blink to a player, first at 25..30 s: the triggered gate dummy 23138 shows on the wire as its effect `spell 23139 ... hit on player` (r525, both worlds)", "spell 23139 by 12264", 24, 31.5, "boss_shazzrah.cpp:118-134, rows:L413", [spell(23138, 12264), "spell 23138 by 12264"])],
     ["SHEET rows S-M1..S-M5 (first casts). The blink's threat wipe (rows:L796) needs two players and is not read here."]),
    ("mc-sulfuron-timers", "Sulfuron", "Sulfuron Harbinger", 12098, 56677, 40, [
        ("SU-M3 Flame Spear 19781 at an attacker: first at 2 s", 19781, 1, 4.5, "boss_sulfuron_harbinger.cpp:125-134, rows:L220", None),
        ("SU-M2 Knockdown 19780: first at 6 s", 19780, 5, 8.5, "boss_sulfuron_harbinger.cpp:117-123, rows:L219", None),
        ("SU-M4 Dark Strike 19777: first at 10 s; the fixed C++ casts it triggered (instant): `spell 19777 by 12098 hit on player` and no `start` (r537), the rows keep a `start` line", "spell 19777 by 12098", 9, 12.5, "boss_sulfuron_harbinger.cpp:136-142, rows:L221", [spell(19777, 12098)]),
        ("SU-M4 Dark Strike 19777: again 15..18 s later (25..28 s)", "spell 19777 by 12098", 24, 29.5, "boss_sulfuron_harbinger.cpp:136-142", [spell(19777, 12098)]),
        ("SU-M5 Inspire 19779: first at 13 s", 19779, 12, 15.5, "boss_sulfuron_harbinger.cpp:94-115, rows:L222", None),
        ("SU-M1 Demoralizing Shout 19778: first at 15 s", 19778, 14, 17.5, "boss_sulfuron_harbinger.cpp:86-92, rows:L218", None)],
     ["SHEET rows SU-M1..SU-M5 (first casts). The Inspire target order (priest first in the C++, himself first in the rows, B65 / SU-E1) is a known delta: the card reads only that he casts 19779."]),
    ("mc-golemagg-timers", "Golemagg", "Golemagg the Incinerator", 11988, 56684, 18, [
        ("GO-M1 Pyroblast 20228 at an attacker: first at 7 s", 20228, 6, 9.5, "boss_golemagg.cpp:106-115, rows:L237", None),
        ("GO-M2 Golemagg's Trust 20553: first at 10 s", 20553, 9, 12, "boss_golemagg.cpp:124-129, rows:L238", None),
        ("GO-M8 a Core Rager's Mangle 19820: first at 7 s of its fight (the ragers join Golemagg's pull)", (19820, 11672), 6, 11, "boss_golemagg.cpp:233-239, rows:L245", None)],
     ["SHEET rows GO-M1, GO-M2 and GO-M8's Mangle (first casts; the Core Ragers' `start 19820 by 11672` is read from any rager). Enrage (GO-M3) is the health-gate card mc-golemagg-enrage; Earthquake (GO-M4) is not read yet."]),
]


def card_boss(cid, group, name, ent, guid, hold, wins, header):
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent)]
    for quote, sp, lo, hi, cite, alt in wins:
        kw = {"any_": alt} if alt else {}
        sp, who = sp if isinstance(sp, tuple) else (sp, ent)
        txt = sp if isinstance(sp, str) else spell(sp, who)
        c.append(Z.W(tl, txt, lo, hi, "%s (%s)" % (quote, cite), **kw))
    tl.m(hold)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "%s fights One: the first casts at their first times and the repeats" % name, a, c)
    card(cid, group, "Molten Core: %s's timers" % name, Z.finish(st, [fight]), hold + 75,
         ["Layer 3: the boss's own rows only (spell ids, first and repeat times, target rule); engine mechanics are layer 1. No lab aid: the GM hops to the boss in a fresh instance.",
          "One is a god and the keep hold hits the boss a little every second so One stays his victim (the keep hold of the ZG cards)."] + header)


# ---------------------------------------------------------------- the lab aid proof (230's `.lab instance done` for map 409)
AID = [  # (slot, name, boss guid): the eight bosses, in the order the aid writes them
    (7, "Lucifron", 56605), (6, "Gehennas", 56737), (5, "Magmadar", 56683), (4, "Garr", 56609),
    (3, "Golemagg the Incinerator", 56684), (2, "Shazzrah", 56608), (1, "Baron Geddon", 56655), (0, "Sulfuron Harbinger", 56677)]
DOMO_SPOT = ".go xyz 758.089 -1176.71 -118.64 409"


def here(name, mk):
    n = Z.esc(name)
    return Z.lua("ClearTarget() TargetByName('%s', true) return '%s=' .. (UnitName('target') == '%s' and 'yes' or 'no')" % (n, n, n),
                 "a fresh exact-name pick of %s from where One stands" % name)


def card_lab_aid():
    st = setup("Setup: a new instance at Lucifron, selected", "Lucifron", 56605)
    a, c = [], []
    for slot, name, guid in AID:
        if slot != 7:
            a += Z.hop_to(guid, "One (GM) at %s's live spot" % name)
        a += [Z.w(1), Z.mark("b%d" % slot), here(name, "b%d" % slot), Z.w(1), Z.mark("d%d" % slot),
              Z.say(".lab instance done %d" % slot, "FALLBACK, a lab aid: slot %d (%s) is written DONE, the boss and his adds leave" % (slot, name)), Z.w(5),
              Z.mark("a%d" % slot), here(name, "a%d" % slot), Z.w(1), Z.mark("z%d" % slot)]
        c += [Z.E("%s=yes" % name, "lua", after="b%d" % slot, before="d%d" % slot, mn=1, premise=True,
                  quote="%s stands at his spot before the aid (a fresh instance); otherwise the aid's removal cannot be judged" % name),
              Z.E("encounter %d: state 0 -> 3 (DONE)" % slot, "chat", after="d%d" % slot, within=6, mn=1,
                  quote="`.lab instance done %d` answered `Instance encounter %d: state 0 -> 3 (DONE)` (230's aid, the module world and the rows world alike)" % (slot, slot)),
              Z.F("does not offer", "chat", after="d%d" % slot, within=6, premise=True,
                  quote="the instance offers `.lab instance done %d` (TW_LAB_TESTS build, module loaded, One inside 409); otherwise cannot judge" % slot),
              Z.E("%s=no" % name, "lua", after="a%d" % slot, before="z%d" % slot, mn=1,
                  quote="`.lab instance done %d` removed %s (and his own adds) without a kill" % (slot, name))]
    s1 = Z.Step("Eight", "The eight bosses, one `.lab instance done N` each at the boss's spot: DONE written, the boss gone", a, c)
    d = [Z.say(DOMO_SPOT, "FALLBACK, One (GM) at the Majordomo's lair spot"), Z.w(8), Z.mark("db"), here("Majordomo Executus", "db"), Z.w(1),
         Z.mark("d23"), Z.say(".lab instance done 23", "FALLBACK, a lab aid: Majordomo is called at his spot, as the seventh douse does"), Z.w(6),
         Z.mark("da"), here("Majordomo Executus", "da"), Z.w(1), Z.mark("dz")]
    cd = [Z.E("Majordomo Executus=no", "lua", after="db", before="d23", mn=1, premise=True,
              quote="no Majordomo stands before `done 23` (done 0..7 never summons him); otherwise cannot judge"),
          Z.E("Majordomo Executus=yes", "lua", after="da", before="dz", mn=1,
              quote="`.lab instance done 23` called Majordomo Executus at 758.089,-1176.71,-118.64 (230: the module's own call, the rows' script 4099023)")]
    s2 = Z.Step("Domo", "`.lab instance done 23` calls Majordomo Executus", d, cd)
    card("mc-lab-aid-proof", "Lab-aid", "Molten Core: the .lab instance done aid", Z.finish(st, [s1, s2]), 230,
         ["Proof of 230's lab aid for map 409 on both worlds (w2 module, w1 rows): done 7..0 each answer `state 0 -> 3 (DONE)` and remove the boss; done 23 calls Majordomo Executus.",
          "Not judged: the rune circles that done 0..6 douse (no wire or chat line) and Majordomo's gossip (it needs his eight adds dead first: mc-majordomo-adds / -gossip).",
          "The order is Lucifron first (the Setup hop), then each boss's own spot; every boss is pulled by nothing, so no fight starts."])


# ---------------------------------------------------------------- Majordomo Executus and Ragnaros (230's `.lab instance done 23` calls Majordomo)
DOMO, DOMO_E, RAG, RAG_E = "Majordomo Executus", 12018, "Ragnaros", 11502
RAG_SWING = "melee by 11502 on player "     # the swing at a player: the vmangos port sends no attack start when he engages after the emerge
RAG_ATT = "attack start by 11502 on player ["      # on a player only: the C++ first attacks Majordomo (the kill), the rows do not
RAG_LAIR = ".go xyz 847.103 -816.153 -229.775 409"        # where the friendly Majordomo of the gossip stands (boss_majordomo_executus.cpp:271-278)
DOMO_NOTE = ("Majordomo is called by `.lab instance done 23` (230's aid, proven by mc-lab-aid-proof): a fresh instance, One hops to the lair spot 758.089,-1176.71 and says it; "
             "the bosses before him are not touched (their rooms are far away and One is a god).")


def domo_setup(text):
    a = Z.start_acts() + to_outside() + Z.hop_to(56605, "into a fresh instance (Lucifron's spot, then the lair)")
    a += [Z.say(DOMO_SPOT, "FALLBACK, setup: One (GM) at the Majordomo's lair spot"), Z.w(8), Z.mark("d23"),
          Z.say(".lab instance done 23", "FALLBACK, a lab aid: Majordomo Executus is called at his spot, as the seventh douse does"), Z.w(8)]
    a += Z.ai_read(DOMO)
    chk = [Z.F("does not offer", "chat", after="d23", within=8, premise=True,
               quote="the instance offers `.lab instance done 23` (TW_LAB_TESTS build, module loaded, One inside 409); otherwise cannot judge")] + Z.ai_checks(DOMO)
    return Z.setup_step(text, a, chk)


def clear_adds(mk):
    """The raid kills Majordomo's eight adds, one GM hit per unit, Majordomo himself spared: a tab pass (TargetNearestEnemy never picks a corpse);
    it ends after six ticks in a row with nothing living to hit."""
    tab = ("if trtAK == 1 then trtAK = 0 "
           "if UnitExists('target') and not UnitIsDead('target') and UnitCanAttack('player', 'target') and UnitName('target') ~= '%s' "
           "then trtAE = 0 SendChatMessage('%s', 'SAY') else trtAE = trtAE + 1 end return trtAE >= 6 end "
           "trtAK = 1 TargetNearestEnemy() return false") % (DOMO, Z.GM_KILL)
    return [Z.lua("trtAK = 0 trtAE = 0 ClearTarget() return 'adds'", "the clear's counters"), Z.mark(mk),
            Z.until(tab, every=0.6, mx=120, c="FALLBACK: the raid kills the eight adds, one GM hit per unit (the raid's damage), Majordomo spared; the pass ends when nothing living is left to hit")]


def domo_defeat():
    """pull, kill the adds, wait for the defeat yell: Majordomo friendly (boss_majordomo_executus.cpp:205-217)"""
    return (Z.pull_boss(DOMO_E, DOMO, None) + Z.stop_melee() + [Z.w(2)] + clear_adds("k0") +
            [Z.wait_for("chat", "I submit", 30, after="k0", mk="df", c="the last add's death: his defeat yell"), Z.w(2), Z.mark("k1")])


def card_domo_timers():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    a = Z.pull_boss(DOMO_E, DOMO, None)
    tl = Z.TL("trtA", "t", anchor=(Z.att(DOMO_E), "wire", "pw"), keep=DOMO)
    c = [Z.prem_att(DOMO_E)]
    refl = ["aura+ 12018 20619", "spell 21075 by 12018", "aura+ 12018 21075"]
    c += [Z.W(tl, spell(20229, DOMO_E), 9, 12.5, "MJ-M7 Blast Wave 20229: first at 10 s (boss_majordomo_executus.cpp:406-412, rows:L305)"),
          Z.W(tl, spell(20618, DOMO_E), 9, 31.5, "MJ-M8 Teleport 20618 at his victim: first at 10..30 s, one a player (boss_majordomo_executus.cpp:414-429, rows:L306)", any_=["spell 20618 by 12018"]),
          Z.W(tl, "spell 20619 by 12018", 29, 32.5, "MJ-M6 Magic Reflection 20619 or Damage Shield 21075 (triggered, so a launch or aura line, no start): first at 30 s (boss_majordomo_executus.cpp:395-403, rows:L304)", any_=refl),
          Z.W(tl, spell(20229, DOMO_E), 19, 23, "MJ-M7 Blast Wave 20229: again 10 s later (20 s)")]
    tl.m(36)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Majordomo fights One: the first casts at their first times", a, c)
    card("mc-majordomo-timers", "Majordomo", "Molten Core: Majordomo Executus's timers", Z.finish(st, [fight]), 210,
         ["SHEET rows MJ-M6, MJ-M7, MJ-M8 (first casts). " + DOMO_NOTE,
          "One is a god and the keep hold hits Majordomo a little every second; the eight adds join the pull and are not read here. The second Teleport timer (a random target, MJ-U1) needs two players: U."])


def card_domo_gate():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    card_gate("mc-majordomo-gate", "Majordomo", DOMO, DOMO_E, None,
              [(49000, 2000, spell(20620, DOMO_E), ["spell 20620 by 12018", "aura+ 12018 20620"], "MJ-M5 Aegis 20620 below 50 % (boss_majordomo_executus.cpp:391-392, rows:L303)")],
              ["SHEET row MJ-M5. " + DOMO_NOTE], est=130, st=st, pull=Z.pull_boss(DOMO_E, DOMO, None))


def card_domo_adds():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    a = Z.pull_boss(DOMO_E, DOMO, None) + [Z.w(10)] + Z.stop_melee() + [Z.w(1)] + clear_adds("k0") + [
        Z.wait_for("chat", "I submit", 30, after="k0", mk="df", c="the last add's death: his defeat yell"), Z.w(2), Z.mark("k1"),
        Z.lua("ClearTarget() TargetByName('%s', true) return 'domo ' .. (UnitName('target') == '%s' and 'selectable' or 'not selectable')" % (DOMO, DOMO),
              "a fresh exact-name pick of Majordomo: he is not selectable (the pick gives no target)"), Z.w(1), Z.mark("k2")]
    c = [Z.prem_att(DOMO_E),
         Z.E("none may challenge the sons of the living flame", "chat", after="pw", within=8, mn=1,
             quote="MJ-M16 his aggro yell (boss_majordomo_executus.cpp:220-236, rows:L301)"),
         Z.E("attack start by 11664 on ", "wire", after="pw", within=15, mn=1, quote="MJ-M4 the Flamewaker Elites join the pull (instance_molten_core.cpp:200-227, rows:L296-298)"),
         Z.E("attack start by 11663 on ", "wire", after="pw", within=15, mn=1, quote="MJ-M4 the Flamewaker Healers join the pull"),
         Z.F("I submit", "chat", after="pw", before="k0", quote="no defeat yell while the adds live (the 8 adds' only way out is their death: boss_majordomo_executus.cpp:205-217)"),
         Z.E("hp- 11664 0/", "wire", after="k0", within=40, mn=4, quote="MJ-M3 four Flamewaker Elites 11664 were there and died (boss_majordomo_executus.cpp:338-363, rows:L299, L546)"),
         Z.E("hp- 11663 0/", "wire", after="k0", within=40, mn=4, quote="MJ-M3 four Flamewaker Healers 11663 were there and died"),
         Z.E("another lesson in pain", "chat", after="k0", within=40, mn=1, quote="MJ-M11 one add left: his yell (boss_majordomo_executus.cpp:186-204, rows:L605-607)"),
         Z.E("I submit", "chat", after="k0", within=40, mn=1, quote="MJ-M12 the last add dies: his defeat yell (boss_majordomo_executus.cpp:205-217, rows:L614-627)"),
         Z.E("domo not selectable", "lua", after="k1", before="k2", mn=1, quote="MJ-M12 after the defeat he is not selectable (boss_majordomo_executus.cpp:205-217, rows:L614-627); that he is friendly is proven by mc-majordomo-gossip, where One clicks him")]
    fight = Z.Step("Adds", "Majordomo and his eight adds: the pull, the adds killed one by one, the defeat", a, c)
    card("mc-majordomo-adds", "Majordomo", "Molten Core: Majordomo Executus and his eight adds", Z.finish(st, [fight]), 150,
         ["SHEET rows MJ-M3, MJ-M4, MJ-M11, MJ-M12, MJ-M16. " + DOMO_NOTE,
          "Friendly (faction 35) is not read here: a cleared target has no reaction. mc-majordomo-gossip proves it, One clicks him and gets his gossip.",
          "Not judged (U, no wire or chat line): the add damage ramp per death (MJ-M9, command 109 in the rows), the immunities removed at four left (MJ-M10), the cache 179703 back (MJ-M13) and the slot 8 writes (IN_PROGRESS, DONE)."])


def to_gossip():
    """after the defeat: out of the added Majordomo's grid? No: One waits at the lair spot for the 28 s the C++ needs, then goes to Ragnaros's lair and waits for the friendly Majordomo
    (a new one summoned there in the C++, walking in the rows: MJ-E1), clicks him and reads three pages."""
    return [Z.w(34), Z.say(RAG_LAIR, "FALLBACK: One (GM) at Ragnaros's lair, where the friendly Majordomo of the gossip stands"), Z.w(8),
            Z.until("ClearTarget() TargetByName('%s', true) return UnitName('target') == '%s' and UnitIsFriend('player', 'target') and not UnitIsDead('target')" % (DOMO, DOMO), 2, 100,
                    c="the friendly Majordomo stands here (C++: summoned 28 s after the defeat; rows: he walks)"),
            Z.mark("fr"), Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1)]


def gossip_acts(ev):
    return [Z.A({"click": DOMO}), Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
            Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Tell me more') ~= nil", 1, 10),
            Z.lua("SelectGossipOption(1) return 'g1'"),
            Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'What else do you have to say') ~= nil", 1, 10),
            Z.lua("SelectGossipOption(1) return 'g2'"),
            Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Where is this master') ~= nil", 1, 10),
            Z.mark(ev), Z.lua("SelectGossipOption(1) return 'g3'"),
            Z.wait_for("chat", "Very well", 10, after=ev, mk="vw", c="the third page starts the event: his say `Very well, <name>.`"), Z.stamp("trtA")]


def route_step(text="Route", engage_win=40, tick_win=100, hold=False):
    a = domo_defeat() + to_gossip() + gossip_acts("ev") + [Z.wait_for("wire", "spell 19773 by 11502", 100, after="vw", mk="e70", c="tick 70: Ragnaros's Elemental Fire on Majordomo")]
    if hold:
        a += [Z.until("if UnitName('target') ~= 'Ragnaros' then TargetByName('Ragnaros', true) return false end return true", every=0.5, mx=5,
                      c="the player selects Ragnaros so the hold has a target"),
              Z.A({"face": "target"}, "the player turns to him"),
              Z.A({"melee": True}, "the player holds melee on his target while Ragnaros picks his target (the pick is the server's)")]
    a += [Z.wait_for("wire", RAG_SWING, 40, after="e70", mk="rg", c="Ragnaros engages One")]
    if hold:
        a += [Z.A({"melee": False}, "the hold ends")]
    a += [Z.w(0.5)]
    return Z.Step("Route", "the route a raid takes: Majordomo's adds killed, his gossip, the 70-tick summoning, Ragnaros engages", a,
                  [Z.E("I submit", "chat", after="k0", within=40, mn=1, premise=True, quote="the adds are dead and Majordomo submitted; otherwise cannot judge"),
                   Z.E("Very well", "chat", after="ev", within=10, mn=1, premise=True, quote="the gossip started the event; otherwise cannot judge"),
                   Z.E("spell 19773 by 11502", "wire", after="vw", within=tick_win, mn=1, premise=True, quote="the 70 ticks ran to Ragnaros's Elemental Fire; otherwise cannot judge"),
                   Z.E(RAG_ATT, "wire", after="e70", within=engage_win, mn=1, premise=True, quote="Ragnaros engages; otherwise cannot judge")], control=True)


def card_domo_gossip():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    a = domo_defeat() + to_gossip()
    c = [Z.prem_att(DOMO_E), Z.E("I submit", "chat", after="k0", within=40, mn=1, premise=True, quote="the adds are dead and Majordomo submitted; otherwise cannot judge")]
    s1 = Z.Step("Defeat", "Majordomo is called, pulled, his eight adds killed and the friendly Majordomo waited for at Ragnaros's lair", a, c, control=True)
    g = gossip_acts("ev")
    tl = Z.TL("trtA", "t", anchor=("Very well", "chat", "ev"))
    cg = [Z.E("Very well", "chat", after="ev", within=10, mn=1, quote="MJ-M14 the third page's `Very well, <name>.` starts the event (boss_majordomo_executus.cpp:435-473)")]
    ev = [(6, 8.5, "spell 19774 by 12018", "start 19774 by 12018 ", "wire", "MJ-M15 tick 6: Majordomo casts 19774"),
          (6, 8.5, "Imprudent whelps", None, "chat", "MJ-M15 tick 6: his yell -1409019"),
          (21, 24.5, "Behold Ragnaros", None, "chat", "MJ-M15 tick 21: -1409008"),
          (28, 31.5, "spell 20568 by 11502", "start 20568 by 11502 ", "wire", "MJ-M15 tick 28: Ragnaros is summoned and casts his Emerge 20568"),
          (34, 38, "TOO SOON", None, "chat", "MJ-M15 tick 34: Ragnaros -1409009"),
          (47, 51.5, "These mortal infidels", None, "chat", "MJ-M15 tick 47: Majordomo -1409010"),
          (55, 59.5, "YOU ALLOWED THESE INSECTS", None, "chat", "MJ-M15 tick 55: Ragnaros -1409011"),
          (70, 76.5, "spell 19773 by 11502", None, "wire", "MJ-M15 tick 70: Ragnaros's Elemental Fire 19773 hits Majordomo (RA-M1)"),
          (76, 85, "NOW FOR YOU, INSECTS", None, "chat", "RA-M1 7 s later: the roar and the yell -1409012 (boss_ragnaros.cpp:296-322)")]
    for lo, hi, txt, alt, log, q in ev:
        cg.append(Z.W(tl, txt, lo - 0.5, hi + 0.0, q + " (boss_majordomo_executus.cpp:286-334, rows:L334)", log=log, **({"any_": [alt]} if alt else {})))
    cg.append(Z.W(tl, RAG_ATT, 76, 92, "RA-M1 3 s after the roar he engages: attack start (boss_ragnaros.cpp:296-322)"))
    cg.append(Z.FW(tl, RAG_ATT, 0, 75, "RA-M2 inert while SPAWNING / immune to NPCs: no attack start before the roar (boss_ragnaros.cpp:324-328, rows:L330)"))
    cg.append(Z.FW(tl, RAG_SWING, 0, 75, "RA-M2 no swing at a player before the roar (boss_ragnaros.cpp:324-328)"))
    tl.m(93)
    g += tl.acts() + [Z.w(1)]
    s2 = Z.Step("Gossip", "the gossip's three pages, the 70-tick summoning and Ragnaros's entry", g, cg)
    card("mc-majordomo-gossip", "Majordomo", "Molten Core: Majordomo's gossip and Ragnaros's entry", Z.finish(st, [s1, s2]), 420,
         ["SHEET rows MJ-M14, MJ-M15, RA-M1, RA-M2. " + DOMO_NOTE,
          "The friendly Majordomo of the gossip is a new one at Ragnaros's lair in the C++ (28 s after the defeat) and one that walks there in the rows (MJ-E1, E): the card waits for him by name and does not read his arrival time.",
          "The tick times are 1.00..1.1 s apart (each tick waits for more than 1000 ms): the windows are the tick number to about 1.1 times it."])


def card_rag_timers():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    # the judge holds a step until its last clause window ends and clips an anchored window to the end of the step holding the anchor mark (r550/r551: the Route
    # ended at e70+40 = anchor+29 (and the 70-tick premise, vw+100, held it to the same point: it now ends at vw+78, the tick comes at vw+71), so every window from +24 s on was cut); his first attack came 11.2 s after e70 (rg), so 20 s ends the Route 9 s after the anchor
    r = route_step(engage_win=20, tick_win=78)
    tl = Z.TL("trtB", "r", keep=RAG)   # NOT anchored: the judge clips an anchored window at the end of the step that SETS its `after` mark (e70 is in the Route), so the windows are counted from this step's own start (Route ends e70+20: his first attack is e70+8..11, the windows below are the old ones moved by -12..-8 s)
    a = [Z.stamp("trtB"), Z.pick(RAG, every=0.5, mx=16), Z.w(0.5)]
    c = [Z.E(RAG_ATT, "wire", after="e70", within=40, mn=1, premise=True, quote="Ragnaros engages One; otherwise cannot judge"),
         Z.W(tl, "spell 20564 by 11502 hit on player", 0, 6, "RA-M3 Elemental Fire 20564 on every melee hit: the aura 20563 he casts on himself at aggro is on (boss_ragnaros.cpp:47, :197-198, rows:L332, L655). The aura itself gives no wire line (a hidden self-aura), so this is its proof"),
         Z.W(tl, "spell 20566 by 11502", 12, 26, "RA-M5 Wrath of Ragnaros 20566: 25..30 s on from the moment his updates run (the C++ counts them 3 s after the roar: boss_ragnaros.cpp:111-129, :475-485; rows:L339), so 25..33 s from the player attack start", any_=[spell(20566, RAG_E)]),
         Z.W(tl, "spell 20565 by 11502", 14, 67, "RA-M4 Magma Blast 20565: One stands in his melee reach, so none until the Wrath's knockback throws One out of it; then the first within seconds (boss_ragnaros.cpp:521-561, rows:L336-338, L665-668)", any_=[spell(20565, RAG_E)]),
         Z.W(tl, "TASTE THE FLAMES OF SULFURON", 12, 26, "RA-M5 his yell -1409016 with the Wrath (r545: yells are in WoWChatLog.txt as `Ragnaros yells: ...`)", log="chat"),
         Z.W(tl, "MY PATIENCE IS DWINDLING", 14, 67, "RA-M4 his yell -1409018 with the first Magma Blast (the yell is said once per melee-less spell, 1 ms before the cast)", log="chat")]
    tl.m(70)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Ragnaros fights One: Elemental Fire on every hit, the Wrath and the Magma Blast after it", a, c)
    card("mc-ragnaros-timers", "Ragnaros", "Molten Core: Ragnaros's first casts", Z.finish(st, [r, fight]), 460,
         ["SHEET rows RA-M3, RA-M4, RA-M5. One stands in his melee reach (r545: Elemental Fire every ~3 s), so Magma Blast comes only after the Wrath knocks One out of it; the yells are read from the chat log (r545 showed them in WoWChatLog.txt). The route to Ragnaros is the Majordomo route (a Setup-like control step); " + DOMO_NOTE,
          "Not read: Melt Weapon 21387 (RA-M3, a hidden aura: no line), Might of Ragnaros (RA-M6, needs a non-GM player with mana: One is a god without a mana read here: U), Lava Burst (RA-M7: a game object wave, no wire line: U), the kill (RA-M9, a fight that long needs a raid)."])


def card_rag_submerge():
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    # the judge holds a step until its last clause window ends and clips an anchored window to the end of the step holding the anchor mark (r550/r551: the Route
    # ended at e70+40 = anchor+29 (and the 70-tick premise, vw+100, held it to the same point: it now ends at vw+78, the tick comes at vw+71), so every window from +24 s on was cut); his first attack came 11.2 s after e70 (rg), so 20 s ends the Route 9 s after the anchor
    r = route_step(engage_win=20, tick_win=78)
    tl = Z.TL("trtB", "r", keep=RAG)   # NOT anchored: the judge clips an anchored window at the end of the step that SETS its `after` mark (e70 is in the Route), so the windows are counted from this step's own start (Route ends e70+20: his first attack is e70+8..11, the windows below are the old ones moved by -12..-8 s)
    a = [Z.stamp("trtB"), Z.pick(RAG, every=0.5, mx=16), Z.w(0.5)]
    c = [Z.E(RAG_ATT, "wire", after="e70", within=40, mn=1, premise=True, quote="Ragnaros engages One; otherwise cannot judge"),
         Z.W(tl, spell(26234, RAG_E), 163, 184, "RA-U1 Submerge 26234 3 min after he starts to act (boss_ragnaros.cpp:445-470, rows:L341; r546: the start line came at +179.98 s, the hit at +181.5)", any_=["spell 26234 by 11502"]),
         Z.W(tl, "COME FORTH, MY SERVANTS", 169, 184, "RA-U1 the yell -1409013 with the first submerge", log="chat"),
         Z.W(tl, "aura+ 11502 21107", 169, 187, "RA-E1 the stealth aura 21107 while he is submerged (both worlds keep it: boss_ragnaros.cpp:392-412, rows:L344)", any_=["spell 21107 by 11502"]),
         Z.W(tl, spell(20568, RAG_E), 258, 277, "RA-U2 Emerge 20568 90 s after the submerge (boss_ragnaros.cpp:344-367, rows:L342)", any_=["spell 20568 by 11502"])]
    # the Wrath throws One some 60 yd out: back before the emerge, or the retarget starts a swing from there and the client refuses it
    tl.do(240, [Z.say(RAG_LAIR, "FALLBACK: One back at the lair spot, in the boss's reach, before he emerges")])
    tl.m(280)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Ragnaros fights One for 4.5 minutes: the submerge at 3 min and the emerge 90 s later", a, c)
    card("mc-ragnaros-submerge", "Ragnaros", "Molten Core: Ragnaros's submerge and emerge", Z.finish(st, [r, fight]), 700,
         ["SHEET rows RA-U1, RA-U2, RA-E1 (the long waits are real: 3 min and 90 s, no scaled constant). " + DOMO_NOTE,
          "Not read: the Sons of Flame (RA-M7's burst waves and RA-M8 the early emerge need the eight sons banished: no banish source), the second submerge."])


# ---------------------------------------------------------------- the seven runes (MJ-M1, MJ-M2)
# UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; every rows:L cite below is from SHEET.md and was not re-read.
# (slot, boss, boss guid, rune guid, rune entry, fire GO entry): the C++ molten_core_runes.cpp cases 176951..176957
RUNES = [
    (0, "Sulfuron Harbinger", 56677, 232212, 176951, 178187),
    (1, "Baron Geddon", 56655, 232213, 176952, 178188),
    (2, "Shazzrah", 56608, 232216, 176953, 178189),
    (3, "Golemagg the Incinerator", 56684, 232215, 176954, 178190),
    (4, "Garr", 56609, 232217, 176955, 178191),
    (5, "Magmadar", 56683, 232214, 176956, 178192),
    (6, "Gehennas", 56737, 232218, 176957, 178193)]


# UNVERIFIED: the `.gobject near` reply's header text is assumed to be "Found near gameobjects" (not re-read from the command source).
def go_near(mk):
    return [Z.mark(mk), Z.say(".gobject near 20", "FALLBACK, a GM read: the game objects within 20 yd (the rune's fire circle is 17818x)"), Z.w(2)]


def as_player(acts):
    """The use and the read after it as a player: rows despawn a doused circle, and a GM goes on seeing a despawned object (no `go-`)."""
    return [Z.say(".gm off", "One is a player: a doused circle leaves a player's view"), Z.w(1)] + acts + [Z.say(".gm on", "One is a GM again"), Z.w(1)]


def fire_stands(fire, after, quote, premise=False):
    """The client was told the circle exists (`go+`): `.gobject near` lists the database spawns, deleted or not. The `go+` comes on the
    entry into the fresh instance, so the window opens at the unbind (`ub`)."""
    return Z.E("go+ %d " % fire, "wire", after=after, mn=1, premise=premise, quote=quote)


def fire_kept(fire, after, quote):
    return Z.F("go- %d " % fire, "wire", after=after, within=3, quote=quote)


def fire_gone(fire, after, quote):
    return Z.E("go- %d " % fire, "wire", after=after, within=5, mn=1, quote=quote)


def rune_hop(rune, why):
    """A GM hop onto a rune; `floor-ok` on the spots the lint sees 2.4..4.8 yd over the floor (a raised altar object)."""
    if rune in (232212, 232214, 232216, 232217, 232218):
        why += "; floor-ok: the rune is a raised altar object, One is GM with god on"
    return Z.say(".go object %d" % rune, why)


def kill_boss(slot, boss, bossg):
    """The boss dies where he stands (a GM `.die`, no pull: a GM is no one to fight): his death writes his slot DONE through his own
    AI (the C++ JustDied; rows' death script), and the rune's use then meets its condition the way a player's does. A written slot
    alone (`.lab instance done`) leaves the boss alive, which rows' gameobject_requirement refuses by design."""
    e = Z.esc(boss)
    a = [Z.say(".go creature %d" % bossg, "FALLBACK: One (GM) at %s's spot" % boss), Z.w(3),
         Z.lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), Z.pick(boss, every=0.5, mx=16), Z.w(1),
         Z.mark("d%d" % slot), Z.say(".die", "FALLBACK, a GM kill: %s dies where he stands" % boss), Z.w(3),
         Z.say(".damage 5000000", "FALLBACK, in case the first kill missed: a hit far over his health"), Z.w(3),
         Z.lua("TargetByName('%s', true) return 'bossdead=' .. tostring(UnitName('target') == '%s' and UnitIsDead('target')) .. ' hp=' .. tostring(UnitHealth('target'))" % (e, e),
               "the boss lies dead (a fresh exact select; a dead unit's selection may be dropped)"), Z.w(1)]
    c = [Z.E("bossdead=1", "lua", after="d%d" % slot, within=8, mn=1, premise=True,
             quote="%s is dead before his rune is used; otherwise its condition cannot be shown" % boss)]
    return a, c


def rune_use(mk, rune):
    return [Z.mark(mk), Z.A({"use": {"object": rune}}, "FALLBACK, a player's use of the rune (CMSG_GAMEOBJ_USE straight from the hand)"), Z.w(3)]


def card_majordomo_rune_douse():
    """MJ-M1 as a player plays it: Sulfuron really dies (`.die`, no pack pulled), a player WITHOUT the Aqual Quintessence uses his rune and nothing
    happens (the rune stays lit, the fire circle 178187 stays); with the essence (17333) the rune goes out and the circle around it is gone
    (molten_core_runes.cpp:9-27; the director's description of the mechanic, A-D83)."""
    st = setup("Setup: a new instance at Sulfuron Harbinger, selected", "Sulfuron Harbinger", 56677)
    a = [Z.until("if UnitName('target') ~= 'Sulfuron Harbinger' then TargetByName('Sulfuron Harbinger', true) return false end return true", every=1, mx=8,
                 c="Sulfuron is selected again (the setup's AI read clears the selection: q332 `.die` said 'select a character or a creature')"),
         Z.mark("k0"), Z.say(".die", "FALLBACK, a GM kill: Sulfuron dies (his slot 0 is written DONE by the instance, not by an aid)"), Z.w(3),
         Z.mark("id"), Z.say(".debug instancedata 0", "FALLBACK, a GM read: Sulfuron's slot 0"), Z.w(2),
         rune_hop(232212, "FALLBACK: One (GM) at the Rune of Koro"), Z.w(4),
         Z.say(".gm off", "FALLBACK: One plays as a player from here on (the lock is a player's)"), Z.w(2)]
    a += go_near("a1")           # q335: the circle must be SEEN before the use, else the "gone" below is vacuous
    a += [Z.say(".additem 17333 1", "FALLBACK, a GM aid: the Aqual Quintessence in One's bag"), Z.w(2)]
    a += rune_use("b0", 232212) + go_near("b1")
    c = [Z.E("Instance data 0 = 3", "chat", after="id", within=3, mn=1, premise=True,
             quote="Premise: Sulfuron's slot 0 is DONE by his own death; otherwise the rune's condition is not met and nothing below is read"),
         fire_stands(178187, "ub", "Premise: with Sulfuron dead and before the use the rune's fire circle 178187 stands (a positive read, else the douse below proves nothing)", premise=True),
         fire_gone(178187, "b0", "MJ-M1 with the essence the rune goes out and the glow (the fire circle 178187) around it is gone (molten_core_runes.cpp:17-24)")]
    st2 = Z.Step("Rune", "Sulfuron dead: his rune without and with the essence", a, c)
    card("mc-majordomo-rune-douse", "Majordomo", "Molten Core: a rune is doused by a player's use after its boss died", Z.finish(st, [st2]), 90,
         ["SHEET row MJ-M1 as a player plays it (A-D83): Sulfuron is killed by `.die` (his death writes slot 0), One drops GM, holds the Aqual Quintessence (`.additem 17333`), uses the Rune of Koro: the circle seen before is gone after.",
          "NOT PROVABLE with the `use` verb: that nothing happens WITHOUT the essence. q335 (both worlds): the straight CMSG_GAMEOBJ_USE douses the rune with no essence (the lock is not checked on a button's use); the essence is a client/Opening-spell lock. The half stays unjudged.",
          "UNVERIFIED: that 17333 is the key of the rune's lock (lock 1459, from the DBC, not read here); if the use without the item already douses, the lock is not item-based and the first half is wrong.",
          "UNVERIFIED: that `.debug instancedata 0` answers `Instance data 0 = 3` on both worlds."])


def card_majordomo_rune_live_boss():
    """MJ-M1b: a rune is not doused while its boss lives (molten_core_runes.cpp:9-27: the case answers `handled, nothing done` while the boss is not DONE).
    The old b293q5 measurement, now judged: Sulfuron stays alive, One keeps GM on (he and his priests stand 4.5 yd from the rune), holds the Aqual Quintessence
    (`.additem 17333`) and uses the Rune of Koro with the `use` verb: the fire circle 178187 around it stands before and after."""
    st = setup("Setup: a new instance at Sulfuron Harbinger, selected", "Sulfuron Harbinger", 56677)
    a = [Z.mark("k0"), Z.mark("id"), Z.say(".debug instancedata 0", "FALLBACK, a GM read: Sulfuron's slot 0 (alive: not 3); the mark is before the line, the reply comes in the next second (q511: a mark after the 2 s wait saw no chat in its window)"), Z.w(2),
         rune_hop(232212, "FALLBACK: One (GM, god) at the Rune of Koro; Sulfuron lives 4.5 yd away and stays put"), Z.w(4)]
    a += go_near("a1")
    a += [Z.say(".additem 17333 1", "FALLBACK, a GM aid: the Aqual Quintessence in One's bag"), Z.w(2)]
    a += [Z.say(".gm off", "FALLBACK: One is a player for the use (q523: as a GM the rune's gameobject_requirement is bypassed and the rows world doused it with Sulfuron alive; the instance is a god)"), Z.w(1)]
    a += rune_use("b0", 232212)
    a += [Z.say(".gm on", "FALLBACK: GM back for the read"), Z.w(1)] + go_near("b1")
    c = [Z.F("Instance data 0 = 3", "chat", after="id", within=3,
             quote="Premise: Sulfuron's slot 0 is not DONE (he lives); a DONE slot would make the rune douse by its own rule"),
         fire_stands(178187, "ub", "Premise: before the use the rune's fire circle 178187 stands (a positive read, else its presence after proves nothing)", premise=True),
         fire_kept(178187, "b0", "MJ-M1b with Sulfuron alive the essence on his rune does nothing: the fire circle 178187 around it still stands (molten_core_runes.cpp:9-27, the case returns handled)")]
    st2 = Z.Step("Rune", "Sulfuron alive: his rune with the essence", a, c)
    card("mc-majordomo-rune-live-boss", "Majordomo", "Molten Core: a rune is not doused while its boss lives", Z.finish(st, [st2]), 90,
         ["SHEET row MJ-M1b; replaces the old b293q5 measurement (D38, Aqual Quintessence on a live boss's rune). Judged: the fire circle 178187 stays after the use. Not judged: whether the item is spent (the old card recorded it; no SHEET row asks).",
          "UNVERIFIED: that the `use` verb with Sulfuron alive leaves the circle on the rows world too; if a world douses, that is the parity defect this card exists to find.",
          "One keeps GM on and god on: a player next to the rune would pull Sulfuron and his priests."])


def card_majordomo_runes():
    st = setup("Setup: a new instance at Sulfuron Harbinger, selected", "Sulfuron Harbinger", 56677, trace=True)
    slot, boss, bossg, rune, entry, fire = RUNES[0]
    a = [rune_hop(rune, "FALLBACK: One (GM) at the Rune of Koro, Sulfuron's rune"), Z.w(4)]
    a += go_near("n0")
    c = [fire_stands(fire, "ub", "MJ-M1 the fire circle %d stands at Sulfuron's rune while he lives" % fire)]
    a += [Z.say(".gm off", "One is a player for the use: the use requirement `boss dead` is not asked of a GM"), Z.w(1)]
    a += rune_use("u0", rune)
    a += [Z.say(".gm on", "One is a GM again"), Z.w(1)]
    a += go_near("v0")
    c.append(fire_kept(fire, "u0", "MJ-M1 a rune used while its boss lives returns true and is not doused: the fire circle %d is still there (molten_core_runes.cpp:16-24; rows not in this worktree)" % fire))
    ka, kc = kill_boss(0, boss, bossg)
    a += ka
    c += kc
    a += [rune_hop(rune, "FALLBACK: back at Sulfuron's rune"), Z.w(2)]
    a += as_player(rune_use("w0", rune) + go_near("x0"))
    # UNVERIFIED: SHEET.md says `.lab instance done 0..6` itself douses the rune circles, so the use after `done 0` and the
    # `.gobject near` silence may prove the aid, not the C++ use path (molten_core_runes.cpp:17-24). The card keeps the
    # `done`s: to prove the use path, `.die` on each rune's boss at his own spot (the old cards' route) would write the
    # slot without the aid, but it pulls his pack into eight fights; the rune is this card's subject, not the route.
    c.append(fire_gone(fire, "w0", "MJ-M1 with Sulfuron DONE the rune is doused and its fire circle %d is deleted (molten_core_runes.cpp:17-24)" % fire))
    for slot, boss, bossg, rune, entry, fire in RUNES[1:]:
        a += [rune_hop(rune, "FALLBACK: One (GM) at %s's rune" % boss), Z.w(4)]
        a += go_near("n%d" % slot)
        # Sulfuron's and Geddon's circles are in view from the Setup's spot; the others only come into view at their rune, in this step
        c.append(fire_stands(fire, "ub" if slot < 2 else "s1", "MJ-M1 the fire circle %d stands at %s's rune before its boss is DONE" % (fire, boss)))
        # `done 4` is the rune's own condition only: a fresh instance and no Garr pull here, so G-E2 ("no Garr with slot 4 DONE") is not touched.
        ka, kc = kill_boss(slot, boss, bossg)
        a += ka
        c += kc
        a += [rune_hop(rune, "FALLBACK: back at %s's rune after the kill" % boss), Z.w(2)]
        a += as_player(rune_use("u%d" % slot, rune) + go_near("x%d" % slot))
        # UNVERIFIED: as above, the aid may have doused the circle before this use.
        c.append(fire_gone(fire, "u%d" % slot, "MJ-M1 %s's rune is doused and its fire circle %d is deleted (molten_core_runes.cpp:17-24)" % (boss, fire)))
    a += [Z.mark("dm"), Z.say(".go xyz 758.089 -1176.71 -118.64 409", "FALLBACK: One at Majordomo's summon spot"), Z.w(6),
          Z.mark("nl"), Z.say(".npc near 60", "FALLBACK, a GM read: Majordomo and his adds at the summon spot"), Z.w(2), Z.mark("nl1"),
          Z.pick(DOMO, every=1, mx=10), Z.mark("dp"), here(DOMO, "dp")]
    # UNVERIFIED: it is unknown whether `done 6` fires the seventh-douse summon; if it does, the yell and the `entry 12018`
    # line came before `u6`, so these windows may read the aid, not the use.
    c += [Z.E("The runes of warding have been destroyed", "chat", after="u6", within=12, mn=1,
              quote="MJ-M2 the seventh douse summons Majordomo Executus with SAY_SPAWN -1409004 (molten_core_runes.cpp:94-107)"),
          Z.E("Found near", "chat", after="nl", before="nl1", mn=1, premise=True,
              quote="the `.npc near` reply came; otherwise the spawn line below is not read"),
          Z.E("entry 12018", "chat", after="nl", before="nl1", mn=1, mx=1,
              quote="MJ-M2 one Majordomo Executus was summoned (a creature spawn line; one, not two)"),
          Z.E("Majordomo Executus=yes", "lua", after="dp", within=3, mn=1,
              quote="MJ-M2 Majordomo stands at 758.089,-1176.71 after the seventh douse (the C++ summons him there)")]
    st2 = Z.Step("Runes", "The seven runes: a use refused while its boss lives, each rune doused after its boss is DONE, the seventh summons Majordomo", a, c)
    card("mc-majordomo-runes", "Majordomo", "Molten Core: the seven runes and Majordomo's summon", Z.finish(st, [st2]), 260,
         ["SHEET rows MJ-M1, MJ-M2. The C++ is modules/mod-molten-core/src/molten_core_runes.cpp: a rune is doused only when its boss is DONE, the douse deletes the fire circle 17818x, and the seventh douse summons Majordomo Executus at 758.089,-1176.71 with SAY_SPAWN -1409004.",
          "Each boss is killed where he stands by a GM `.die` (no pull), so his own death script writes the slot, as in play. `.lab instance done N` is not used: it leaves the boss alive, and rows' gameobject_requirement (the boss dead) refuses the douse by design.",
          "The runes are used with the `use` verb (CMSG_GAMEOBJ_USE, a player's use of the game object); the Aqual Quintessence item and its charge are not read.",
          "UNVERIFIED: `.lab instance done N` may itself douse the rune circles (SHEET.md says done 0..6 do);",
          "a douse read after a `done` may prove the aid, not the C++ use path.",
          "UNVERIFIED: it is unknown whether `done 6` fires the seventh-douse summon; if it does,",
          "the yell and `entry 12018` came before `u6`.",
          "UNVERIFIED: the `.gobject near` reply's header text is assumed to be `Found near gameobjects`.",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L cites are from SHEET.md and were not re-read."])


# ---------------------------------------------------------------- Incindis (52145): timers and eggs
INC, INC_E, INC_G = "Incindis", 52145, 2591475


def inc_pull(mk="pw"):
    """The old Incindis cards' own pull: a hop onto him, GM off, `.damage 1` for the aggro, then the player's melee hold."""
    # One stands 2 yd in front of him (spawn 1336.45 -833.377 -131.043, facing 2.5907; 4 yd out, 1333.05 -831.3, made him evade unreachable): on the boss's own spot the sight line between the two
    # is almost zero long and Molten Bite 42040 was refused no_los on and off (r5 3/3, e3c 1/1, one green of two on 226468524).
    return Z.hop_to(INC_G, "One beside Incindis again, where he stands now", wait=2) + [
        Z.say(".go xyz 1334.74 -832.34 -131.04 409", "FALLBACK, setup: 2 yd in front of Incindis, clear of his own spot (the sight line)"), Z.w(2),
        Z.mark(mk), Z.say(".gm off", "One is a player beside him"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5),
        Z.say(".damage 1", "the first blow starts the fight (the old Incindis cards' pull)"),
        Z.wait_for("wire", Z.att(INC_E), 15, after=mk, mk="a", c="his sight takes the player; the mark is his attack start"),
        Z.stamp("trtA"), Z.pick(INC, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON,
        Z.say(".gps", "FALLBACK, a GM read: its reply lands in chat, so the chat forbids after the pull read a live log"), Z.w(1.5)]


def card_incindis_timers():
    st = setup("Setup: a new instance at Incindis, selected", INC, INC_G)
    # his spot sits under low rock: at collision height 12.5 yd the sight check from his eyes to a player beside him fails
    # (trace: cast_try 42040 no_los on every update), so One steps off 10 yd and he follows into the open
    a = inc_pull() + [Z.say(".go xyz 1328.0 -828.2 -131.04 409", "FALLBACK: One steps off his spawn so he follows out from under the rock that blocks his sight"), Z.w(2), Z.keep_hold("trtA", 40, INC)]
    c = [Z.prem_att(INC_E),
         Z.E("start 42040 by 52145 ", "wire", after="pw", within=9, mn=1,
             quote="I-M3 Molten Bite 42040: first at 6 s (boss_incindis.cpp:133-140, rows:L285)"),
         Z.E("start 42040 by 52145 ", "wire", anchor="start 42040 by 52145 ", after="pw", plus=5, within=4, mn=1,
             quote="I-M3 again about 6 s after the first (the timer resets to 6000 on a successful cast, boss_incindis.cpp:133-140)"),
         # the stomp's window is from the attack-start mark: the 30 s ceiling plus 3 s of step slack (the 0.5 s pick poll, the 1 s damage tick and the 1.5 s post-pull wait).
         Z.E("start 42036 by 52145 ", "wire", after="a", within=33, mn=1,
             quote="I-M1 Quaking Stomp 42036 at 24..30 s (boss_incindis.cpp:121-131, rows:L286)"),
         # UNVERIFIED: the stomp's one-target cap (boss_incindis.cpp:23-29) needs two players in reach; only One stands in this fight.
         # UNVERIFIED: the Fire Nova retry (boss_incindis.cpp:107-119) needs a forced refusal; only the first nova after the stomp is read.
         Z.E("spell 42037 by 52145", "wire", anchor="start 42036 by 52145 ", after="pw", plus=0, within=5, mn=1,
             any_=["start 42037 by 52145 "],
             quote="I-M2 Fire Nova 42037 1 s after the stomp, retried until it takes (boss_incindis.cpp:107-119, rows:L287)")]
    fight = Z.Step("Fight", "Incindis fights One: Molten Bite every 6 s, the first Quaking Stomp at 24..30 s and its Fire Nova 1 s later", a, c)
    card("mc-incindis-timers", "Incindis", "Molten Core: Incindis's timers", Z.finish(st, [fight]), 115,
         ["SHEET rows I-M1, I-M2, I-M3. The Quaking Stomp is a cast whose spell script caps its targets at one (boss_incindis.cpp:23-29); only One stands in this fight, so the cap itself cannot be told from a single-target spell here and stays U.",
          "The Fire Nova retry (a refused cast is retried every update while the flag is set) needs a forced refusal: not read, U.",
          "UNVERIFIED: the Quaking Stomp one-target cap (I-M1) needs two players in reach; only One stands in this fight.",
          "UNVERIFIED: the Fire Nova retry (I-M2) needs a forced refusal; only the first nova is read.",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L cites are from SHEET.md and were not re-read."])


def card_incindis_eggs():
    st = setup("Setup: a new instance at Incindis, selected", INC, INC_G)
    a = inc_pull() + [Z.mark("l0"), Z.say(".npc near 20", "FALLBACK, a GM read: the eggs within 20 yd of One at Incindis before the 50 % push"), Z.w(2), Z.mark("l1")]
    # `pre` puts e0 at the push start: the eggs spawn and hatch between e0 and the post-push listing g0.
    a += Z.push_to(INC, 45, pre="e0", mk="e1", coarse=(100000, 55))
    a += [Z.w(3), Z.mark("g0"), Z.say(".npc near 20", "FALLBACK, a GM read: the eggs within 20 yd of One at Incindis after the 50 % push"), Z.w(2), Z.mark("g1")]
    c = [Z.prem_att(INC_E),
         Z.E("Found near", "chat", after="l0", before="l1", mn=1, premise=True,
             quote="the `.npc near` reply came before the push; otherwise its silence below is not read"),
         Z.F("entry 52147", "chat", after="l0", before="l1", quote="I-M4 no large egg is listed before the 50 % push"),
         Z.F("entry 52146", "chat", after="l0", before="l1", quote="I-M4 no small egg is listed before the 50 % push"),
         Z.E("Found near", "chat", after="g0", before="g1", mn=1, premise=True,
             quote="the `.npc near` reply came after the push; otherwise the counts below are not read"),
         Z.E("entry 52147", "chat", after="g0", before="g1", mn=1,
             quote="I-M4 one large egg 52147 at 50 % (boss_incindis.cpp:99-105, rows:L288)"),
         Z.E("entry 52146", "chat", after="g0", before="g1", mn=2,
             quote="I-M4 the two small eggs 52146 at 50 % (their count is read in the near listing, boss_incindis.cpp:99-105)"),
         # UNVERIFIED: the hatch fires on the egg's first update (at the 50 % spawn), so the wire lines can come before the
         # post-push listing; the hatch and passive clauses are anchored on the push start, and the listing counts may miss
         # hatched eggs (the rows need not keep them listed).
         Z.E("start 42044 by 52147 ", "wire", after="e0", before="g0", mn=1,
             any_=["spell 42044 by 52147"], quote="I-M5 the large egg hatches at once (42044, boss_incindis.cpp:146-174, rows:L290-295)"),
         Z.E("start 42042 by 52146 ", "wire", after="e0", before="g0", mn=2,
             any_=["spell 42042 by 52146"], quote="I-M5 both small eggs hatch at once (42042)"),
         Z.F("attack start by 52147 on ", "wire", after="e0", before="g0", quote="I-M5 the large egg is passive (no attack start)"),
         Z.F("attack start by 52146 on ", "wire", after="e0", before="g0", quote="I-M5 the small eggs are passive (no attack start)")]
    eggs = Z.Step("Eggs", "Incindis is pushed below 50 %: one large and two small eggs spawn within 15 yd, are passive and hatch at once", a, c)
    card("mc-incindis-eggs", "Incindis", "Molten Core: Incindis's eggs", Z.finish(st, [eggs]), 100,
         ["SHEET rows I-M4, I-M5. Incindis is pulled and pushed below 50 %: the C++ summons one 52147 and two 52146 at a random point within 15 yd, the eggs are passive and cast 42044 / 42042 on their first update.",
          "The spawn and the hatch are read from the chat log's `entry` lines and the wire; the 15 yd radius is the C++ `GetRandomPoint(..., 15.0f)`, read here as `.npc near 20` from One at Incindis (the pull stands in his reach).",
          "Not read: what the hatch summons, and the eggs' despawn on a reset (I-M6, its own card).",
          "The spawn counts come from a `.npc near 20` listing before the push and another after it;",
          "the hatch and passive clauses are anchored on the push start.",
          "UNVERIFIED: the eggs may hatch before the post-push listing (and the rows may not list hatched eggs),",
          "so the counts are a guess; `.npc near` is read from One at Incindis.",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L cites are from SHEET.md and were not re-read."])


# ---------------------------------------------------------------- render
NEEDS_KNOBS = (
    ("clock", r"\.(?:lab|debug) clock\b"),
    ("trace_toggle", r"\.trace (?:on|off|dir)\b"),
    ("timescale", r"\.debug timescale\b"),
    ("roll", r"\.lab roll\b"),
    ("pick", r"\.lab pick\b"),
    ("castfail", r"\.lab castfail\b"),
)


def needs_lines(c, map_id, instanced, module, exclusive=False):
    """The card's `[needs]` table (MCM-1442): what the parallel runner reads to schedule it beside other cards."""
    says = []
    for st in c.steps:
        for d, _ in st.actions:
            if isinstance(d, dict):
                for k in ("say", "lua"):
                    v = d.get(k)
                    if isinstance(v, str):
                        says.append(v)
    text = "\n".join(says)
    knobs = [word for word, pat in NEEDS_KNOBS if re.search(pat, text)]
    if re.search(r"(?i)(?:\bUPDATE\s+\S+\s+SET\b|\bINSERT\s+INTO\b|\bDELETE\s+FROM\b)", text):
        knobs.append("rows_edit")
    reload = bool(re.search(r"\.reload\b", text))
    if knobs or reload or re.search(r"\.event (?:start|stop|enable|disable)\b", text):
        exclusive = True
    companion = list(getattr(c, "companion", []) or [])
    two = "Two" in companion or bool(re.search(r"\bTwo\b", text))
    out = ["[needs]"]
    if map_id is not None:
        out.append("map = %d" % map_id)
    out.append("instanced = %s" % ("true" if instanced else "false"))
    out.append("module = %s" % Z.jstr(module))
    conf = list(getattr(c, "conf", []) or [])
    if conf:
        exclusive = True
    out.append("exclusive_world = %s" % ("true" if exclusive else "false"))
    if conf:
        out.append("conf = [%s]" % ", ".join(Z.jstr(k) for k in conf))
    out.append("knobs = [%s]" % ", ".join(Z.jstr(k) for k in knobs))
    out.append("needs_two_bot = %s" % ("true" if two else "false"))
    out.append("reload = %s" % ("true" if reload else "false"))
    out.append("")
    return out


def render(c):
    L = ["# GENERATED by test-cases/MoltenCore/mc_cards.py -- edit the script and run it again, never this file.",
         "# Spec: test-cases/MoltenCore/SHEET.md (the rows cited in the quotes). C++ run: w2. Rows run: w1.",
         "# TC release: %s" % RELEASE, "# Lead faction: One: Molten Core is neutral raid content, One leads."]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    if getattr(c, "god_off", None):
        L += ["", "god_off_reason = %s" % Z.jstr(c.god_off)]
    if getattr(c, "raid", False):
        L.append("companion = [%s]   # the bots of the party, brought in by the Party step of the card"
                 % ", ".join("{ name = %s, role = %s }" % (Z.jstr(n), Z.jstr(Z.COMPANION_ROLES.get(n, "dps"))) for n in c.companion))
    L += ["", "timeout = %d" % c.timeout, 'trash = "keep"', "trash_why = %s" % Z.jstr(TRASH), "setup_reason = %s" % Z.jstr(
        "the Setup is the raid entry every card needs (unbind 409, the hop into a fresh instance at the boss's spot, the W2 read of the AI class) and kills nothing"),
        "", "[card]", "id = %s" % Z.jstr(c.cid), "title = %s" % Z.jstr(c.title), 'family = "mc"', "generated_by = %s" % Z.jstr(GENERATED_BY),
        'suites = ["MoltenCore"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = [", '  "modules/mod-molten-core/",', "]",
        "dungeon = %s" % Z.jstr(DISPLAY), "depends = [", '  "core:modules/mod-molten-core/",', '  "rows:Molten Core",', "]", "",
        "[preconditions]", "lab = false", "", "[env]", "party = %s" % Z.tv([c.lead] + list(c.companion)),
        "group = %s" % ("true" if c.companion else "false"), ""]
    L += needs_lines(c, 409, True, "mod-molten-core")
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


def card_gate(cid, group, name, ent, guid, gates, header, est=100, follow=None, tail=6, st=None, pull=None):
    """A health gate: `.modify hp 100000` (health and maximum), then `.damage` to just above the gate (nothing yet) and just below it (the cast within seconds)."""
    st = st or setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = (pull or Z.pull_boss(ent, name, guid)) + [Z.mark("e0"), Z.say(".modify hp 100000", "his health and maximum 100000: percentages are now easy to set"), Z.w(1)]
    c = [Z.prem_att(ent)]
    for i, (above, below, text, anyl, quote) in enumerate(gates, 1):
        a += [Z.say(".damage %d" % above, "to just above the gate"), Z.w(4), Z.mark("e%d" % (2 * i - 1)),
              Z.say(".damage %d" % below, "to just below the gate"), Z.w(tail), Z.mark("e%d" % (2 * i))]
        c += [Z.F(text, "wire", after="e%d" % (2 * i - 2) if i > 1 else "e0", before="e%d" % (2 * i - 1), any_=anyl, quote="not yet above the gate (%s)" % quote),
              Z.E(text, "wire", after="e%d" % (2 * i - 1), within=6, mn=1, any_=anyl, quote=quote)]
    if follow:  # a cast that comes only after the last gate (text, any, quote): none before it, within 8 s after it
        last = 2 * len(gates)
        c += [Z.F(follow[0], "wire", after="e0", before="e%d" % (last - 1), any_=follow[1], quote="not before the gate (%s)" % follow[2]),
              Z.E(follow[0], "wire", after="e%d" % (last - 1), within=10, mn=1, any_=follow[1], quote=follow[2])]
    fight = Z.Step("Fight", "%s at 100000 health: just above the gate nothing, just below it the cast" % name, a, c)
    card(cid, group, "Molten Core: %s's health gate" % name, Z.finish(st, [fight]), est,
         ["Layer 3: the health gate only; `.modify hp` sets his health and maximum, `.damage` takes the percentage down."] + header)


def card_geddon_inferno():
    """BG-M3: Inferno 19695 (first at 18..24 s) as an aura on him for about 8 s, ticking 19698 nine times (boss_baron_geddon.cpp:148-198, rows:L352, L719-723).
    The tick amounts are custom damage values the wire does not carry: the card reads the aura and the tick casts; the amounts stay U. The root is no wire line: the C++ sets the unit state UNIT_STAT_ROOT (no aura), the rows cast 17507 (no aura line seen), so it is U (r524)."""
    name, ent, guid = "Baron Geddon", 12056, 56655
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [
        Z.wait_for("wire", "start 19695 by 12056 ", 40, after="pw", mk="in", c="Inferno starts: 18..24 s after the pull"),
        Z.stamp("trtI"), Z.pick(name, every=0.5, mx=16), Z.keep_hold("trtI", 12, name), Z.w(1)]
    c = [Z.prem_att(ent),
         Z.E("start 19695 by 12056 ", "wire", after="pw", within=40, mn=1, premise=True, quote="Inferno 19695 starts within 40 s of the pull (18..24 s); otherwise cannot judge"),
         Z.E("aura+ 12056 19695", "wire", after="in", within=3, mn=1, quote="BG-M3 the Inferno aura 19695 on Baron Geddon (boss_baron_geddon.cpp:148-158, rows:L719)"),
         Z.E("aura- 12056 19695", "wire", after="in", within=12, mn=1, quote="BG-M3 the Inferno ends after the nine ticks, about 8 s (boss_baron_geddon.cpp:160-190; w1 and w2 in r524: +8 s)"),
         Z.E("spell 19698 by 12056", "wire", after="in", within=10, mn=1, any_=["start 19698 by 12056 "], quote="BG-M3 the Inferno ticks 19698 (nine ticks, one a second; boss_baron_geddon.cpp:148-198, rows:L719-723)")]
    fight = Z.Step("Fight", "Baron Geddon's first Inferno: the root and the ticks", a, c)
    card("mc-geddon-inferno", "Baron-Geddon", "Molten Core: Baron Geddon's Inferno (aura 19695 for 8 s, ticks 19698)", Z.finish(st, [fight]), 150,
         ["SHEET row BG-M3 (the Inferno aura, its end and the tick casts); the nine tick amounts (500..2500) are custom damage values and the root (unit state in the C++, cast 17507 in the rows) is no wire line: both stay U.",
          "One is a god: the Inferno's damage does not kill, only the casts are read."])


def card_geddon_resist():
    """BG-M4b: Geddon's own Armageddon 20478 never resists (boss_baron_geddon.cpp:98-100 casts it on himself; core fix: a spell on its own caster never misses).
    The old b86 probe: One (GM, god) selects a live Geddon out of combat and sends `.cast self 20478 triggered` 150 times, 1 s apart."""
    name, ent, guid = "Baron Geddon", 12056, 56655
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = [Z.lua("TargetByName('Baron Geddon', true) return 'asked'"), Z.w(1), Z.lua("return 'tgt ' .. tostring(UnitName('target'))", "c0"), Z.w(1), Z.mark("c0")]
    for i in range(150):
        if i and i % 25 == 0:
            a.append(Z.lua("if UnitName('target') ~= 'Baron Geddon' then TargetByName('Baron Geddon', true) end return 'tgt ' .. tostring(UnitName('target'))"))
        a += [Z.say(".cast self 20478 triggered"), Z.w(1)]
    a += [Z.w(3), Z.mark("c1")]
    c = [Z.E("tgt Baron Geddon", "lua", before="c0", mn=1, premise=True, quote="One has Baron Geddon selected (a cast self hits the selection)"),
         Z.E("spell 20478 by 12056 hit on 12056", "wire", after="c0", before="c1", mn=150, quote="BG-M4b Armageddon on himself lands on each of the 150 casts"),
         Z.F("spell 20478 by 12056 Resist on 12056", "wire", after="c0", before="c1", quote="BG-M4b Geddon never resists his own Armageddon (a Resist line in SMSG_SPELL_GO; ~4 % before the core fix)")]
    fight = Z.Step("Casts", "Baron Geddon casts Armageddon on himself 150 times: every one lands, none is resisted", a, c)
    card("mc-geddon-armageddon-resist", "Baron-Geddon", "Molten Core: Geddon's own Armageddon never resists", Z.finish(st, [fight]), 330,
         ["Replaces the old b86 probe. Out of combat, `.cast self 20478 triggered` x150 (1 s apart) on a selected Baron Geddon, the same call as boss_baron_geddon.cpp:98-100; before the core fix about 4 % read Resist (8 of 150), after it none.",
          "One is a god; the Armageddon's pacify and root on Geddon do not matter here."])


def card_golemagg_ragers_die():
    """GO-M7: the Core Ragers die with Golemagg (boss_golemagg.cpp:212-217, rows:L242): his death line comes first, theirs within seconds; none before it."""
    name, ent, guid = "Golemagg the Incinerator", 11988, 56684
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(8), Z.pick(name, every=0.5, mx=16), Z.mark("kb"),
                                         Z.kill_to_death(name, mk="kd"), Z.w(6), Z.mark("ke")]
    c = [Z.prem_att(ent),
         Z.E("hp- 11988 0/", "wire", after="kb", within=60, mn=1, premise=True, quote="Golemagg dies to the raid's damage (`.damage`); otherwise cannot judge"),
         Z.F("hp- 11672 0/", "wire", after="pw", before="kb", quote="no Core Rager dies while Golemagg lives (they refuse to die: boss_golemagg.cpp:177-208)"),
         Z.E("hp- 11672 0/", "wire", after="kd", within=10, mn=1, quote="GO-M7 a Core Rager dies with Golemagg (boss_golemagg.cpp:212-217, rows:L242)")]
    fight = Z.Step("Fight", "Golemagg is killed: his Core Ragers die with him", a, c)
    card("mc-golemagg-ragers-die", "Golemagg", "Molten Core: Golemagg's Core Ragers die with him", Z.finish(st, [fight]), 150,
         ["SHEET row GO-M7. The rager that refuses to die while he lives (GO-M6) stays with the old card until its emote line is shown on the chat log."])


def card_garr_eruption():
    """G-M6: at six minutes Garr forces a Firesworn to erupt (20482); it casts Massive Eruption 20483, and its later death casts no Eruption 19497
    (boss_garr.cpp:115-132, :155-162, :200-227). Seven of the eight Firesworn are killed first so the list holds only the one Garr forces.
    Not a port: old a27p6 judges G-M7 (Separation Anxiety) and that a banished Firesworn does not erupt; this card is new from the C++ and rows,
    and only the reselect step logic is reused from a27p6."""
    name, ent, guid = "Garr", 12057, 56609
    st = setup("Setup: a new instance at %s, selected" % name, name, guid, trace=True)
    a = Z.pull_boss(ent, name, guid) + [
        Z.w(2), Z.mark("kb"),
        Z.until("trtk = trtk or 0 if trtkn('Firesworn', '%s') then trtk = trtk + 1 end return trtk >= 4" % Z.GM_KILL,
                every=0.5, mx=120, c="FALLBACK: the raid kills seven of the eight Firesworn, one GM hit each; the last one is left for Garr's six-minute eruption"),
        Z.w(1)] + Z.stop_melee() + [
        Z.mark("ke"),
        Z.wait_for("chat", "forces one of his Firesworn", 400, after="ke", mk="em", c="Garr's six-minute emote: he forces one of his Firesworn to erupt"),
        Z.w(6), Z.mark("fe")]
    # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L230, L232 part of G-M6 is unread.
    # UNVERIFIED: that the triggered 20482 and 20483 casts write no `start` line; the clauses take the `spell` line either way.
    # UNVERIFIED: a Firesworn that takes its own 20483 either survives (the fk..fe window reads its later death) or dies of it
    # (the death comes before fk, so the premise after fk and the F window are vacuous); the first lab run decides.
    c = [Z.prem_att(ent),
         Z.E("hp- 12099 0/", "wire", after="kb", before="ke", mn=4, mx=7, premise=True,
             quote="G-M6: four to seven of the eight Firesworn die to the raid's damage (the kill loop counts one low: r12800 killed all eight at 7); otherwise cannot judge"),
         Z.E("spell 20483 by 12099", "wire", after="ke", within=400, mn=1, any_=["start 20483 by 12099 "],
             quote="G-M6 the Firesworn hit by 20482 casts Massive Eruption 20483 (boss_garr.cpp:220-227; rows:L230, L232)"),
         Z.E("hp- 12099 0/", "wire", after="em", before="fe", mn=1,
             quote="G-M6: the erupting Firesworn dies of its own Massive Eruption right after the emote; its death is read"),
         Z.F("spell 19497 by 12099", "wire", after="em", before="fe", any_=["start 19497 by 12099 "],
             quote="G-M6 no Eruption 19497 after the forced 20482 (boss_garr.cpp:200-218; rows:L232)")]
    fight = Z.Step("Fight", "Seven Firesworn die; at six minutes the last erupts (20482, then 20483) and its death brings no Eruption", a, c)
    card("mc-garr-eruption", "Garr", "Molten Core: Garr's six-minute eruption (20482 -> Massive Eruption 20483, no Eruption after)", Z.finish(st, [fight]), 520,
         ["SHEET row G-M6. Garr's explosion timer is 360 s (boss_garr.cpp:155-162): the card plays it out in real time and kills seven of the eight Firesworn so the list holds only the one Garr forces.",
          "New from the C++ and rows, no old card judged G-M6; only the reselect step logic is reused",
          "from old a27p6 (it judges G-M7 and that a banished Firesworn does not erupt).",
          "UNVERIFIED: the 20482 trigger and the Firesworn's 20483 are triggered casts and write no `start` line.",
          "(the clauses take the `spell` line either way.)",
          "UNVERIFIED: a Firesworn that takes its own 20483 survives (the card then reads its later death) or dies of it.",
          "(the death and the no-Eruption window are then vacuous; the first lab run decides.)",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L230, L232 side is unread."])


def card_golemagg_reset():
    """GO-M5: Reset kills and respawns the Core Ragers within 150 yd (boss_golemagg.cpp:75-85). One leaves Golemagg's leash; the reset
    kills the ragers and they are back at his spot.
    Not a port: old b320g / a27w1 judge only Golemagg's enrage and the wipe; this card is new from the C++ and rows, and only the
    hop/wipe step logic is reused from them."""
    name, ent, guid = "Golemagg the Incinerator", 11988, 56684
    st = setup("Setup: a new instance at %s, selected" % name, name, guid, trace=True)
    up = "return 'rager=' .. (UnitName('target') == 'Core Rager' and not UnitIsDead('target') and 'alive' or 'no')"
    a = Z.pull_boss(ent, name, guid) + [Z.w(4)] + Z.stop_melee() + [
        Z.mark("rb"), Z.pick("Core Rager", every=0.5, mx=16), Z.w(1), Z.mark("r0"),
        Z.lua(up, "the Core Rager before the reset"), Z.w(0.5), Z.mark("r0e"),
        Z.mark("go"), Z.say(".gm on", "FALLBACK: GM for the hop that makes Golemagg evade"), Z.w(1),
        Z.say(".go creature 56787", "FALLBACK: One leaves Golemagg's leash (a Firelord about 90 yd off)"), Z.w(14),
        Z.say(".go creature 56684", "FALLBACK: One back at Golemagg's spot"), Z.w(8),
        Z.say(".gm off", "One is a player again"), Z.w(2), Z.say(".gm visible on", "FALLBACK: the lab account logs in GM-invisible"), Z.w(1),
        Z.mark("back"), Z.w(10)]
    # END STATE: after the reset (a generous wait) Golemagg and both Core Ragers are alive, at full health, at their spawn spot.
    # The kill/respawn path itself differs by design (rows: a JUST_DIED respawn; C++: DealDamage + Respawn) and is only a note.
    # Spawn spots from the wire's first sight of the room: Golemagg 793.2/-998.3, rager 56685 785.6/-974.3, rager 56699 783.4/-1017.1.
    full = "return 'full=' .. tostring(UnitName('target') == '%s' and not UnitIsDead('target') and UnitHealth('target') == UnitHealthMax('target'))"
    for i, (g, nm, tag) in enumerate([(56684, "Golemagg the Incinerator", "g"), (56685, "Core Rager", "a"), (56699, "Core Rager", "b")]):
        a += [Z.say(".go creature %d" % g, "FALLBACK: One to the unit's own spawn spot, to read its end state"), Z.w(3),
              Z.say(".gm on", "FALLBACK: a GM reads without being a target"), Z.w(1), Z.CLEAR, Z.pick(nm, every=0.5, mx=16), Z.w(1),
              Z.mark("s" + tag), Z.say(".gps", "FALLBACK, a GM read: the unit's position"), Z.w(1.5),
              Z.lua(full % nm, "the unit alive and at full health"), Z.w(1), Z.mark("e" + tag)]
    # UNVERIFIED: that the picked `Core Rager` next to each spawn guid is that rager (the hop puts One at its current spot).
    # UNVERIFIED: that `.gps` with a selected creature prints the creature's position (the ZG cards' ai_read relies on it).
    c = [Z.prem_att(ent),
         Z.E("rager=alive", "lua", after="r0", before="r0e", mn=1, premise=True,
             quote="GO-M5: a Core Rager stands alive at the pull; otherwise the reset has nothing to reset"),
         Z.E("full=true", "lua", after="sg", before="eg", mn=1,
             quote="GO-M5 end state: Golemagg is alive and at full health after the reset (boss_golemagg.cpp:64-86; rows:L241)"),
         Z.E("X: 793.", "chat", after="sg", before="eg", mn=1, any_=["X: 792.", "X: 794."],
             quote="GO-M5 end state: Golemagg is back at his spawn spot (793.2 / -998.3, within about 1 yd of x)"),
         Z.E("Y: -998.", "chat", after="sg", before="eg", mn=1, any_=["Y: -997.", "Y: -999."],
             quote="GO-M5 end state: Golemagg's y at the spawn spot"),
         Z.E("full=true", "lua", after="sa", before="ea", mn=1,
             quote="GO-M5 end state: Core Rager 56685 is alive and at full health after the reset (rows: respawn of a JUST_DIED rager)"),
         Z.E("X: 785.", "chat", after="sa", before="ea", mn=1, any_=["X: 784.", "X: 786."],
             quote="GO-M5 end state: Core Rager 56685 at its spawn spot (785.6 / -974.3)"),
         Z.E("Y: -974.", "chat", after="sa", before="ea", mn=1, any_=["Y: -973.", "Y: -975."],
             quote="GO-M5 end state: Core Rager 56685's y"),
         Z.E("full=true", "lua", after="sb", before="eb", mn=1,
             quote="GO-M5 end state: Core Rager 56699 is alive and at full health after the reset"),
         Z.E("X: 783.", "chat", after="sb", before="eb", mn=1, any_=["X: 782.", "X: 784."],
             quote="GO-M5 end state: Core Rager 56699 at its spawn spot (783.4 / -1017.1)"),
         Z.E("Y: -1017.", "chat", after="sb", before="eb", mn=1, any_=["Y: -1016.", "Y: -1018."],
             quote="GO-M5 end state: Core Rager 56699's y")]
    fight = Z.Step("Fight", "Golemagg is pulled, then left: his reset kills the Core Ragers and they come back", a, c)
    card("mc-golemagg-reset", "Golemagg", "Molten Core: Golemagg's reset leaves him and his Core Ragers alive, full and at their spawn spots", Z.finish(st, [fight]), 90,
         ["SHEET row GO-M5. One pulls Golemagg, then hops to the Firelord about 90 yd off and back: the evade runs Reset(), which kills every Core Rager 11672 within 150 yd and respawns it (boss_golemagg.cpp:75-85).",
          "New from the C++ and rows, no old card judged GO-M5; only the hop/wipe step logic is reused",
          "from old b320g / a27w1 (they judge the enrage and the wipe).",
          "Note, not judged: C++ kills and respawns each rager (an `hp- 11672 0/` line); rows respawn a JUST_DIED rager and show none (director 2026-12-06: accepted). The END STATE is judged on both worlds.",
          "UNVERIFIED: the `hp- 11672 0/` line of Reset's self-kill is assumed; the card reads it.",
          "(DealDamage to the rager's own health, then Respawn.)",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L241 side is unread."])


def card_golemagg_rager_heal():
    """GO-M6: the Core Rager refuses to die while Golemagg lives: a lethal hit and a hit taken while already below 50 % both show the
    low-health emote and heal it to full (boss_golemagg.cpp:177-208).
    Not a port: old b320g / a27w1 judge only Golemagg's enrage and the wipe; this card is new from the C++ and rows, and only the
    hop and reselect step logic is reused from them."""
    name, ent, guid = "Golemagg the Incinerator", 11988, 56684
    st = setup("Setup: a new instance at %s, selected" % name, name, guid, trace=True)
    hp = "return 'rager hp=' .. math.floor(UnitHealth('target') * 100 / UnitHealthMax('target'))"
    full = "return 'rager full=' .. (UnitHealth('target') * 100 >= UnitHealthMax('target') * 99 and 'yes' or 'no')"
    up = "return 'rager up=' .. (UnitName('target') == 'Core Rager' and not UnitIsDead('target') and 'yes' or 'no')"
    a = Z.pull_boss(ent, name, guid) + [Z.until("return GetTime() - trtA >= 6", every=0.5, mx=12, face=True,
                                                c="the hold lasts 4 s more, the player re-facing the boss every tick (w2: the swing was refused, wrong way)")] + Z.stop_melee() + [
        Z.mark("rb"),
        Z.until("ClearTarget() TargetByName('Core Rager', true) return UnitName('target') == 'Core Rager' and not UnitIsDead('target')",
                every=0.5, mx=16, c="a living Core Rager is selected"),
        Z.FACE,   # the hold ended facing Golemagg: One's swing at the rager is refused "facing" without this
        Z.w(1), Z.mark("r0"), Z.lua(hp, "the rager's health before the hits"), Z.w(0.5), Z.mark("r0e"),
        Z.mark("r1e"),
        # UNVERIFIED: UnitHealthMax('target') is a real maximum for a non-party target (a creature); a 0 would make the 55 % hit 0.
        Z.lua("local mx = UnitHealthMax('target') SendChatMessage('.damage ' .. math.floor(mx * 0.55), 'SAY') return 'hit 55'",
              "FALLBACK: a hit of 55 % of its maximum leaves the rager at 45 %; no refusal (the C++ checks its health before the damage)"),
        Z.w(0.3),
        Z.say(".damage 1", "one point while the rager is already below 50 %: the refusal triggers (One's own swing may be first)"),
        Z.wait_for("chat", "refuses to die", 10, after="r1e", mk="em1", c="GO-M6: the rager's low-health emote after the below-50 % hit"),
        Z.w(1), Z.lua(full, "the rager's health after the below-50 % hit"), Z.w(0.5), Z.mark("r2e"),
        Z.say(Z.GM_HIT_FLAT % 3000000, "FALLBACK: a lethal GM hit on the Core Rager (the raid's killing blow)"),
        Z.wait_for("chat", "refuses to die", 10, after="r2e", mk="em2", c="GO-M6: the rager's low-health emote after the lethal hit"),
        Z.w(1), Z.lua(up, "the rager is still alive after the lethal hit"), Z.w(0.5), Z.mark("r3e")]
    # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L243-244 side of GO-M6 is unread.
    c = [Z.prem_att(ent),
         Z.E("rager hp=100", "lua", after="r0", before="r0e", mn=1, premise=True,
             quote="GO-M6: a living Core Rager at full health is selected before the hits"),
         Z.E("refuses to die", "chat", after="r1e", within=10, mn=1,
             quote="GO-M6 a hit taken while already below 50 % (the 55 % hit's follower, One's swing or the one point): the Core Rager refuses to die (boss_golemagg.cpp:177-208; rows:L243-244)"),
         Z.E("rager full=yes", "lua", after="em1", before="r2e", mn=1,
             quote="GO-M6 after the below-50 % hit he is healed (boss_golemagg.cpp:177-208; rows:L243-244)"),
         Z.E("refuses to die", "chat", after="r2e", within=10, mn=1,
             quote="GO-M6 a lethal hit while Golemagg lives: the Core Rager refuses to die again (boss_golemagg.cpp:177-208; rows:L243-244)"),
         Z.E("rager up=yes", "lua", after="em2", before="r3e", mn=1,
             quote="GO-M6 after the lethal hit he is still alive (boss_golemagg.cpp:177-208; rows:L243-244)"),
         Z.F("hp- 11672 0/", "wire", after="rb", before="r3e",
             quote="GO-M6 no Core Rager dies while Golemagg lives (boss_golemagg.cpp:177-208; rows:L243-244)")]
    fight = Z.Step("Fight", "A Core Rager takes a hit while below 50 % and a lethal hit: it refuses to die both times", a, c)
    card("mc-golemagg-rager-heal", "Golemagg", "Molten Core: a Core Rager refuses to die while Golemagg lives", Z.finish(st, [fight]), 90,
         ["SHEET row GO-M6. A 55 % hit leaves the rager at 45 %; the next point is taken while it is already below 50 %",
          "and triggers the refusal and the heal. Then a lethal hit from full health triggers it again and the rager survives.",
          "New from the C++ and rows, no old card judged GO-M6; only the hop and reselect step logic is reused",
          "from old b320g / a27w1 (they judge the enrage and the wipe).",
          "The emote is `Core Rager refuses to die while its master is in trouble.` (script_texts -1409002); the heal and the survival are the second half of the row.",
          "UNVERIFIED: UnitHealthMax('target') is assumed real for a creature target; a 0 would make the 55 % hit 0.",
          "UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree; the rows:L243-244 side is unread."])


def card_garr_firesworn():
    """G-M4 Thrash 8876 + Immolate 15733 on aggro, G-M5 Eruption 19497 on a normal death, G-M3 Garr's Enrage 19516 stack per Firesworn death
    (boss_garr.cpp:93-113, :192-218, rows:L229-232). A Firesworn is picked by name and killed by the raid's damage."""
    name, ent, guid, fs = "Garr", 12057, 56609, 12099
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.w(4), Z.mark("fb"), Z.pick("Firesworn", every=0.5, mx=16), Z.mark("fk"),
                                         Z.kill_to_death("Firesworn", mk="fd"), Z.w(4), Z.mark("fe")]
    c = [Z.prem_att(ent),
         Z.E("hp- 12099 0/", "wire", after="fk", within=40, mn=1, premise=True, quote="a Firesworn dies to the raid's damage (`.damage`); otherwise cannot judge"),
         Z.E("spell 20294 by 12099", "wire", after="pw", within=12, mn=1, quote="G-M4 Immolate 15733 is on the Firesworn from its aggro (boss_garr.cpp:192-198 Aggro(), triggered on itself; rows:L229/433): its proc 20294 hits the player (r534: 41x on w1, 28x on w2, first 0.4 s after the pull). Thrash 8876 has no wire line (U)"),
         Z.E("spell 19497 by 12099", "wire", after="fk", within=10, mn=1, any_=["start 19497 by 12099 "], quote="G-M5 a Firesworn's Eruption 19497 on a normal death (boss_garr.cpp:200-218, rows:L231)"),
         Z.E("aura+ 12057 19516", "wire", after="fk", within=10, mn=1, quote="G-M3 Garr's Enrage 19516 stacks on a Firesworn's death (boss_garr.cpp:93-113, rows:L231-232)")]
    fight = Z.Step("Fight", "A Firesworn is killed: Eruption and Garr's Enrage; its Thrash and Immolate came at the pull", a, c)
    card("mc-garr-firesworn", "Garr", "Molten Core: Garr's Firesworn (Thrash, Immolate, Eruption on death, Garr's Enrage)", Z.finish(st, [fight]), 150,
         ["SHEET rows G-M3, G-M4 (Immolate only, read through its proc 20294), G-M5. Not here: Massive Eruption G-M6 (needs the 6 min explosion: scaled row), Separation Anxiety G-M7 (a Firesworn beyond 45 yd from Garr: its own card, U until a way to pull one out is found).",
          "The Garr Enrage 19516 and Eruption 19497 lines were green in r534."])


# ---------------------------------------------------------------- the encounter slot (L-M4, GH-M5, MG-M7), the spit (MG-M1) and the look (MG-M6)
#
# UNVERIFIED: the slot is read with `.debug instancedata N`; its reply `Instance data N = V` in the chat log is the read the Blackfathom
# Deeps and Blackrock Depths cards use, but crates/trt/src/testrun (core_commands.rs, account.rs) is not in this worktree, so the command
# could not be re-read here. The first lab run is the probe.
# UNVERIFIED: the rows side of each slot number (rows:L...) is the SHEET's cite; sql/d6/molten_core_as_rows.sql is not in this worktree.
# The C++ cites below were read here (boss_lucifron.cpp, boss_gehennas.cpp, boss_magmadar.cpp, molten_core.h).


def slot(n, mk, v, quote, premise=False):
    """One `.debug instancedata N` read: the say, then the reply `Instance data N = V` (one clause per state)."""
    return ([Z.mark(mk), Z.say(".debug instancedata %d" % n, "FALLBACK, a GM read: instance slot %d" % n), Z.w(1.5)],
            Z.E("Instance data %d = %d" % (n, v), "chat", after=mk, within=5, mn=1, quote=quote, premise=premise))


def card_slot(cid, group, name, ent, guid, n, row, src, rows):
    """The encounter slot at the aggro (1), the evade (0) and the death (3). The evade is forced by `.gm on` (the BRD Magmus card's
    evade); the kill is a player's `.damage`, as in the other MC kill cards."""
    a = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at %s's spot" % name) + Z.ai_read(name)
    sa, sc = slot(n, "p0", 0, "%s: before the pull, in a fresh instance, slot %d = 0 (%s, %s)" % (row, n, src, rows), premise=True)
    st = Z.setup_step("Setup: a new instance at %s, selected" % name, a + sa, Z.ai_checks(name) + [sc])
    a = Z.pull_boss(ent, name, guid)
    sa, sc = slot(n, "d1", 1, "%s: the aggro writes slot %d = 1 (%s, %s)" % (row, n, src, rows))
    fight = Z.Step("Fight", "%s is pulled: the aggro writes his slot %d = 1" % (name, n), a + [Z.w(1)] + sa, [Z.prem_att(ent), sc])
    # UNVERIFIED: `.gm on` (a GM is no one to fight) is the evade the BRD Magmus card uses; not run on the MC bosses here.
    a = [Z.mark("ev"), Z.say(".gm on", "FALLBACK: One is a GM, so the boss has no one to fight and evades"), Z.w(1),
         Z.wait_for("wire", "attack stop by %d" % ent, 30, after="ev", c="the evade: the boss stops attacking One"), Z.w(3)]
    sa, sc = slot(n, "d0", 0, "%s: the evade writes slot %d back to 0 (%s, %s)" % (row, n, src, rows))
    a += sa
    c = [Z.E("attack stop by %d" % ent, "wire", after="ev", within=30, mn=1, premise=True,
             quote="the boss evades (a GM is no one to fight); otherwise the reset's slot %d = 0 cannot be judged" % n), sc]
    evade = Z.Step("Evade", "One turns GM: %s evades, his slot goes back to 0" % name, a, c)
    a = Z.hop_to(guid, "One beside the boss again, where he stands now", wait=1) + [
        Z.say(".gm off", "One is a player: the kill is a player's damage"), Z.w(1), Z.say(".gm visible on", "FALLBACK, setup: One is visible"),
        Z.w(0.5), Z.pick(name), Z.w(0.5), Z.mark("kb")]
    a += [Z.kill_to_death(name, mk="kd"), Z.w(2)]
    sa, sc = slot(n, "d3", 3, "%s: the death writes slot %d = 3 (%s, %s)" % (row, n, src, rows))
    a += sa
    c = [Z.E("hp- %d 0/" % ent, "wire", after="kb", within=60, mn=1, premise=True,
             quote="%s dies to `.damage`; otherwise the death's slot %d = 3 cannot be judged" % (name, n)), sc]
    death = Z.Step("Death", "%s dies to the raid's damage: the death writes his slot %d = 3" % (name, n), a, c)
    card(cid, group, "Molten Core: %s's encounter slot %d" % (name, n), Z.finish(st, [fight, evade, death]), 150,
         ["SHEET row %s: the encounter slot %d is written at the aggro (1), the evade (0) and the death (3)." % (row, n),
          "The slot is read with `.debug instancedata %d`; the reply `Instance data %d = V` lands in the chat log (the Blackfathom Deeps and Blackrock Depths cards' read)." % (n, n),
          "One is a god; the evade is forced by `.gm on` (a GM is no one to fight, the BRD Magmus card's evade), and the kill is a player's `.damage`, one GM hit over his health."])


def trace_mark(tag):
    """`.trace mark mc-<tag>` inside the instance: its reply names the trace file the run's harvest reads (the BWL cards' trace mark).
    UNVERIFIED: the command and the harvest are the BWL cards' path; crates/trt is not in this worktree, so the first lab run is the probe."""
    m = "tm_" + tag
    return [Z.mark(m), Z.say(".trace mark mc-%s" % tag, "FALLBACK, a GM read: the trace file of this instance"),
            Z.wait_for("chat", "trace mark mc-%s" % tag, 10, after=m, c="the trace mark's reply names the instance's trace file"), Z.w(0.5)]


def card_magmadar_spit():
    """MG-M1: Magma Spit 19449 on himself at his spawn and again after an evade (boss_magmadar.cpp:60-61, rows:L194-195).
    UNVERIFIED: the spawn's and the evade's `aura_add` are read from the trace; that the aura is stripped at the reset (so Reset's
    `if (!HasAura)` casts it again) is the engine's IsAuraRemovedOnEvade, not run here. The line's shape
    (`aura_add by <caster> on <target> <id>`) is the BWL cards' line; the first lab run is the probe."""
    name, ent, guid = "Magmadar", 11982, 56683
    # the mark sits 2 s before the hop: the trace clock reads up to a second earlier than a client mark, so the window must open below the spawn
    a = Z.start_acts() + to_outside() + [Z.mark("sp"), Z.w(2)] + Z.hop_to(guid, "into a fresh instance at %s's spot" % name) + trace_mark("spit") + Z.ai_read(name)
    c = [Z.E("spell_go by 11982 on 11982 19449", "trace", after="sp", within=5, mn=1,
             quote="MG-M1: at a fresh spawn Magmadar puts Magma Spit 19449 on himself (boss_magmadar.cpp:60-61, rows:L194-195)")] + Z.ai_checks(name)
    st = Z.setup_step("Setup: a new instance at Magmadar: his spawn self-buff", a, c)
    fight = Z.Step("Fight", "Magmadar is pulled as a player: the fight the evade ends", Z.pull_boss(ent, name, guid), [Z.prem_att(ent)])
    a = [Z.mark("ev"), Z.w(1, "the window's start sits one second before the evade: the trace clock is an estimate (+0.56 s in one run, +0.68 s in another) and the reset cast shares the evade's own instant, so a start at the say could land after the cast (mc-magmadar-spit 20261221-153204)"), Z.say(".gm on", "FALLBACK: One is a GM, so the boss has no one to fight and evades"), Z.w(1),
         Z.wait_for("wire", "attack stop by %d" % ent, 30, after="ev", c="the evade: the boss stops attacking One"), Z.w(2)]
    c = [Z.E("attack stop by %d" % ent, "wire", after="ev", within=30, mn=1, premise=True,
             quote="the boss evades (a GM is no one to fight); otherwise the reset's spit cannot be judged"),
         Z.E("spell_go by 11982 on 11982 19449", "trace", after="ev", within=9, mn=1,
             quote="MG-M1: after the evade the reset puts Magma Spit 19449 back on him (boss_magmadar.cpp:60-61, rows:L194-195)")]
    card("mc-magmadar-spit", "Magmadar", "Molten Core: Magmadar's Magma Spit on himself", Z.finish(st, [fight, Z.Step("Evade", "One turns GM: Magmadar evades; the reset puts his Magma Spit back", a, c)]), 150,
         ["SHEET row MG-M1: Magma Spit 19449 is kept on Magmadar at his spawn and again after an evade (boss_magmadar.cpp:60-61, rows:L194-195).",
          "Read from the server trace: `spell_go by 11982 on 11982 19449`; the Setup's `.trace mark mc-spit` names the instance's trace file (the BWL cards' trace mark).",
          "One is a god; the evade is forced by `.gm on` after a pull (a GM is no one to fight)."])


def card_magmadar_look():
    """MG-M6: after a Lava Bomb Magmadar turns to the bombed player for 800 ms, then back to his victim (boss_magmadar.cpp:140-150,
    rows:L394, L397). UNVERIFIED: the turn itself has no wire line and no trace event (SetInFront / SetTargetGuid send none: the trace's
    events are casts, auras, hits, deaths and movement), so the row is kept as an expectation on the bomb's cast alone, not faked."""
    name, ent, guid = "Magmadar", 11982, 56683
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.keep_hold("trtA", 22, name), Z.w(1)]
    c = [Z.prem_att(ent),
         Z.E("start 19411 by 11982 ", "wire", anchor=Z.att(ent), anchor_log="wire", after="pw", plus=11, within=10, mn=1,
             any_=["start 20474 by 11982 "],
             quote="MG-M6: the Lava Bomb whose cast is the look's trigger: 19411 on a non-mana player (first at 12 s) or 20474 on one with mana (first at 18 s) (boss_magmadar.cpp:106-150, rows:L394, L397)")]
    fight = Z.Step("Fight", "Magmadar is pulled and casts his first Lava Bomb: the cast the 800 ms look follows", a, c)
    card("mc-magmadar-look", "Magmadar", "Molten Core: Magmadar's look at the bombed player", Z.finish(st, [fight]), 120,
         ["SHEET row MG-M6: after a Lava Bomb Magmadar turns to the bombed player for 800 ms and then back to his victim (boss_magmadar.cpp:140-150, rows:L394, L397).",
          "The turn itself is not read: no wire line and no trace event carries a facing or target change, so the card reads the bomb's cast, the turn's trigger, and the row stays an expectation until a facing read exists.",
          "The bomb's own timers are mc-magmadar-timers: this card stops at the first cast."])
def trace_mark(tag):
    """`.trace mark` names the instance's trace file for the run's harvest (a `.go creature` hop names no map)."""
    m = "tm_" + tag
    return [Z.mark(m), Z.say(".trace mark mc-%s" % tag, "FALLBACK, a GM read: the trace file of this instance"),
            Z.wait_for("chat", "trace mark mc-%s" % tag, 10, after=m), Z.w(0.5)]


# UNVERIFIED: `sql/d6/molten_core_as_rows.sql` is not in this worktree, so rows:L233 is unchecked.
def card_garr_separation():
    """G-M7: Separation Anxiety 23492 on a Firesworn beyond 45 yd from Garr, 10 s after it has a victim, then 5 s after a cast, only if the aura is gone
    (boss_garr.cpp:234-256, rows:L233); a Firesworn within 45 yd never casts it.
    UNVERIFIED: the trace shape `aura_add by <entry> on <entry> <spell>` is a guess; the first lab run is the probe.
    UNVERIFIED: the second application assumes the 23492 aura lasts under 5 s; the C++ casts only when the Firesworn has no 23492 and its duration is not checked anywhere.
    UNVERIFIED: no `.go xyz` moves a creature; the selected Firesworn is moved with the core's `.npc move` (Commands.cpp:10930), which
    respawns it at One and so runs its Reset (the 10 s timer). Its 5 s respawn pacify is waited out before the re-pull. The first lab run is the probe.
    """
    name, ent, guid, fs = "Garr", 12057, 56609, 12099
    a = Z.start_acts() + to_outside() + Z.hop_to(guid, "into a fresh instance at Garr's spot")
    a += trace_mark("garrsep") + Z.ai_read(name)
    st = Z.setup_step("Setup: a new instance at Garr, selected", a, Z.ai_checks(name))
    near = Z.pull_boss(ent, name, guid) + [Z.w(4), Z.mark("cb"),
            Z.pick("Firesworn", every=0.5, mx=16), Z.w(0.5), Z.mark("cd"),
            Z.say(".damage 1", "FALLBACK: a GM hit pulls the Firesworn; it has a victim within 45 yd of Garr"), Z.w(1),
            Z.lua("return 'fw=' .. (UnitName('target') == 'Firesworn' and UnitAffectingCombat('target') and 'fight' or 'other')",
                  "the selected Firesworn fights One, within 45 yd of Garr"),
            Z.w(11), Z.mark("ce")]
    nc = [Z.prem_att(ent),
          Z.E("fw=fight", "lua", after="cd", within=6, mn=1, premise=True,
              quote="the selected unit is an alive Firesworn in combat; otherwise the near clause cannot be judged"),
          Z.F("aura_add by %d on %d 23492" % (fs, fs), "trace", after="cb", before="ce",
              quote="G-M7: a Firesworn within 45 yd of Garr gets no Separation Anxiety (boss_garr.cpp:234-256, rows:L233)")]
    s1 = Z.Step("Near", "One pulls Garr and hits a Firesworn beside him: within 45 yd it gets no Separation Anxiety", near, nc)
    far = [Z.say(".gm on", "FALLBACK: GM for the move"), Z.w(1),
           Z.say(".go xyz 847.103 -816.153 -229.775 409", "FALLBACK: One (GM) at Ragnaros's lair, far from Garr and from any pack (the Majordomo spot was full of packs, r13000)"), Z.w(8),
           Z.say(".npc move 56626", "FALLBACK, a GM move by guid (the .go xyz drops the selection: r16800 `Incorrect syntax`): Firesworn 56626 is respawned at One, beyond 45 yd from Garr"), Z.w(12),
           Z.say(".gm off", "One is a player again: the Firesworn must take him as its victim"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
           Z.pick("Firesworn", every=0.5, mx=16), Z.w(0.5), Z.mark("fa"),
           Z.say(".damage 1", "FALLBACK: a GM hit pulls the Firesworn; its respawn reset the 10 s timer"), Z.w(1),
           Z.lua("return 'fw=' .. (UnitName('target') == 'Firesworn' and UnitAffectingCombat('target') and 'fight' or 'other')",
                 "the Firesworn fights One, far from Garr"),
           Z.w(24)]
    # UNVERIFIED: the trace line shape `aura_add by <entry> on <entry> <spell>` is a guess; the first lab run is the probe.
    # UNVERIFIED: the second application assumes 23492 lasts under 5 s; the C++ casts only when !HasAura and its duration is not checked.
    fc = [Z.E("fw=fight", "lua", after="fa", within=6, mn=1, premise=True,
              quote="the Firesworn stands beyond 45 yd from Garr and attacks One; otherwise the far clauses cannot be judged"),
          Z.E("aura_add by %d on %d 23492" % (fs, fs), "trace", after="fa", within=12, mn=1,
              quote="G-M7: beyond 45 yd from Garr it gets Separation Anxiety 23492, 10 s after it has a victim (boss_garr.cpp:234-256, rows:L233)"),
          Z.E("aura_add by %d on %d 23492" % (fs, fs), "trace", anchor="aura_add by %d on %d 23492" % (fs, fs), anchor_log="trace",
              after="fa", plus=4, within=3, mn=1,
              quote="G-M7: a second application about 5 s later (the timer is set to 5 s after a cast, boss_garr.cpp:234-256)")]
    s2 = Z.Step("Far", "One takes the same Firesworn to the lair spot and pulls it: beyond 45 yd it gets Separation Anxiety, twice", far, fc)
    card("mc-garr-separation", "Garr", "Molten Core: Garr's Separation Anxiety (a Firesworn beyond 45 yd)", Z.finish(st, [s1, s2]), 220,
         ["SHEET row G-M7: Separation Anxiety 23492 on a Firesworn beyond 45 yd from Garr, first 10 s after it has a victim,",
          "then 5 s after a cast, only if the aura is gone (boss_garr.cpp:234-256, rows:L233).",
          "The near clause is the control: none within 45 yd.",
          "UNVERIFIED: `sql/d6/molten_core_as_rows.sql` is not in this worktree; rows:L233 is unchecked here.",
          "UNVERIFIED: the trace line shape `aura_add by 12099 on 12099 23492` is a guess; the first lab run is the probe.",
          "UNVERIFIED: the second application assumes the 23492 aura lasts under 5 s;",
          "the C++ casts only when the Firesworn has no 23492 and the spell's duration is not checked anywhere,",
          "so the first run is the probe.",
          "UNVERIFIED: no `.go xyz` moves a creature; the selected Firesworn is moved with the core's `.npc move`",
          "(Commands.cpp:10930), which respawns it at One (Reset: 10 s timer) and its 5 s respawn pacify is waited out.",
          "The first lab run is the probe.",
          "The trace is `.trace mark`ed: a `.go creature` hop names no map for the harvest."])


INC, INC_E, INC_G = "Incindis", 52145, 2591475
EGG_L, EGG_S = 52147, 52146


# UNVERIFIED: `sql/d6/molten_core_as_rows.sql` is not in this worktree, so rows:L288 and rows:L289 are unchecked.
def card_incindis_reset():
    """I-M6: Incindis's Reset despawns the eggs he summoned (boss_incindis.cpp:58-66, rows:L289): pull him, take the eggs at 50 %,
    leave to a Firelord about 200 yd off (the evade), come back: the eggs are gone on his home spot."""
    st = setup("Setup: a new instance at Incindis, selected", INC, INC_G)
    a = [Z.mark("pw"), Z.say(".gm off", "One is a player: Incindis must take him as his victim"), Z.w(1),
         Z.say(".gm visible on"), Z.w(0.5), Z.pick(INC, every=0.5, mx=16), Z.w(0.5),
         Z.say(".damage 1", "FALLBACK: a GM hit pulls Incindis"), Z.w(1),
         Z.lua("return 'inc=' .. (UnitName('target') == 'Incindis' and UnitAffectingCombat('target') and 'fight' or 'other')",
               "Incindis fights One")]
    a += Z.push_to(INC, 47, mk="e1", dmg=30000) + [Z.w(2),
          Z.say(".npc near 40", "FALLBACK, a GM read: the eggs near One"), Z.w(3),
          Z.say(".gm on", "FALLBACK: GM for the leave"), Z.w(1),
          Z.say(".go xyz 1151.55 -763.216 -138.69 409", "FALLBACK: One leaves for a Firelord about 200 yd off; Incindis evades and resets"), Z.w(14),
          Z.say(".go creature %d" % INC_G, "FALLBACK: One is back at Incindis's home"), Z.w(4),
          Z.mark("e2"), Z.say(".npc near 40", "FALLBACK, a GM read: the eggs near One after the reset"), Z.w(8)]
    c = [Z.E("inc=fight", "lua", after="pw", within=6, mn=1, premise=True,
             quote="Incindis fights One after the pull; otherwise cannot judge"),
         Z.E("entry %d" % EGG_L, "chat", after="e1", within=8, mn=1, any_=["entry %d" % EGG_S],
             quote="I-M6 / I-M4 (the eggs the reset must remove): at 50 % one large 52147 and two small 52146 eggs stand within 15 yd (boss_incindis.cpp:99-105, rows:L288)"),
         # UNVERIFIED: the `.npc near` reply text `Found near` is a guess; the first lab run is the probe.
         Z.E("Found near", "chat", after="e2", within=6, mn=1, premise=True,
             quote="the `.npc near 40` after the reset answered; otherwise the eggs' absence cannot be judged"),
         Z.F("entry %d" % EGG_L, "chat", after="e2", within=6, any_=["entry %d" % EGG_S],
             quote="I-M6: home / Reset: the eggs are gone (boss_incindis.cpp:58-66, rows:L289)")]
    fight = Z.Step("Reset", "Incindis is pulled, his eggs read, then One leaves so he evades: back home the eggs are gone", a, c)
    card("mc-incindis-reset", "Incindis", "Molten Core: Incindis's eggs are gone after his reset", Z.finish(st, [fight]), 160,
         ["SHEET row I-M6: home / Reset despawns the eggs (boss_incindis.cpp:58-66, rows:L289). The eggs are read by `.npc near 40` (entry 52147 large, 52146 small), the old a27w3c card's read.",
          "UNVERIFIED: `sql/d6/molten_core_as_rows.sql` is not in this worktree; rows:L288 and rows:L289 are unchecked here.",
          "UNVERIFIED: the `.npc near` reply text `Found near` is a guess; the first lab run is the probe.",
          "The leave is the old a27w3c form: a Firelord about 200 yd off, 14 s, then back; the reset is his evade at home."])
# ---------------------------------------------------------------- Sorcerer-Thane Thaurissan and the twin golems (T-M1..T-M7, TW-M1, TW-M2)
# UNVERIFIED: every `rows:L...` cite in this section is from the SHEET only: this worktree has no sql/d6/molten_core_as_rows.sql.
# The C++ cites are boss_thane.cpp / boss_twin_golems.cpp as read here.
THANE, THANE_E, THANE_G = "Sorcerer-Thane Thaurissan", 57642, 2591817
THANE_IMAGE = "Image of Sorcerer-Thane Thaurissan"
BASALTHAR, BASALTHAR_E, BASALTHAR_G = "Basalthar", 65020, 2591788
SMOLDARIS = "Smoldaris"


def hp_read(name, tag):
    """A health percent and a liveness read by exact name: trtpct picks the unit first, then the target is read."""
    n = Z.esc(name)
    return Z.lua("local p = trtpct('%s') return '%s=' .. math.floor(p + 0.5) .. ' alive=' .. (UnitIsDead('target') and 'no' or 'yes')" % (n, tag),
                 "FALLBACK, a health read: %s, rounded to a percent, and whether he still lives" % name)


def dead_read(name, tag):
    n = Z.esc(name)
    return Z.lua("ClearTarget() TargetByName('%s', true) return '%s=' .. (UnitIsDead('target') and 'true' or 'false')" % (n, tag),
                 "FALLBACK, a death read: a fresh exact-name pick of %s, then his corpse" % name)


def pull_flat(ent, name, guid):
    """A pull for a boss with no instance slot (Thane, the twins): a flat GM hit starts the fight, the old cards' `.damage 1`.
    Their aggro is not assumed: the fight starts on the hit, so no attack start line is waited for."""
    return Z.hop_to(guid, "One beside the boss again, where he stands now", wait=1) + [
            Z.mark("pw"), Z.say(".gm off", "One is a player beside the boss"), Z.w(1),
            Z.say(".gm visible on"), Z.w(0.5),
            Z.pick(name), Z.w(0.5), Z.FACE,
            Z.mark("pull"), Z.say(".damage 1", "the pull: a single flat GM hit starts the fight"),
            Z.stamp("trtA"), Z.MELEE_ON]


def card_thane_timers():
    """T-M1, T-M2, T-M4, T-M7: the arcane timers, the first and the stage Runes of Power, the two raid runes, the aggro and death yells,
    the image and the runes gone at death (boss_thane.cpp:36-62, :97-117, :135-159, :178-229). The rows cites are UNVERIFIED here."""
    st = setup("Setup: a new instance at Sorcerer-Thane Thaurissan's spot, selected", THANE, THANE_G)
    a = pull_flat(THANE_E, THANE, THANE_G)
    # UNVERIFIED: the clock is anchored on the aggro yell: the C++ starts the timers in UpdateAI once the boss is in combat, and
    # the yell is that start. The old card counted from its pull mark and saw the C++ ~3-4 s ahead of it (the boss aggroes the
    # visible player before `.damage 1`), so those pull offsets are not reused.
    tl = Z.TL("trtA", "t", anchor=("A new batch of jesters", "chat", "pw"), keep=THANE)
    c = [Z.E("hp- 57642 ", "wire", after="pull", within=6, mn=1, premise=True,
             quote="T-M1 premise: the flat pull hit lands; otherwise cannot judge"),
         Z.E("A new batch of jesters", "chat", after="pw", within=8, mn=1,
             quote="T-M7 his aggro yell -5764201 (boss_thane.cpp:135-137, rows:L359)"),
         Z.W(tl, "spell 52722 by 57642", 3, 8,
             "T-M1 Arcane Rupture 52722 at his victim: first at 5 s (boss_thane.cpp:42-48, rows:L355)"),
         Z.W(tl, "spell 52723 by 57642", 8, 14,
             "T-M1 Arcane Barrage 52723 at a random attacker: first at 10 s (boss_thane.cpp:50-60, rows:L356)"),
         Z.W(tl, "spell 52722 by 57642", 10, 15,
             "T-M1 Arcane Rupture 52722: again 6 s later (11 s) (boss_thane.cpp:47)"),
         Z.W(tl, "spell 52723 by 57642", 24, 30,
             "T-M1 Arcane Barrage 52723: again 16 s later (26 s) (boss_thane.cpp:59)"),
         Z.W(tl, "spell 52724 by 57642", 3, 8,
             "T-M2 Rune of Power 52724 at 5 s (boss_thane.cpp:108-117, rows:L360)"),
         # UNVERIFIED: 52729 is a triggered self cast; its wire shape (`spell`, `start` or `aura+`) was never read by an old card.
         Z.W(tl, "spell 52729 by 57642", 3, 8,
             "T-M2 Rune of Power 52729 with the first rune (both auras: boss_thane.cpp:112-113, rows:L360)"),
         Z.W(tl, "Witness the Emperor", 3, 9,
             "T-M2 the rune yell -5764204 with the first rune (boss_thane.cpp:110, rows:L360-363)", log="chat"),
         Z.W(tl, "spell 52725 by 57642", 17, 25,
             "T-M4 Rune of Detonation 52725, the first raid rune at 20 s (boss_thane.cpp:208-229, rows:L365)"),
         Z.W(tl, "Heed my call", 17, 25,
             "T-M4 the Detonation yell -5764205 (boss_thane.cpp:220, rows:L365)", log="chat"),
         Z.W(tl, "marked with the Rune of Detonation", 17, 26,
             "T-M4 the Detonation raid message -5764208 (boss_thane.cpp:221, rows:L366)", log="chat"),
         Z.W(tl, "spell 52726 by 57642", 37, 45,
             "T-M4 Rune of Combustion 52726, alternating at 40 s (boss_thane.cpp:213, rows:L365)"),
         Z.W(tl, "Flesh and bone", 37, 45,
             "T-M4 the Combustion yell -5764206 (boss_thane.cpp:215, rows:L365)", log="chat"),
         Z.W(tl, "marked with the Rune of Combustion", 37, 46,
             "T-M4 the Combustion raid message -5764207 (boss_thane.cpp:216, rows:L366)", log="chat"),
         Z.W(tl, "spell 52725 by 57642", 57, 65,
             "T-M4 Rune of Detonation 52725 again at 60 s, the alternation (boss_thane.cpp:208-229, rows:L365)")]
    tl.m(66)
    a += tl.acts() + [Z.w(1)]
    # T-M2's stage runes: a GM push under 75, 50 and 25 %, each followed by the rune cast and the same yell.
    for pct, mk, end, label in ((74, "h75", "e75", "75"), (49, "h50", "e50", "50"), (24, "h25", "e25", "25")):
        a += Z.push_to(THANE, pct, mk=mk, pre=mk + "b") + [Z.w(3), Z.mark(end)]
        c += [Z.E("spell 52724 by 57642", "wire", after=mk + "b", before=end, mn=1,
                  quote="T-M2 Rune of Power 52724 again at %s %% (boss_thane.cpp:178-203, rows:L360-363)" % label),
              Z.E("spell 52729 by 57642", "wire", after=mk + "b", before=end, mn=1,
                  quote="T-M2 Rune of Power 52729 with the rune at %s %% (boss_thane.cpp:178-203)" % label),
              Z.E("Witness the Emperor", "chat", after=mk + "b", before=end, mn=1,
                  quote="T-M2 the rune yell at %s %% (boss_thane.cpp:178-203, rows:L363)" % label)]
    # T-M7's death: the yell, the image gone (it was summoned at the 50 % stage) and the runes gone.
    a += [Z.w(2), Z.mark("k0"), Z.kill_to_death(THANE, mk="kd"), Z.w(4), Z.mark("ke"),
          Z.mark("la"), Z.say(".list auras", "FALLBACK, a GM read: the auras left on the corpse he still has selected"), Z.w(2), Z.mark("lae"),
          Z.mark("ig0"), here(THANE_IMAGE, "ig"), Z.w(1), Z.mark("ig1")]
    c += [Z.E("hp- 57642 0/", "wire", after="k0", within=60, mn=1, premise=True,
              quote="T-M7 premise: he dies to the raid's damage (`.damage`); otherwise the death cleanup cannot be judged"),
          Z.E("BE. PURGE", "chat", after="k0", within=10, mn=1,
              quote="T-M7 his death yell -5764202 (boss_thane.cpp:150-158, rows:L359, L369)"),
          Z.E("Target unit has ", "chat", after="la", before="lae", mn=1, premise=True,
              quote="T-M7 `.list auras` printed the corpse's aura-list header, so the forbid below has a chat line to judge"),
          Z.F("Rune of Power", "chat", after="la", before="lae", any_=["52724", "52729"],
              quote="T-M7 the runes are gone at his death: the aura list holds no Rune of Power (RemoveDynObject: boss_thane.cpp:156-157, rows:L368-369)"),
          Z.E(THANE_IMAGE + "=no", "lua", after="ig0", before="ig1", mn=1,
              quote="T-M7 the image is gone at his death (JustDied despawns it: boss_thane.cpp:152-156, rows:L368-369)")]
    fight = Z.Step("Fight", "the Thane's arcane timers, the stage runes, the two raid runes, then his death and cleanup", a, c)
    card("mc-thane-timers", "Sorcerer-Thane", "Molten Core: Sorcerer-Thane Thaurissan's timers and runes", Z.finish(st, [fight]), 180,
         ["SHEET rows T-M1, T-M2, T-M4, T-M7. Every Rows cite here (`rows:L355-369`) is UNVERIFIED: this worktree has no sql/d6/molten_core_as_rows.sql; the C++ cites are boss_thane.cpp as read here.",
          "Layer 3: the boss's own rows only. No lab aid: the GM hops to the boss in a fresh instance and pulls him; One is a god and the keep hold hits him a little every second so One stays his victim.",
          "T-M7's home cleanup is not read (an evade needs a wipe or a reset the card cannot build here); the aggro yell and the death cleanup are.",
          "The 52729 launch line and the raid-message lines -5764207 / -5764208 are UNVERIFIED: no old card read them, T-M2/T-M4 name them, so the lab run is their probe."])


def card_thane_home():
    """T-M7, the home half: when he evades, Reset() despawns the image and removes the Runes of Power (boss_thane.cpp:97-117 Reset, :135-159). One pulls him,
    pushes him under 50 % (the image comes, the first rune is up), then leaves his leash as a GM (the Golemagg card's hop) and comes back."""
    st = setup("Setup: a new instance at Sorcerer-Thane Thaurissan's spot, selected", THANE, THANE_G)
    a = pull_flat(THANE_E, THANE, THANE_G) + [Z.w(7)]
    a += Z.push_to(THANE, 49, mk="h50", pre="h50b") + [Z.w(4)]
    a += [Z.mark("b0"), Z.pick(THANE, every=0.5, mx=16), Z.w(0.5), Z.say(".list auras", "FALLBACK, a GM read: the auras on him before the evade"), Z.w(2), Z.mark("b0e"),
          Z.mark("ig0"), here(THANE_IMAGE, "ig"), Z.w(1), Z.mark("ig1"),
          Z.mark("go"), Z.say(".gm on", "FALLBACK: GM for the hop that makes him evade"), Z.w(1),
          Z.say(".go creature 56605", "FALLBACK: One leaves his leash (Lucifron's spot, the far end of the Core)"), Z.w(14),
          Z.say(".go creature %d" % THANE_G, "FALLBACK: One back at his spot"), Z.w(8),
          Z.mark("back"), Z.pick(THANE, every=0.5, mx=16), Z.w(0.5), Z.say(".list auras", "FALLBACK, a GM read: the auras on him after the evade"), Z.w(2), Z.mark("a0e"),
          Z.mark("ig2"), here(THANE_IMAGE, "ig"), Z.w(1), Z.mark("ig3")]
    c = [Z.prem_att(THANE_E),
         Z.E(THANE_IMAGE + "=yes", "lua", after="ig0", before="ig1", mn=1, premise=True,
             quote="T-M7 premise: his image stands before the evade (Mirror Image at 50 %); otherwise cannot judge"),
         Z.E("Rune of Power", "chat", after="b0", before="b0e", mn=1, any_=["52724", "52729"], premise=True,
             quote="T-M7 premise: a Rune of Power is on him before the evade; otherwise cannot judge"),
         Z.E(THANE_IMAGE + "=no", "lua", after="ig2", before="ig3", mn=1,
             quote="T-M7 home: the image is gone after the evade (Reset despawns it: boss_thane.cpp:97-100)"),
         Z.E("Target unit has ", "chat", after="back", before="a0e", mn=1, premise=True,
             quote="T-M7 premise: `.list auras` printed the aura-list header after the evade"),
         Z.F("Rune of Power", "chat", after="back", before="a0e", any_=["52724", "52729"],
             quote="T-M7 home: no Rune of Power is on him after the evade (RemoveDynObject in Reset: boss_thane.cpp:100-102)")]
    fight = Z.Step("Fight", "the Thane is pulled and pushed under 50 %, then left: his reset takes the image and the runes", a, c)
    card("mc-thane-home", "Sorcerer-Thane", "Molten Core: Sorcerer-Thane Thaurissan's evade cleanup (image and runes)", Z.finish(st, [fight]), 110,
         ["SHEET row T-M7, the home half. Hop and wipe logic as mc-golemagg-reset. UNVERIFIED: that Lucifron's spot is far enough to break his leash and that the evade runs in the 14 s away; "
          "the rune aura may come back with a fresh pull after he is home (he is out of combat then; the read is made at once)."])


def card_thane_runes_image():
    """T-M3, T-M5, T-M6: the rune kept up by the 2 s refresh, Mirror Image at 50 % and the image's own arcane casts
    (boss_thane.cpp:97-133, :205-206, :236-256). The rows cites are UNVERIFIED here."""
    st = setup("Setup: a new instance at Sorcerer-Thane Thaurissan's spot, selected", THANE, THANE_G)
    a = pull_flat(THANE_E, THANE, THANE_G)
    c = [Z.E("hp- 57642 ", "wire", after="pull", within=6, mn=1, premise=True,
             quote="T-M3 premise: the flat pull hit lands; otherwise cannot judge")]
    # T-M3: the rune is refreshed every 2 s after 7 s, so it is still on him at 8, 22, 42 and 62 s from the pull.
    elapsed = 0
    # q339/q340: the boss walks inside and out of the rune's circle on both worlds (his caster AI moves him a few yards, One's spot changes it), and the
    # aura follows the circle, so a presence read at one second reads his position, not the refresh. l8 stays (he is inside at 8 s on both worlds);
    # the refresh is read from the wire: a circle that is never refreshed expires and never puts the aura on him a SECOND time, a refreshed one does
    # (q340 w2: aura+ at 4 s and at 34 s after the pull; q339 w1: at 5, 29, 38 and 49 s).
    a += [Z.lua("trtKt = trtKt or 0 if not trtK then trtK = CreateFrame('Frame') trtK:SetScript('OnUpdate', function() trtKt = trtKt + arg1 if trtKt > 2 then trtKt = 0 if UnitExists('target') and not UnitIsDead('target') and not CheckInteractDistance('target', 4) then SendChatMessage('.go creature 2591817', 'SAY') end end end) end return 'keep armed'", "the fight knocks One off the platform into the lava (w2, 12-08): every 2 s, when the selected unit is out of 30 yd, One hops back to the boss's live spot")]
    a += [Z.w(8), Z.mark("l8"), Z.say(".list auras", "FALLBACK, a GM read: the auras on him at 8 s"), Z.w(2)]
    c.append(Z.E("Rune of Power", "chat", after="l8", within=3, mn=1, any_=["52724", "52729"],
                 quote="T-M3 the Rune of Power is on him at 8 s: the first rune at 7 s (boss_thane.cpp:97-106, :171-176, rows:L364)"))
    c.append(Z.E("aura+ 57642 52729", "wire", after="pull", within=50, mn=2,
                 quote="T-M3 the rune circle outlives its own duration: the aura is put on him a second time when he stands in it again, 2 s refresh (boss_thane.cpp:97-106, :171-176, rows:L364)"))
    # T-M5/T-M6: below 50 % the Mirror Image is cast, the image 57643 attacks One and runs the same arcane timers.
    a += Z.push_to(THANE, 49, mk="i50", pre="i50b") + [Z.w(3), Z.mark("i50e"),
                                                       Z.lua("ClearTarget() TargetByName('%s', true) return 'image=' .. (UnitName('target') == '%s' and 'yes' or 'no')" % (Z.esc(THANE_IMAGE), Z.esc(THANE_IMAGE)),
                                                             "a fresh exact-name pick of the image below 50 %"), Z.w(1), Z.mark("im1"),
                                                       Z.mark("ia"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the image's AI class and script (T-M5 rerun: why the C++ image stood idle)"), Z.w(2), Z.w(55)]
    c += [Z.E("AIName:", "chat", after="ia", within=3, mn=1, premise=True,
              quote="the `.npc aiinfo` answered on the selected image; its ScriptName is read in the run's chat"),
          Z.E("spell 52727 by 57642", "wire", after="i50b", before="i50e", mn=1,
              quote="T-M5 Mirror Image 52727 at 50 %% (boss_thane.cpp:205-206, rows:L367)"),
          Z.E("troubled by the flames", "chat", after="i50b", before="i50e", mn=1, mx=1,
              quote="T-M5 the image yell -5764203 at the cast (boss_thane.cpp:121-123, rows:L367)"),
          Z.E("image=yes", "lua", after="i50e", before="im1", mn=1,
              quote="T-M5 the image 57643 exists below 50 %% (boss_thane.cpp:126-131, rows:L367)"),
          Z.E("melee by 57643 on player", "wire", after="i50b", within=60, mn=1,
              quote="T-M5 the image attacks a random player, One: melee swings of 57643 (boss_thane.cpp:140-148, rows:L367; q334 w2: melee at +2 s, Rupture and Barrage after)"),
          Z.E("spell 52722 by 57643", "wire", after="i50b", within=60, mn=1,
              quote="T-M6 the image casts Arcane Rupture 52722, first at 5 s of its own fight (boss_thane.cpp:236-256, rows:L357)"),
          Z.E("spell 52723 by 57643", "wire", after="i50b", within=65, mn=1,
              quote="T-M6 the image casts Arcane Barrage 52723, first at 10 s (boss_thane.cpp:236-256, rows:L358)")]
    fight = Z.Step("Fight", "the rune kept up past its duration, then below 50 % the image and its arcane casts", a, c)
    card("mc-thane-runes-image", "Sorcerer-Thane", "Molten Core: Thaurissan's rune refresh and mirror image", Z.finish(st, [fight]), 210,
         ["SHEET rows T-M3, T-M5, T-M6. Every Rows cite here (`rows:L357-358, L364, L367`) is UNVERIFIED: this worktree has no sql/d6/molten_core_as_rows.sql; the C++ cites are boss_thane.cpp as read here.",
          "T-M3's exact +2 s extension is not on the wire; the card reads the rune still on him at 8/22/42/62 s, which is what the refresh makes true. The dynobject duration read RISKS R10 asks for is not available in the card's Lua.",
          "The image's attack-start line is UNVERIFIED: the old card read only the image's existence and its casts; T-M5's random-target attack is the lab probe.",
          "One is a god: the image's casts and One's melee do not stop the read."])


def card_twins_pull():
    """TW-M1: pulling one twin pulls both (boss_twin_golems.cpp:28-38). The rows cites are UNVERIFIED here."""
    st = setup("Setup: a new instance at Basalthar's spot, selected", BASALTHAR, BASALTHAR_G)
    a = pull_flat(BASALTHAR_E, BASALTHAR, BASALTHAR_G)
    a += [Z.w(4), Z.mark("tw0"),
          Z.lua("ClearTarget() TargetByName('%s', true) return 'twin=' .. (UnitName('target') == '%s' and 'yes' or 'no')" % (Z.esc(SMOLDARIS), Z.esc(SMOLDARIS)),
                "a fresh exact-name pick of Smoldaris"), Z.w(1), Z.mark("tw1"),
          Z.lua("return 'twin fighting=' .. (UnitAffectingCombat('target') and 'true' or 'false')", "Smoldaris's combat state"),
          Z.w(1), Z.mark("tw2")]
    c = [Z.E("hp- 65020 ", "wire", after="pull", within=6, mn=1, premise=True,
             quote="TW-M1 premise: the flat pull hit lands on Basalthar; otherwise cannot judge"),
         Z.E("attack start by 65021 on ", "wire", after="pw", within=8, mn=1,
             quote="TW-M1 pulling Basalthar pulls Smoldaris: the twin's attack start (boss_twin_golems.cpp:28-38, rows:L370-371)"),
         Z.E("twin=yes", "lua", after="tw0", before="tw1", mn=1, premise=True,
             quote="TW-M1 premise: Smoldaris is selected for the combat read"),
         Z.E("twin fighting=true", "lua", after="tw1", before="tw2", mn=1,
             quote="TW-M1 Smoldaris is in the fight the first twin started (SetInCombatWithZone + AttackStart: boss_twin_golems.cpp:30-36, rows:L370-371)")]
    fight = Z.Step("Fight", "Basalthar is pulled; Smoldaris joins the same fight", a, c)
    card("mc-twins-pull", "Basalthar-Smoldaris", "Molten Core: the twin golems' pull", Z.finish(st, [fight]), 55,
         ["SHEET row TW-M1. The Rows cite (`rows:L370-371`) is UNVERIFIED: this worktree has no sql/d6/molten_core_as_rows.sql; the C++ cite is boss_twin_golems.cpp as read here.",
          "One is a god: the twins' melee does not kill."])


def card_twins_health():
    """TW-M2 (and TW-E1, which folds into it): the health is mirrored by percent both ways and a lethal hit kills the twin
    (boss_twin_golems.cpp:40-74). The rows cites are UNVERIFIED here."""
    st = setup("Setup: a new instance at Basalthar's spot, selected", BASALTHAR, BASALTHAR_G)
    a = pull_flat(BASALTHAR_E, BASALTHAR, BASALTHAR_G) + Z.stop_melee() + [Z.w(2), Z.mark("d1"),
          Z.say(".damage 100000", "FALLBACK: Basalthar loses 10 % (100000 of his health)"), Z.w(2),
          Z.mark("r1a"), hp_read(BASALTHAR, "p1 basal"), Z.w(1), Z.mark("r1b"),
          hp_read(SMOLDARIS, "p1 smol"), Z.w(1), Z.mark("r1c"),
          Z.mark("d2"), Z.say(".damage 400000", "FALLBACK: Smoldaris loses 40 % (he is selected from the last read)"), Z.w(2),
          Z.mark("r2a"), hp_read(SMOLDARIS, "p2 smol"), Z.w(1), Z.mark("r2b"),
          hp_read(BASALTHAR, "p2 basal"), Z.w(1), Z.mark("r2c"),
          Z.mark("d3"), Z.say(".damage 495000", "FALLBACK: Basalthar down to about 0.6 % (he is selected from the last read)"), Z.w(2),
          Z.mark("r3a"), hp_read(BASALTHAR, "p3 basal"), Z.w(1), Z.mark("r3b"),
          hp_read(SMOLDARIS, "p3 smol"), Z.w(1), Z.mark("r3c"),
          Z.mark("d4"),
          Z.lua("ClearTarget() TargetByName('%s', true) return 'sel=' .. (UnitName('target') == '%s' and 'yes' or 'no')" % (Z.esc(SMOLDARIS), Z.esc(SMOLDARIS)),
                "a fresh exact-name pick of Smoldaris before the lethal hit"), Z.w(1), Z.mark("d4a"),
          Z.say(".damage 3000000", "FALLBACK: a lethal hit on Smoldaris"), Z.w(3), Z.mark("d4b"),
          dead_read(SMOLDARIS, "p4 smol dead"), Z.w(1), Z.mark("d4c"),
          dead_read(BASALTHAR, "p4 basal dead"), Z.w(1), Z.mark("d4d")]
    c = [Z.E("hp- 65020 ", "wire", after="pull", within=6, mn=1, premise=True,
             quote="TW-M2 premise: the flat pull hit lands on Basalthar; otherwise cannot judge"),
         Z.E("p1 basal=90", "lua", after="r1a", before="r1b", mn=1, any_=["p1 basal=89", "p1 basal=91"],
             quote="TW-M2 premise: the 10 % hit leaves Basalthar at 90 %"),
         Z.E("p1 smol=90", "lua", after="r1b", before="r1c", mn=1, any_=["p1 smol=89", "p1 smol=91"],
             quote="TW-M2 the twin loses the same percent: Smoldaris at 90 % (boss_twin_golems.cpp:40-57, rows:L784, L787)"),
         Z.E("p2 smol=50", "lua", after="r2a", before="r2b", mn=1, any_=["p2 smol=49", "p2 smol=51"],
             quote="TW-M2 premise: the 40 % hit leaves Smoldaris at 50 %"),
         Z.E("p2 basal=50", "lua", after="r2b", before="r2c", mn=1, any_=["p2 basal=49", "p2 basal=51"],
             quote="TW-M2 the share works the other way too: Basalthar at 50 % (boss_twin_golems.cpp:40-57, rows:L784, L787)"),
         Z.E("p3 basal=1 alive=yes", "lua", after="r3a", before="r3b", mn=1, any_=["p3 basal=0 alive=yes", "p3 basal=2 alive=yes"],
             quote="TW-M2 premise: Basalthar is just above zero and alive"),
         Z.E("p3 smol=1 alive=yes", "lua", after="r3b", before="r3c", mn=1, any_=["p3 smol=0 alive=yes", "p3 smol=2 alive=yes"],
             quote="TW-M2 the shared damage leaves the twin alive at one health (uiTwinDamage is capped at health - 1: boss_twin_golems.cpp:52-55, rows:L784)"),
         Z.E("sel=yes", "lua", after="d4", before="d4a", mn=1, premise=True,
             quote="TW-M2 premise: Smoldaris is selected before the lethal hit"),
         Z.E("hp- 65020 0/", "wire", after="d4a", within=5, mn=1,
             quote="TW-M2/TW-E1 Basalthar dies from the lethal hit on Smoldaris (boss_twin_golems.cpp:69-74, rows:L784, L787)"),
         Z.E("hp- 65021 0/", "wire", after="d4a", within=5, mn=1,
             quote="TW-M2/TW-E1 Smoldaris is at 0 from that hit"),
         Z.E("p4 smol dead=true", "lua", after="d4b", before="d4c", mn=1, premise=True,
             quote="TW-M2 premise: the lethal hit killed Smoldaris"),
         Z.E("p4 basal dead=true", "lua", after="d4c", before="d4d", mn=1,
             quote="TW-E1 the death of one kills the twin (JustDied pKiller->Kill: boss_twin_golems.cpp:69-74, rows:L784, L787)")]
    fight = Z.Step("Fight", "the twins' shared health on damage, the floor at one health, and the twin's death", a, c)
    card("mc-twins-health", "Basalthar-Smoldaris", "Molten Core: the twin golems' shared health", Z.finish(st, [fight]), 80,
         ["SHEET row TW-M2 (and TW-E1, which the SHEET folds into this card). Every Rows cite here (`rows:L784, L787`) is UNVERIFIED: this worktree has no sql/d6/molten_core_as_rows.sql; the C++ cites are boss_twin_golems.cpp as read here.",
          "TW-M2's heals half is not read: a card has no heal source for a hostile boss (`HealedBy` mirrors a heal by percent, boss_twin_golems.cpp:59-67). UNVERIFIED until a lab heal verb exists."])
# ---------------------------------------------------------------- trash (X-M1..X-M4, X-M6)
# The rows SQL (sql/d6/molten_core_as_rows.sql) is not in this worktree: every rows cite below is # UNVERIFIED.


def card_trash_fire_blossom():
    """X-M1: Firewalker 11666 Fire Blossom, the success path (molten_core.cpp:46-115): the casting spell 19636 at 6 s then every
    12 s, six 19637 at one a second, Incite Flames 19635 on the victim at 20 s. The refused-cast path (X-E3) is out of scope.
    No old card exists; written from the C++ alone."""
    name, ent, guid = "Firewalker", 11666, 56722
    st = setup("Setup: a new instance at a Firewalker's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid, swing=True)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent),
         # UNVERIFIED: 19636's wire shape: a self-cast may log as `spell 19636 ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19636 by 11666", 5, 10, "X-M1 Fire Blossom 19636 is cast on himself first at 6 s (molten_core.cpp:63, :80-86)",
             any_=["start 19636 by 11666 "]),
         # UNVERIFIED: the six count and the shape: a refused casting spell still rearms the six (X-E3), and an instant 19637 may log as `spell ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19637 by 11666", 6, 14.5, "X-M1 six Fire Blossoms 19637, one a second after the casting spell (molten_core.cpp:85-86, :99-108; rows: 11666's events, # UNVERIFIED)",
             mn=6, any_=["start 19637 by 11666 "]),
         # UNVERIFIED: 19635's wire shape: an instant cast may log as `spell ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19635 by 11666", 19, 24.5, "X-M1 Incite Flames 19635 on his victim first at 20 s (molten_core.cpp:66, :92-94)",
             any_=["start 19635 by 11666 "]),
         # UNVERIFIED: the second 19636's shape is the first clause's guess (hit or start).
         Z.W(tl, "spell 19636 by 11666", 16, 21, "X-M1 the casting spell again 12 s later (molten_core.cpp:83)",
             any_=["start 19636 by 11666 "])]
    tl.m(25)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Firewalker casts Fire Blossom and Incite Flames, and six blossoms land", a, c)
    card("mc-trash-fire-blossom", "_trash", "Molten Core: a Firewalker's Fire Blossom and Incite Flames", Z.finish(st, [fight]), 130,
         ["SHEET row X-M1 (the success path; the refused-cast path X-E3 is not judged). C++ checked here: molten_core.cpp:46-115. The rows cite is # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree.",
          "No old card exists; written from the C++ alone. The Firewalker's pack joins the pull and is not read."])


def card_trash_core_hound_debuff():
    """X-M2: Ancient Core Hound 11673: one of six random debuffs at 12..15 s, Cone of Fire 19630 at 4..7 s, Serrated Bite
    19771 every 6 s, and every swing replaced by Vicious Bite 19319 (molten_core.cpp:142-235)."""
    name, ent, guid = "Ancient Core Hound", 11673, 56859
    st = setup("Setup: a new instance at an Ancient Core Hound's spot, selected", name, guid)
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    deb = [19364, 19365, 19366, 19367, 19369, 19372]
    tl.do(15, [Z.say(".aura 6146", "FALLBACK: Slow 6146 on the hound, the old card's slowed swing")])
    c = [Z.prem_att(ent),
         # UNVERIFIED: 19630's wire shape: an instant self-cast may log as `spell ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19630 by 11673", 3.5, 9, "X-M2 Cone of Fire 19630 on himself, first at 4..7 s (molten_core.cpp:180, :201-206)",
             any_=["start 19630 by 11673 "]),
         Z.W(tl, "spell 19364 by 11673", 11, 18, "X-M2 one of the hound's six random debuffs (19364/19365/19366/19367/19369/19372), first at 12..15 s (molten_core.cpp:159-179, :208-213)",
             any_=["start %d by 11673 " % i for i in deb] + ["spell %d by 11673" % i for i in deb] + ["aura+ 11673 %d" % i for i in deb]),
         # UNVERIFIED: 19771's wire shape: the cast may log as `spell ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19771 by 11673", 3, 10.5, "X-M2 Serrated Bite 19771 on the victim, first at 4 s then every 6 s (molten_core.cpp:182, :215-223)",
             any_=["start 19771 by 11673 "]),
         Z.W(tl, "spell 19319 by 11673", 4, 14, "X-M2 every swing is Vicious Bite 19319: four to six in ten seconds at the two-second base (molten_core.cpp:225-233)",
             mn=4, mx=6),
         # UNVERIFIED: `.aura 6146` may not log an `aura+` line (or the command may be refused); the clause is a premise, never a judged cast.
         Z.W(tl, "aura+ 11673 6146", 15, 17, "X-M2 the old card's slowed swing: Slow 6146 on the hound (the premise for the fewer bites below)", premise=True),
         # UNVERIFIED: the one-to-three count after the slow and the bite's shape (the old card's read; the aura may not land).
         Z.W(tl, "spell 19319 by 11673", 17, 27, "X-M2 a slowed hound bites less often: one to three Vicious Bites in ten seconds (the old card; molten_core.cpp:225-233)",
             mn=1, mx=3)]
    tl.m(28)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Ancient Core Hound fights One: Cone of Fire, its random debuff, Serrated Bite and Vicious Bite", a, c)
    card("mc-trash-core-hound-debuff", "_trash", "Molten Core: an Ancient Core Hound's random debuff, Cone of Fire and bites", Z.finish(st, [fight]), 130,
         ["SHEET row X-M2: the six random debuffs, Cone of Fire, Serrated Bite and the swing's Vicious Bite. C++ checked here: molten_core.cpp:142-235. The rows cite is # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree.",
          "Ported from the old card: its eyes clauses and screenshots are dropped, its Czech texts and quotes are English.",
          "The random debuff is read as any of the six; the slowed swing (Slow 6146) is read as fewer Vicious Bites."])


def card_trash_core_hound_rise():
    """X-M3: a Core Hound's lethal blow is absorbed; it feigns death. After 10 s it rises when another Core Hound within
    100 yd is in combat with health, else it despawns without a corpse (molten_core.cpp:253-379). The old card's two packs."""
    name, ent, guid = "Core Hound", 11671, 56636
    st = setup("Setup: a new instance at a Core Hound pack, selected", name, guid)
    loop = ("local ok = UnitName('target') == 'Core Hound' and UnitHealth('target') > 0 and not UnitIsDead('target') "
            "if ok then trth = trth + 1 trtm = 0 SendChatMessage('.damage 3000000', 'SAY') else trtm = trtm + 1 end "
            "if trtm >= 6 or trth >= 15 then return true end ClearTarget() TargetNearestEnemy() return false")
    a = [Z.say(".go creature 56636", "FALLBACK: One (GM) at a Core Hound pack's spot"), Z.w(8),
         Z.say(".gm off", "One is a player: the pack takes him"), Z.w(3), Z.say(".gm visible on"), Z.w(1),
         Z.mark("pk"),
         Z.lua("ClearTarget() TargetByName('Core Hound', true) trth = 0 trtm = 0 return 'pack up:' .. tostring(UnitName('target'))"),
         Z.w(1), Z.say(".damage 1", "the pull: a GM hit that runs its DamageTaken, as a player's blow does"), Z.w(3),
         Z.mark("p0"), Z.until(loop, every=0.4, mx=100, face=True), Z.mark("px"), Z.w(16), Z.mark("pn"),
         Z.mark("gm3"), Z.say(".gm on", "back to GM for the second pack"), Z.w(1), Z.say(".go creature 56648"), Z.w(8),
         Z.say(".gm off", "One is a player again: the second pack takes him"), Z.w(3), Z.say(".gm visible on"), Z.w(1),
         Z.lua("ClearTarget() TargetByName('Core Hound', true) return 'pack2 up:' .. tostring(UnitName('target'))"), Z.w(1),
         Z.say(".damage 1", "the second pack's pull"), Z.w(3),
         Z.mark("u3"), Z.lua("ClearTarget() TargetByName('Core Hound', true) return 'second up:' .. tostring(UnitName('target'))"), Z.w(1),
         Z.mark("b3"), Z.say(".damage 3000000", "one hound struck alone: a lethal blow the pack does not share"), Z.w(16)]
    gone = ["0xf130002d9700dd3a", "0xf130002d9700dd3b", "0xf130002d9700dd3c", "0xf130002d9700dd3d", "0xf130002d9700dd3e"]  # the pack's five spawns, the same spawn as the old card a27p3
    c = [Z.E("collapses and begins to smolder", "chat", after="p0", within=12, mn=3,
             quote="X-M3 the whole pack feigns death on a lethal blow (molten_core.cpp:280-294)"),
         Z.F("reignites from the heat", "chat", after="p0", within=14,
             quote="X-M3 no hound rises when no other hound is in combat (molten_core.cpp:337-363)"),
         Z.E("pack up:Core Hound", "lua", after="pk", within=3, mn=1, premise=True,
             quote="X-M3 a Core Hound of the pack was selected before the pull; otherwise cannot judge"),
         Z.F("seen 11671 hp 0/", "wire", after="px", before="gm3",
             quote="X-M3 no corpse stays after the pack feigns (molten_core.cpp:296-300, :359)"),
         Z.F("start 19771 by 11671", "wire", after="px", before="gm3",
             quote="X-M3 a feigning hound bites no more (molten_core.cpp:335-365 returns while m_bDead)"),
         Z.E("second up:Core Hound", "lua", after="u3", within=3, mn=1, premise=True,
             quote="X-M3 the second pack stands and a hound is selected; otherwise cannot judge"),
         Z.E("collapses and begins to smolder", "chat", after="b3", within=3, mn=1,
             quote="X-M3 the struck hound feigns death (molten_core.cpp:280-294)"),
         Z.E("reignites from the heat of another Core Hound", "chat", after="b3", within=14, mn=1,
             quote="X-M3 with another hound fighting it rises after 10 s (molten_core.cpp:352-357)")]
    for g in gone:
        # the loop strikes the five in the client's target order, so a hound's own time of death moves by several seconds: each leaves 10 s after it,
        # and the step waits 16 s after the last blow
        c.insert(3, Z.E("gone 11671 [%s]" % g, "wire", after="p0", before="pn", mn=1,
                         quote="X-M3 a feigned hound leaves the client without a corpse (molten_core.cpp:296-300, :359)"))
    fight = Z.Step("Fight", "A Core Hound pack feigns and dies away, then one hound struck alone rises while another fights", a, c)
    card("mc-trash-core-hound-rise", "_trash", "Molten Core: Core Hound packs feign death and rise or despawn", Z.finish(st, [fight]), 220,
         ["SHEET row X-M3: the whole pack feigns and dies without a corpse; one hound struck alone rises while another fights. C++ checked here: molten_core.cpp:253-379. The rows cite is # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree.",
          "Ported from the old card: its eyes clauses and screenshots are dropped, its Czech texts and quotes are English.",
          "The wire guids are the pack's five DB spawns, the same spawn as the old card a27p3."])


FIRELORD_DRAW = "trtN = trtN or 0 trtS = trtS or 0 trtT = trtT or 0 if not trtF then trtF = CreateFrame('Frame') trtF:RegisterEvent('CHAT_MSG_SYSTEM') trtF:SetScript('OnEvent', function() if arg1 then if string.find(arg1, 'instances unbound') then trtU = true end local _, _, n = string.find(arg1, 'Npc Entry (%d+)') if n then trtE = tonumber(n) end end end) end local now = GetTime() if trtS == 0 then trtU = nil trtE = nil SendChatMessage('.instance unbind 409', 'SAY') trtT = now trtS = 1 return false end if trtS == 1 then if trtU then SendChatMessage('.go creature 56728', 'SAY') trtT = now trtS = 2 elseif now - trtT > 10 then trtS = 0 end return false end if trtS == 2 then if now - trtT > 9 then ClearTarget() TargetByName('Firelord', true) trtT = now trtS = 3 end return false end if trtS == 3 then if now - trtT > 1.5 then trtE = nil SendChatMessage('.npc aiinfo', 'SAY') trtT = now trtS = 4 end return false end if trtS == 4 then if trtE == 11668 then trtS = 9 return true end if trtE or now - trtT > 5 then trtN = trtN + 1 if trtN >= 6 then trtS = 9 return true end SendChatMessage('.go xyz -7527 -1225 285.73 0', 'SAY') trtT = now trtS = 5 end return false end if trtS == 5 then if now - trtT > 9 and not IsInInstance() then trtS = 0 end return false end return true"


def card_trash_firelord():
    """X-M4: Firelord 11668: Incinerate aura 19396 on aggro, Lava Spawn 19569 at 7.5..12.5 s then every 15..20 s, Soul Burn
    19393 on a random player at 4..6 s then every 3..4 s (molten_core.cpp:398-454). No old card exists; written from the C++ alone."""
    name, ent, guid = "Firelord", 11668, 56728
    st = setup("Setup: a new instance at a Firelord's spot, selected", name, guid, extra=[Z.E("Npc Entry 11668", "chat", after="ai", before="aie", mn=1, premise=True,
                                                    quote="no Firelord drawn: the Firelord spot 56728 gave a Firelord (11668) within 6 fresh instances; the instance swaps Firelord and Annihilator by chance, otherwise cannot judge")], trace=True, hop=Z.until(FIRELORD_DRAW, every=0.5, mx=300, c='FALLBACK, setup: the instance swaps Firelord and Annihilator by chance (instance_molten_core.cpp:244-258); enter a fresh instance at the spot and read `.npc aiinfo` until it says Entry 11668, at most 6 entries'))
    a = Z.pull_boss(ent, name, guid)
    tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
    c = [Z.prem_att(ent),
         # UNVERIFIED: the triggered aura 19396 may log as `aura+` or only as `spell 19396 ... hit`; the clause takes both.
         Z.E("spell 19397 by 11668", "wire", after="pw", within=15, mn=1,
             quote="X-M4 the Incinerate aura 19396 put on himself at aggro (molten_core.cpp:417-420) is not on the wire; its Incinerate 19397 hits are"),
         # UNVERIFIED: Soul Burn 19393 is cast CF_TRIGGERED (instant), so it may log as `spell 19393 ... hit` with no `start`; the clause takes both.
         Z.W(tl, "spell 19393 by 11668", 3.5, 8, "X-M4 Soul Burn 19393 on a random player, first at 4..6 s (molten_core.cpp:414, :442-450)",
             any_=["start 19393 by 11668 "]),
         Z.W(tl, "spell 19569 by 11668", 7, 13.5, "X-M4 Lava Spawn 19569 on himself, first at 7.5..12.5 s (molten_core.cpp:413, :434-440)",
             any_=["start 19569 by 11668 "]),
         Z.W(tl, "spell 19569 by 11668", 21, 33.5, "X-M4 Lava Spawn 19569 again after 15..20 s (molten_core.cpp:437)",
             any_=["start 19569 by 11668 "])]
    tl.m(35)
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The Firelord fights One: the Incinerate aura, Lava Spawn and Soul Burn", a, c)
    card("mc-trash-firelord", "_trash", "Molten Core: a Firelord's Incinerate aura, Lava Spawn and Soul Burn", Z.finish(st, [fight]), 205,
         ["SHEET row X-M4: the Incinerate aura, Lava Spawn and Soul Burn. C++ checked here: molten_core.cpp:398-454. The rows cite is # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree.",
          "No old card exists; written from the C++ alone.",
          "UNVERIFIED: spawn 56728 is a Firelord spawn point in the DB, but the instance's respawn swap (instance_molten_core.cpp:181-196) may turn it into an Annihilator on half the fresh instances; the pull's premise then fails, never a false green."])


def card_trash_lava_surger():
    """X-M6: Lava Surger 12101's Surge 19196 at the farthest player only when he is farther than 7 yd (molten_core.cpp:470-520);
    the old card's two pulls: one far target, one at the surger's feet."""
    name, ent, guid = "Lava Surger", 12101, 56848
    st = setup("Setup: a new instance at a Lava Surger's spot, selected", name, guid, trace=True)
    a = [Z.say(".go creature 56846", "FALLBACK: One (GM) at the Lava Surger's live spot (56846: the one the by-name pick of q186 took, 766.6 -685.2)"), Z.w(4),
         Z.mark("u5"),
         Z.lua("ClearTarget() TargetByName('Lava Surger', true) return 'surger up:' .. tostring(UnitName('target'))"), Z.w(1),
         Z.until("if UnitExists('target') and UnitName('target') == 'Lava Surger' and CheckInteractDistance('target', 3) then return true end TargetNearestEnemy() return false",
                 every=0.5, mx=10, mk="nr0", c="a Lava Surger within 10 yd of One is selected (TargetNearestEnemy cycles from the nearest; q186: the by-name pick took a surger 66 yd away)"),
         Z.say(".gm off", "One is a player: the surger takes him"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.mark("d0"), Z.say(".damage 1", "the pull: a GM hit that runs its DamageTaken"), Z.w(0.5),
         Z.walk_to(738, -685.2, "FALLBACK: One runs 28 yd west of the surger's spawn along the patrol line; the Surge comes while he is past 7 yd"), Z.mark("nr"), Z.w(6),
         Z.say(".gm on", "back to GM for the second surger"), Z.w(1),
         Z.say(".go xyz 693.6 -662.6 -209.6 409", "FALLBACK: One (GM) 2 yd from the second surger's spawn point (691.6 -662.6 -209.6)"), Z.w(8),
         Z.say(".gm off", "One is a player at the second surger's feet"), Z.w(3), Z.say(".gm visible on"), Z.w(1),
         Z.lua("ClearTarget() TargetByName('Lava Surger', true) return 'surger2 up:' .. tostring(UnitName('target'))"), Z.w(1),
         Z.mark("n5"), Z.say(".damage 1", "the second pull, with One in reach"), Z.w(10)]
    c = [Z.E("surger up:Lava Surger", "lua", after="u5", within=3, mn=1, premise=True,
             quote="X-M6 a Lava Surger is selected; otherwise cannot judge"),
         Z.E("attack start by 12101 on player", "wire", after="d0", within=5, mn=1, premise=True,
             quote="X-M6 the pulled surger engages One (the wire's attack start on a player); otherwise cannot judge"),
         Z.E("spell 19196 by 12101", "wire", after="d0", within=14, mn=1,
             quote="X-M6 the first Surge 19196 on the target running away (molten_core.cpp:504-511, rows # UNVERIFIED)"),
         Z.F("spell 19196 by 12101", "wire", after="n5", within=8,
             quote="X-M6 no Surge on a target within 7 yd (molten_core.cpp:504-511)")]
    fight = Z.Step("Fight", "The Lava Surger surges at a far target and not at one within reach", a, c)
    card("mc-trash-lava-surger", "_trash", "Molten Core: a Lava Surger's Surge only at a far target", Z.finish(st, [fight]), 180,
         ["SHEET row X-M6: the Surge only at a target farther than 7 yd. C++ checked here: molten_core.cpp:470-520. The rows cite is # UNVERIFIED: sql/d6/molten_core_as_rows.sql is not in this worktree.",
          "Ported from the old card: the far pull and the at-the-feet pull; its eyes clauses and screenshots are dropped, its Czech texts and quotes are English."])


# ---------------------------------------------------------------- forced branches with a second player (the roll-force overlay)
# `.lab pick force <entry> <name> [uses]` makes the next random attacker pick of that creature (C++ SelectAttackingTarget RANDOM, and
# the rows engine's random target) the named player, so a card proves the mechanism once instead of waiting for a draw.
# UNVERIFIED: the join/raid helpers are the BWL cards' (the party is a raid, Mago is the ranged bot); the first lab run is the probe.
RAID_LUA = (
    "function trtunit(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "if not TRTR then TRTR = CreateFrame('Frame') TRTR:RegisterEvent('CHAT_MSG_SYSTEM') TRTV = TRTV or {} trtord = {} "
    "TRTR:SetScript('OnEvent', function() local s = tostring(arg1) "
    "if string.find(s, '^Threat list for') then trtord = {} TRTV = {} end "
    "local _, _, v, n = string.find(s, '^%s*([%d%.e%+%-]+) %- Player (%a+)') "
    "if v then trtord[table.getn(trtord) + 1] = n TRTV[n] = tonumber(v) end end) end "
    "return 'raid helpers'")


def raid_join(names, hold=False, passive=False):
    """The bots come in as a raid at One's spot; by default they then follow One into the fight and attack (so they are on the threat list)."""
    a = Z.join_acts(names, role=Z.COMPANION_ROLES, attack=False)
    for n in names:
        if hold:
            a += [Z.say(".bot stay %s" % n, "FALLBACK: %s holds where he stands" % n), Z.w(1)]
        if passive:
            a += [Z.say(".bot strategy +passive %s" % n, "FALLBACK: %s takes no action but staying" % n), Z.w(1)]
    a += [Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")]
    return a


def raid_premises(names):
    c = [Z.god_premise(n) for n in names] + [Z.near_premise(n) for n in names]
    c.append(Z.E("raid=%d" % (len(names) + 1), "lua", after="rj", within=5, mn=1, premise=True,
                 quote="the group is a raid of %d (One and the bots); otherwise cannot judge" % (len(names) + 1)))
    return c


def raid_steps(names, text, name, guid, join_spot=DOMO_SPOT, ai=True):
    """Setup with the bots logged out first, the Party step (they wait offline), the Hooks step, and the Join (at `join_spot`, out of the
    pack's sight; None = where One stands). `ai`: the setup reads the AI class of `name` (else only the hop)."""
    a = Z.start_acts() + to_outside(Z.pre_out_bots(names)) + Z.hop_to(guid, "into a fresh instance at %s's spot" % name) + (Z.ai_read(name) if ai else [])
    st = Z.setup_step(text, a, Z.ai_checks(name) if ai else [])
    party = Z.party_step(names)
    hook = Z.Step("Hooks", "the chat and threat capture for the next steps", [Z.lua(RAID_LUA, "the raid helpers and the threat capture"), Z.w(1)], [], control=True)  # the wait gives the step's console window a length
    j = [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    if join_spot:
        j += [Z.say(join_spot, "One (GM) to the lair spot, far from the pack, where the bots join"), Z.w(6)]
    j += raid_join(names)
    join = Z.Step("Join", "the bots join the raid; One goes on to the boss", j, raid_premises(names), control=True)
    return [st, party, hook, join]


def force_pick(ent, who, mk, uses=1):
    """The lab aid: the next random pick of creature `ent` is player `who`; the mark `mk` is set before the say."""
    return [Z.mark(mk), Z.say(".lab pick force %d %s %d" % (ent, who, uses), "FALLBACK, a lab aid: the next random attacker pick of %d is %s" % (ent, who)), Z.w(1)]


def force_ok(ent, who, mk, uses=1):
    return Z.E("lab pick force %d %s x%d" % (ent, who, uses), "chat", after=mk, within=4, mn=1, premise=True,
               quote="Premise: the lab aid answered (a TW_LAB_TESTS build with the roll-force overlay); otherwise cannot judge")


def card_shazzrah_blink():
    """S-M5, the forced branch: with the pick forced to the bot Mago, Shazzrah's first Blink (25..30 s) lands on Mago and he attacks him
    (boss_shazzrah.cpp:118-134: SelectAttackingTarget(RANDOM, SELECT_FLAG_PLAYER), threat reset, NearTeleportTo, Attack; rows:L413-414, L796)."""
    name, ent, guid = "Shazzrah", 12264, 56608
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Shazzrah, selected", name, guid)
    hold = Z.until("local n = GetTime() if not trtBA or n - trtBA >= 3 then trtBA = n SendChatMessage('.bot attack Mago', 'SAY') end if UnitName('target') ~= 'Shazzrah' then TargetByName('Shazzrah', true) end return n - trtA >= 62",
                   every=1, mx=105, sayc=".damage 1500 1 585", face=True,
                   c="FALLBACK: One stays his victim: a GM hit of 1500 a second (the raid's tank threat) to 38 s")
    a = (Z.pull_boss(ent, name, guid)
         + [Z.say(".revive Mago", "FALLBACK: Mago alive"), Z.w(1), Z.say(".summon Mago", "FALLBACK, a GM summon: Mago stands on One's spot at the boss"), Z.w(2),
            Z.say(".bot attack Mago", "the player's own bot command: Mago attacks One's target, so he is on the threat list"), Z.w(1), Z.w(3)]
         + force_pick(ent, "Mago", "fp")
         + [hold, Z.w(1), Z.mark("rd"), Z.lua("return 'tt=' .. tostring(UnitName('targettarget'))", "who Shazzrah attacks now (the selected boss's target)"), Z.w(1)]
         + Z.stop_melee() + [Z.say(".lab roll clear", "FALLBACK, a lab aid: the forced rolls and picks of this card are dropped, none stays on the world"), Z.w(1)])
    c = [Z.prem_att(ent), force_ok(ent, "Mago", "fp"),
         Z.E("spell 23139 by 12264", "wire", after="fp", within=60, mn=1, any_=["start 23138 by 12264 ", "spell 23138 by 12264"],
             quote="S-M5: his Blink (gate dummy 23138, its effect 23139) comes at 25..30 s (boss_shazzrah.cpp:118-134, rows:L413)"),
         Z.E("spell 23139 by 12264 hit on player-", "wire", after="fp", within=60, mn=1,
             quote="S-M5 forced: the Blink lands on Mago, a player other than One (the wire names the others `player-<n>`; boss_shazzrah.cpp:118-134, rows:L413-414)"),
         Z.E("attack start by 12264 on player-", "wire", after="fp", within=60, mn=1,
             quote="S-M5 forced: after the Blink Shazzrah attacks the bot Mago (threat reset, NearTeleportTo, Attack; rows:L413-414, L796)")]
    fight = Z.Step("Fight", "Shazzrah is pulled with Mago in the fight; the pick is forced to Mago and the Blink takes the fight to him", a, c)
    card("mc-shazzrah-blink", "Shazzrah", "Molten Core: Shazzrah's Blink to the forced player", Z.finish(pre[0], pre[1:] + [fight]), 170,
         ["SHEET row S-M5, the forced branch (the rest of the timers: mc-shazzrah-timers).",
          "`.lab pick force 12264 Mago 1` makes the Blink's random player pick Mago in both engines; the card does not wait for a draw.",
          "UNVERIFIED: that a bot is on Shazzrah's threat list (it follows One into the fight and attacks); a bot with no threat is no candidate and the force falls back to a draw (then the clause is red, not a premise)."],
         companion=names)
    CARDS[-1].raid = True


def card_domo_teleport():
    """MJ-U1, the forced branch: Majordomo's second Teleport timer picks a random attacker that is not the top (boss_majordomo_executus.cpp:414-429,
    rows:L307); the pick is forced to the bot Mago, so the second Teleport lands on a player that is not One. The first Teleport is on One."""
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Lucifron's spot, Mago joins", "Lucifron", 56605, join_spot=None, ai=False)
    a = [Z.say(DOMO_SPOT, "FALLBACK, setup: One (GM) at the Majordomo's lair spot"), Z.w(8), Z.mark("d23"),
         Z.say(".lab instance done 23", "FALLBACK, a lab aid: Majordomo Executus is called at his spot, as the seventh douse does"), Z.w(8),
         Z.say(".bot summon Mago", "FALLBACK: Mago stands on One's spot, so he follows into the fight"), Z.w(3)] + Z.ai_read(DOMO)
    chk = [Z.F("does not offer", "chat", after="d23", within=8, premise=True,
               quote="the instance offers `.lab instance done 23`; otherwise cannot judge")] + Z.ai_checks(DOMO)
    call = Z.Step("Call", "Majordomo is called at his lair spot, Mago beside One", a, chk, control=True)
    # q220 w1+w2: only the first Teleport (timer 1) came, on One, and DoResetThreat then empties the list; the second timer's pick needs Mago on it
    # (`SelectAttackingTarget(RANDOM, 1)`, boss_majordomo_executus.cpp:418), so Mago is summoned onto One and told to attack again every 3 s through the hold (q222: his whisper was `Majordomo Executus is too far away` in every try, he stood off the boss and never reached the list)
    hold = Z.until("local n = GetTime() if not trtBA or n - trtBA >= 3 then trtBA = n SendChatMessage('.summon Mago', 'SAY') SendChatMessage('.bot attack Mago', 'SAY') end if UnitName('target') ~= '%s' then TargetByName('%s', true) end return n - trtA >= 62" % (DOMO, DOMO),
                   every=1, mx=110, sayc=".damage 1500 1 585", face=True,
                   c="FALLBACK: One stays his victim (a GM hit a second) and Mago is summoned and told to attack every 3 s, so he is on the list after each Teleport's threat reset")
    a = Z.pull_boss(DOMO_E, DOMO, None, wait_after="d23", within=60) + force_pick(DOMO_E, "Mago", "fp", uses=6) + [hold, Z.w(1)]
    c = [Z.prem_att(DOMO_E, mk_after="d23", within=60), force_ok(DOMO_E, "Mago", "fp", uses=6),
         Z.E("spell 20618 by 12018 hit on player [", "wire", after="fp", within=40, mn=1, premise=True,
             quote="MJ-M8: the first Teleport 20618 is on his victim, One; otherwise the second one cannot be told apart"),
         Z.E("spell 20618 by 12018 hit on player-", "wire", after="fp", within=60, mn=1,
             quote="MJ-U1 forced: the second Teleport timer's pick is Mago (a bot, not the top), so a Teleport 20618 hits the bot (boss_majordomo_executus.cpp:414-429, rows:L307)")]
    fight = Z.Step("Fight", "Majordomo is pulled with Mago in the fight; the second Teleport's pick is forced to Mago", a, c)
    card("mc-majordomo-teleport", "Majordomo", "Molten Core: Majordomo's second Teleport to the forced player", Z.finish(pre[0], pre[1:] + [call, fight]), 200,
         ["SHEET row MJ-U1, the forced branch (the first Teleport: mc-majordomo-timers).",
          "`.lab pick force 12018 Mago 6`: the random pick of the second Teleport timer (not the top attacker) is Mago in both engines.",
          "UNVERIFIED: the wire's wording of the hit line (`hit on player-<n>` for a bot, `hit on player [` for One) is the other cards' reading; the force may be spent on another pick of his first."],
         companion=names)
    CARDS[-1].raid = True


def card_domo_teleport_second():
    """MJ-U1, the unforced branch (the devops window's card, no lab aid): the second Teleport timer picks `SelectAttackingTarget(RANDOM, 1)`, a random attacker
    that is not the top (boss_majordomo_executus.cpp:414-429, rows:L307). With One the victim and Mago the only other attacker the pick can only be Mago, so a
    Teleport lands on the bot within the fight; the first timer's Teleport is on One."""
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Lucifron's spot, Mago joins", "Lucifron", 56605, join_spot=None, ai=False)
    a = [Z.say(DOMO_SPOT, "FALLBACK, setup: One (GM) at the Majordomo's lair spot"), Z.w(8), Z.mark("d23"),
         Z.say(".lab instance done 23", "FALLBACK, a lab aid: Majordomo Executus is called at his spot, as the seventh douse does"), Z.w(8),
         Z.say(".bot summon Mago", "FALLBACK: Mago stands on One's spot, so he follows into the fight"), Z.w(3)] + Z.ai_read(DOMO)
    chk = [Z.F("does not offer", "chat", after="d23", within=8, premise=True,
               quote="the instance offers `.lab instance done 23`; otherwise cannot judge")] + Z.ai_checks(DOMO)
    call = Z.Step("Call", "Majordomo is called at his lair spot, Mago beside One", a, chk, control=True)
    # q220 w1+w2: only the first Teleport (timer 1) came, on One, and DoResetThreat then empties the list; the second timer's pick needs Mago on it
    # (`SelectAttackingTarget(RANDOM, 1)`, boss_majordomo_executus.cpp:418), so Mago is summoned onto One and told to attack again every 3 s through the hold (q222: his whisper was `Majordomo Executus is too far away` in every try, he stood off the boss and never reached the list)
    hold = Z.until("local n = GetTime() if not trtBA or n - trtBA >= 3 then trtBA = n SendChatMessage('.summon Mago', 'SAY') SendChatMessage('.bot attack Mago', 'SAY') end if UnitName('target') ~= '%s' then TargetByName('%s', true) end return n - trtA >= 62" % (DOMO, DOMO),
                   every=1, mx=110, sayc=".damage 1500 1 585", face=True,
                   c="FALLBACK: One stays his victim (a GM hit a second) and Mago is summoned and told to attack every 3 s, so he is on the list after each Teleport's threat reset")
    a = Z.pull_boss(DOMO_E, DOMO, None, wait_after="d23", within=60) + [Z.mark("fp"), hold, Z.w(1)]
    c = [Z.prem_att(DOMO_E, mk_after="d23", within=60),
         Z.E("spell 20618 by 12018 hit on player [", "wire", after="fp", within=40, mn=1, premise=True,
             quote="MJ-M8: the first Teleport 20618 is on his victim, One; otherwise the second one cannot be told apart"),
         Z.E("spell 20618 by 12018 hit on player-", "wire", after="fp", within=60, mn=1,
             quote="MJ-U1: the second Teleport timer's random pick can only be Mago (the one attacker that is not the top), so a Teleport 20618 hits the bot (boss_majordomo_executus.cpp:414-429, rows:L307)")]
    fight = Z.Step("Fight", "Majordomo is pulled with Mago in the fight; the second Teleport's pick is forced to Mago", a, c)
    card("mc-majordomo-teleport-second", "Majordomo", "Molten Core: Majordomo's second Teleport to a second attacker (no forced pick)", Z.finish(pre[0], pre[1:] + [call, fight]), 200,
         ["SHEET row MJ-U1 (the unforced branch; the forced one is mc-majordomo-teleport, the first Teleport mc-majordomo-timers).",
          "No lab aid: with two attackers the random pick that excludes the top can only be the bot. Window item (devops: bot hiring on, both worlds idle).",
          "UNVERIFIED: the wire's wording of the hit line (`hit on player-<n>` for a bot, `hit on player [` for One) is the other cards' reading; the force may be spent on another pick of his first."],
         companion=names)
    CARDS[-1].raid = True


def card_garr_explode_scaled():
    """G-U1 (a window card: only in the devops window, with mod-molten-core.Garr.ExplodeScale = 0.1 and the rows twin's first timer at 36000): Garr forces one of his
    Firesworn to erupt (Erupt 20482 + the emote) when the explosion timer is out, then every 20 s (boss_garr.cpp:155-162, :115-131, rows:L228). Unscaled it is 6 min; at
    scale 0.1 the first is ~36 s after the pull and the next 20 s later. A world that is not scaled shows no explosion in 45 s: red, which means "not in the window"."""
    name, ent, guid = "Garr", 12057, 56609
    st = setup("Setup: a new instance at %s, selected" % name, name, guid)
    a = Z.pull_boss(ent, name, guid) + [Z.mark("kn"), Z.say(".npc aiinfo", "FALLBACK, a GM read: Garr's AI class and, scaled, the knob line"), Z.w(2), Z.mark("kne"),
                                         Z.until("return false", 1, 72, face=True), Z.w(1)]
    # q365: Erupt 20482 is cast TRIGGERED on the Firesworn (boss_garr.cpp:126), which prints no `start` line, and its caster is the Firesworn: the explosion is read from the
    # emote. The text differs: rows `minions`, C++ `Minions` (a capital M, player-visible, SHEET nit): both are matched.
    em = "Firesworn Minions to erupt"
    alt = ["Firesworn minions to erupt"]
    c = [Z.prem_att(ent), Z.E("AIName:", "chat", after="kn", before="kne", mn=1, premise=True, quote="Premise: `.npc aiinfo` answered for Garr; otherwise cannot judge")]
    c += [Z.F("Garr.ExplodeScale 1.00", "chat", after="kn", before="kne", premise=True, quote="Premise: the C++ world runs the scaled constant (`.npc aiinfo` names it); unscaled, cannot judge")]
    c += [Z.F(em, "chat", after="pw", within=30, any_=alt, quote="G-U1 no explosion before 30 s at scale 0.1 (boss_garr.cpp:55: 360000 * 0.1 = 36 s)"),
          Z.E(em, "chat", after="pw", within=48, mn=1, any_=alt, quote="G-U1 the first explosion ~36 s after the pull: the emote of the forced Erupt 20482 (EMOTE_MASSIVE_ERUPTION -1409001, boss_garr.cpp:155-159, rows:L228); not within 48 s means the window is not scaled"),
          Z.E(em, "chat", after="pw", within=72, mn=2, any_=alt, quote="G-U1 then every 20 s: a second explosion within 72 s of the pull (boss_garr.cpp:159, rows:L228)")]
    fight = Z.Step("Fight", "Garr is pulled in a scaled window: the explosion at ~36 s and again 20 s later", a, c)
    card("mc-garr-explode-scaled", "Garr", "Molten Core: Garr's explosion of a Firesworn (scaled window)", Z.finish(st, [fight]), 150,
         ["SHEET row G-U1, MCM-1044: runs ONLY in the devops window with Garr.ExplodeScale 0.1 (C++) / the rows twin's 36000; the unscaled six minutes stay a SHEET U row (a27p6/a27pc6 are the old flats).",
          "q365: the explosion is read from its emote (the triggered Erupt prints no `start` line and its caster is the Firesworn); the text is `minions` in the rows and `Minions` in the C++.",
          "The C++ side is the card's `[needs] conf` (set by `trt run-parallel`). The rows side is by hand, with a restart, and put back after the run:",
          "UPDATE creature_ai_events SET event_param1 = 36000, event_param2 = 36000 WHERE id = 1205703;  -- restore: 360000, 360000"])
    CARDS[-1].conf = ["mod-molten-core.Garr.ExplodeScale=0.1"]


def card_rag_might():
    """RA-M6: Might of Ragnaros 21154 goes to a non-GM player with mana (boss_ragnaros.cpp:488-516: the mana players of his threat list,
    urand over them; rows:L340, pick filter 31). Mago is the only mana player (One is a warrior), so the pick is the one candidate in both
    engines and needs no draw: the forced branch is the candidate set itself, never a roll."""
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Lucifron's spot, Mago joins", "Lucifron", 56605, join_spot=None, ai=False)
    a = [Z.say(DOMO_SPOT, "FALLBACK, setup: One (GM) at the Majordomo's lair spot"), Z.w(8), Z.mark("d23"),
         Z.say(".lab instance done 23", "FALLBACK, a lab aid: Majordomo Executus is called at his spot, as the seventh douse does"), Z.w(8)] + Z.ai_read(DOMO)
    chk = [Z.F("does not offer", "chat", after="d23", within=8, premise=True,
               quote="the instance offers `.lab instance done 23`; otherwise cannot judge")] + Z.ai_checks(DOMO)
    call = Z.Step("Call", "Majordomo is called at his lair spot", a, chk, control=True)
    r = route_step(engage_win=20, tick_win=78, hold=True)
    a = [Z.stamp("trtB"), Z.mark("sm"), Z.say(".revive Mago", "FALLBACK: Mago alive"), Z.w(1), Z.say(".summon Mago", "FALLBACK, a GM summon: Mago stands on One's spot at the boss"), Z.w(2),
         Z.say(".bot attack Mago", "the player's own bot command: Mago attacks One's target, so he is on the threat list"), Z.w(1), Z.w(2),
         Z.pick(RAG, every=0.5, mx=16), Z.w(0.5), Z.keep_hold("trtB", 40, RAG), Z.w(1)]
    c = [Z.E(RAG_ATT, "wire", after="e70", within=75, mn=1, any_=["melee by 11502 on player "], premise=True,
             quote="Ragnaros is fighting One (his attack start came in the route, so a swing is read); otherwise cannot judge"),
         Z.E("spell 21154 by 11502 hit on player", "wire", after="sm", within=42, mn=1,
             quote="RA-M6: Might of Ragnaros 21154 hits the one non-GM mana player on his threat list, Mago (boss_ragnaros.cpp:488-516, rows:L340)")]
    fight = Z.Step("Fight", "Ragnaros fights One and Mago: his Might of Ragnaros goes to Mago", a, c)
    card("mc-ragnaros-might", "Ragnaros", "Molten Core: Ragnaros's Might of Ragnaros on the mana player", Z.finish(pre[0], pre[1:] + [call, r, fight]), 420,
         ["SHEET row RA-M6. Majordomo is called and the route to Ragnaros's engagement is the one of mc-ragnaros-timers; Mago is brought to One's spot afterwards.",
          "UNVERIFIED: that the summoned bot attacks Ragnaros and enters his threat list; the first lab run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_lucifron_zone():
    """L-U1: Lucifron's aggro puts the whole zone in combat (boss_lucifron.cpp:48-64, SetInCombatWithZone). The probe is a bot far away, held
    passive and out of the fight: it is on his threat list only if the zone pulse put it there."""
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Lucifron's spot, Mago joins far away", "Lucifron", 56605, join_spot=DOMO_SPOT, ai=True)
    pre[3].actions += [Z.say(".bot stay Mago", "FALLBACK: Mago holds where he stands, far from Lucifron"), Z.w(1),
                    Z.say(".bot strategy +passive Mago", "FALLBACK: Mago takes no action but staying"), Z.w(1)]
    # a lean pull: the read and the hop must come inside ~5 s of his attack start, before Dominate Mind (20604) starts at +8 s (q303: the
    # face, the swing hold and the held pick took 14 s); no melee at all, the read needs no swing
    a = Z.hop_to(56605, "One back at Lucifron's spot, Mago stays at the lair spot", wait=1) + [
        Z.mark("pw"), Z.say(".gm off", "One is a player: the pull"), Z.w(0.5), Z.say(".gm visible on"),
        Z.wait_for("wire", Z.att(12118), 30, after="pw", mk="a", c="his sight takes the player; the mark is his attack start")]
    a += [Z.mark("zt"), Z.lua("trtord = {} TRTV = {} return 'th reset zt'", "the threat capture is cleared before the read"),
          Z.pick("Lucifron", every=0.25, mx=8),
          Z.say(".list threat", "FALLBACK, a GM read: Lucifron's threat list (`.list threat` reads the selected unit)"), Z.w(1.5),
          Z.lua("local o, m = 'nil', 'nil' for k, v in pairs(TRTV) do if string.find(k, '^One') then o = tostring(v) end if string.find(k, '^Mago') then m = tostring(v) end end "
                "return 'zone One=' .. o .. ' Mago=' .. m", "the threat read: One and the far bot (the bots' names carry a world suffix, so the keys match by prefix)"), Z.lua("ClearTarget() return 'cleared'", "the selection ends: a selected hostile target in combat is auto-attacked by the client (q292: the swing refused at 13 s)"), Z.say(".gm on", "One is a GM again: the protectors' Dominate Mind 20604 lands 11 s after the pull and makes One attack Mago (q294); the read is done"), Z.say(STREET, "FALLBACK: One leaves the lair before the Dominate Mind"), Z.w(2)]
    c = [Z.prem_att(12118),
         Z.E("zone One=", "lua", after="zt", within=8, mn=1, premise=True, quote="the threat list was read; otherwise cannot judge"),
         Z.F("Mago=nil", "lua", after="zt", within=8,
             quote="L-U1: the aggro puts the whole zone in combat, so the far bot Mago is on Lucifron's threat list (boss_lucifron.cpp:48-64, rows:L377-378)")]
    fight = Z.Step("Fight", "Lucifron is pulled: the zone, with Mago far away, goes onto his threat list", a, c)
    card("mc-lucifron-zone", "Lucifron", "Molten Core: Lucifron's aggro puts the zone in combat", Z.finish(pre[0], pre[1:] + [fight]), 200,
         ["SHEET row L-U1. Mago joins at the Majordomo's lair spot, far from Lucifron, and is held passive; One goes back and pulls.",
          "UNVERIFIED: that a held bot far away appears in `.list threat`; the first lab run is the probe (a red with Mago=nil on both worlds would mean the read, not the pulse)."],
         companion=names)
    CARDS[-1].raid = True


def card_gehennas_zone():
    """GH-U1: Gehennas's aggro puts the whole zone in combat (boss_gehennas.cpp:65-69, SetInCombatWithZone). The probe is a bot far away, held
    passive and out of the fight: it is on his threat list only if the zone pulse put it there."""
    names = ["Mago"]
    pre = raid_steps(names, "Setup: a new instance at Gehennas's spot, Mago joins far away", "Gehennas", 56737, join_spot=DOMO_SPOT, ai=True)
    pre[3].actions += [Z.say(".bot stay Mago", "FALLBACK: Mago holds where he stands, far from Gehennas"), Z.w(1),
                    Z.say(".bot strategy +passive Mago", "FALLBACK: Mago takes no action but staying"), Z.w(1)]
    a = Z.hop_to(56737, "One back at Gehennas's spot, Mago stays at the lair spot", wait=2) + [Z.say(".gm off", "One is a player: the pull"), Z.w(1)]
    a += Z.pull_boss(12259, "Gehennas", 56737) + [Z.w(4)]
    a += [Z.mark("zt"), Z.lua("trtord = {} TRTV = {} return 'th reset zt'", "the threat capture is cleared before the read"),
          Z.pick("Gehennas", every=0.5, mx=16), Z.w(0.5),
          Z.say(".list threat", "FALLBACK, a GM read: Gehennas's threat list (`.list threat` reads the selected unit)"), Z.w(2),
          Z.lua("local o, m = 'nil', 'nil' for k, v in pairs(TRTV) do if string.find(k, '^One') then o = tostring(v) end if string.find(k, '^Mago') then m = tostring(v) end end "
                "return 'zone One=' .. o .. ' Mago=' .. m", "the threat read: One and the far bot (the bots' names carry a world suffix, so the keys match by prefix)")]
    c = [Z.prem_att(12259),
         Z.E("zone One=", "lua", after="zt", within=8, mn=1, premise=True, quote="the threat list was read; otherwise cannot judge"),
         Z.F("Mago=nil", "lua", after="zt", within=8,
             quote="GH-U1: the aggro puts the whole zone in combat, so the far bot Mago is on Gehennas's threat list (boss_gehennas.cpp:65-69, rows:L398-399)")]
    fight = Z.Step("Fight", "Gehennas is pulled: the zone, with Mago far away, goes onto his threat list", a, c)
    card("mc-gehennas-zone", "Gehennas", "Molten Core: Gehennas's aggro puts the zone in combat", Z.finish(pre[0], pre[1:] + [fight]), 200,
         ["SHEET row GH-U1. Mago joins at the Majordomo's lair spot, far from Gehennas, and is held passive; One goes back and pulls.",
          "UNVERIFIED: that a held bot far away appears in `.list threat`; the first lab run is the probe (a red with Mago=nil on both worlds would mean the read, not the pulse)."],
         companion=names)
    CARDS[-1].raid = True


def card_domo_cache():
    """MJ-M13: Majordomo's defeat respawns the Firelord's cache 179703 for an hour (instance_molten_core.cpp:331-335, rows:L617)."""
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    a = Z.pull_boss(DOMO_E, DOMO, None) + [Z.w(10)] + Z.stop_melee() + [Z.w(1)] + clear_adds("k0") + [
        Z.wait_for("chat", "I submit", 30, after="k0", mk="df", c="the last add's death: his defeat yell"), Z.w(3),
        Z.mark("gn"), Z.say(".gobject near 300", "FALLBACK, a GM read: the game objects within 300 yd of One, the cache among them"), Z.w(3)]
    c = [Z.prem_att(DOMO_E),
         Z.E("I submit", "chat", after="k0", within=40, mn=1, premise=True, quote="Majordomo is defeated; otherwise the cache cannot be judged"),
         Z.E("179703", "chat", after="gn", within=6, mn=1,
             quote="MJ-M13: the defeat respawns the Firelord's cache 179703 (instance_molten_core.cpp:331-335, rows:L617)")]
    fight = Z.Step("Defeat", "Majordomo and his eight adds: the defeat, then the cache is looked for", a, c)
    card("mc-majordomo-cache", "Majordomo", "Molten Core: Majordomo's defeat respawns the Firelord's cache", Z.finish(st, [fight]), 150,
         ["SHEET row MJ-M13. " + DOMO_NOTE,
          "UNVERIFIED: that `.gobject near 300` reaches the cache from where One stands after the defeat, and that its reply names the entry 179703 (the reply's text was not re-read from the command source); the first lab run is the probe."])


def card_rag_done():
    """RA-M9 (slot 9): Ragnaros's encounter slot 9 is IN_PROGRESS at his aggro and DONE at his death (boss_ragnaros.cpp:190, :208-212, rows:L329, L333).
    The kill yell (a player he kills) is not here: One is a god, nobody dies."""
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    r = route_step(engage_win=20, tick_win=78)
    sa, sc = slot(9, "d1", 1, "RA-M9: his aggro writes slot 9 = 1 (boss_ragnaros.cpp:190, rows:L329)")
    a = [Z.stamp("trtB"), Z.pick(RAG, every=0.5, mx=16), Z.w(0.5)] + sa
    fight = Z.Step("Fight", "Ragnaros fights One: his aggro writes slot 9 = 1", a,
                   [sc])
    a = [Z.say(".gm off", "One is a player: the kill is a player's damage"), Z.w(1), Z.pick(RAG, every=0.5, mx=16), Z.w(0.5), Z.mark("kb")]
    a += [Z.kill_to_death(RAG, mk="kd"), Z.w(2)]
    sa, sc = slot(9, "d3", 3, "RA-M9: his death writes slot 9 = 3, DONE (boss_ragnaros.cpp:208-212, rows:L333)")
    a += sa
    death = Z.Step("Death", "Ragnaros dies to the raid's damage: his death writes slot 9 = 3", a,
                   [Z.E("hp- 11502 0/", "wire", after="kb", within=60, mn=1, premise=True,
                        quote="Ragnaros dies to `.damage`; otherwise the death's slot 9 = 3 cannot be judged"), sc])
    card("mc-ragnaros-done", "Ragnaros", "Molten Core: Ragnaros's encounter slot 9", Z.finish(st, [r, fight, death]), 360,
         ["SHEET row RA-M9 (the slot part). " + DOMO_NOTE,
          "The kill yell needs a player Ragnaros kills (One is a god): not here. RA-M7 and RA-M8 need the eight sons banished: no banish source.",
          "UNVERIFIED: that `.damage` over his whole health kills him in the engage window (his attack-start yell phase) and that `.gm off` after the route leaves One in reach."])


def card_rag_kill_yell():
    """RA-M9 (the yell): Ragnaros yells SAY_KILL "DIE INSECT!" when he kills a player, never for Majordomo
    (boss_ragnaros.cpp:213-220; rows event 1150205 KILLED_UNIT, rows:L329, broadcast 409114). One takes his god mode off and dies to him."""
    st = domo_setup("Setup: a new instance, Majordomo called at his lair spot, selected")
    r = route_step(engage_win=20, tick_win=78)
    a = [Z.lua("TargetUnit('player') return 'self'", "One selects himself: `.modify hp` and `.god off` take the selection"), Z.w(0.5),
         Z.say(".gm off", "One is a player: Ragnaros's blow is a fight's damage"), Z.w(1),
         Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
         Z.mark("sl"), Z.say(".god off", "his blows kill One"),
         Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=20), Z.w(0.5),
         Z.lua("if UnitIsDeadOrGhost('player') then return 'rag died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'rag died=gm'",
               "the read: Ragnaros killed One (a GM `.die` only ends a card whose premise already failed)"), Z.w(4)]
    c = [Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
         Z.E("rag died=fight", "lua", after="sl", within=25, mn=1, premise=True, quote="Premise: One died in the fight (Ragnaros's melee or Magma Blast), not by a GM `.die`; otherwise the kill yell cannot be judged"),
         Z.E("DIE INSECT!", "chat", after="sl", within=25, mn=1, mx=1, quote="RA-M9 a player he kills gets his kill yell SAY_KILL, once (boss_ragnaros.cpp:213-220; rows event 1150205, rows:L329)")]
    r.checks.append(Z.F("DIE INSECT!", "chat", after="e70", within=45, quote="RA-M9 no kill yell after his Elemental Fire on Majordomo: Majordomo's death there (the C++ kills him) is excluded (boss_ragnaros.cpp:215-216)"))
    slay = Z.Step("Slay", "One drops his god mode at 1000 hp: Ragnaros kills him and yells", a, c)
    card("mc-ragnaros-kill-yell", "Ragnaros", "Molten Core: Ragnaros's kill yell on a player, not on Majordomo", Z.finish(st, [r, slay]), 300,
         ["SHEET row RA-M9 (the yell part; the slot part is mc-ragnaros-done). " + DOMO_NOTE,
          "One takes his god mode off after the route (the card's subject is the death of a player): his death is the cause of the yell.",
          "UNVERIFIED: that Ragnaros's blows (melee or Magma Blast 20565 out of reach) kill One at 1000 hp within 20 s; that the kill yell lands in One's chat log after his death (a yell is map-wide)."])
    CARDS[-1].god_off = "the card's subject is his kill of a player: the lead dies to Ragnaros in the Slay step, so the god-off is the cause"


def build():
    for b in BOSSES:
        card_boss(*b)
    card_lucifron_zone()
    card_rag_done()
    card_rag_kill_yell()
    card_domo_cache()
    card_gehennas_zone()
    card_geddon_inferno()
    card_geddon_resist()
    card_golemagg_ragers_die()
    card_golemagg_reset()
    card_golemagg_rager_heal()
    card_lab_aid()
    card_domo_timers()
    card_domo_gate()
    card_domo_adds()
    card_domo_gossip()
    card_rag_timers()
    card_rag_submerge()
    card_majordomo_runes()
    card_majordomo_rune_douse()
    card_majordomo_rune_live_boss()
    card_incindis_timers()
    card_incindis_eggs()
    card_garr_firesworn()
    card_slot("mc-lucifron-slot", "Lucifron", "Lucifron", 12118, 56605, 7, "L-M4", "boss_lucifron.cpp:48-64; molten_core.h:46", "rows:L185-187")
    card_slot("mc-gehennas-slot", "Gehennas", "Gehennas", 12259, 56737, 6, "GH-M5", "boss_gehennas.cpp:60-76; molten_core.h:45", "rows:L200-202")
    card_slot("mc-magmadar-slot", "Magmadar", "Magmadar", 11982, 56683, 5, "MG-M7", "boss_magmadar.cpp:61-77; molten_core.h:44", "rows:L191-193")
    card_slot("mc-shazzrah-slot", "Shazzrah", "Shazzrah", 12264, 56608, 2, "S-M6", "boss_shazzrah.cpp:60-78; molten_core.h:41", "rows:L207-209")
    card_slot("mc-garr-slot", "Garr", "Garr", 12057, 56609, 4, "G-M8", "boss_garr.cpp; molten_core.h:43", "rows:L223-225")
    card_slot("mc-geddon-slot", "Baron-Geddon", "Baron Geddon", 12056, 56655, 1, "BG-M5", "boss_baron_geddon.cpp; molten_core.h:40", "rows:L346-348")
    card_slot("mc-sulfuron-slot", "Sulfuron", "Sulfuron Harbinger", 12098, 56677, 0, "SU-M6", "boss_sulfuron_harbinger.cpp:68-73; molten_core.h:39", "rows:L215-217")
    card_magmadar_spit()
    card_magmadar_look()
    card_shazzrah_blink()
    card_domo_teleport()
    card_domo_teleport_second()
    card_garr_explode_scaled()
    card_rag_might()
    card_garr_separation()
    card_incindis_reset()
    card_garr_eruption()
    card_thane_timers()
    card_thane_home()
    card_thane_runes_image()
    card_twins_pull()
    card_twins_health()
    card_trash_fire_blossom()
    card_trash_core_hound_debuff()
    card_trash_core_hound_rise()
    card_trash_firelord()
    card_trash_lava_surger()
    card_gate("mc-geddon-armageddon", "Baron-Geddon", "Baron Geddon", 12056, 56655,
              [(90000, 5500, "spell 20478 by 12056", ["aura+ 12056 20478"], "BG-M4 Armageddon 20478 below 5 % (boss_baron_geddon.cpp:90-106, rows:L349)")],
              ["SHEET row BG-M4. Done in the first seconds, before the first Inferno (18 s), so BG-E1 (Armageddon during Inferno) is not touched. Armageddon is an instant cast: its lines are `spell 20478 ... hit` and `aura+ 12056 20478`, no `start`; about 8 s later the explosion 20479 (231's r523, both worlds)."],
              tail=12, follow=("spell 20479 by 12056", ["start 20479 by 12056 "], "BG-M4 the explosion 20479 about 8 s after Armageddon (boss_baron_geddon.cpp:90-106)"))
    card_gate("mc-golemagg-enrage", "Golemagg", "Golemagg the Incinerator", 11988, 56684,
              [(89500, 1500, "spell 19953 by 11988", ["start 19953 by 11988 ", "aura+ 11988 19953"], "GO-M3 Enrage 19953 below 10 % (boss_golemagg.cpp:118-122, rows:L239)")],
              ["SHEET rows GO-M3 and GO-M4: Earthquake 19798 every 3 s only once enraged (none before the gate, one within 10 s after)."],
              follow=("start 19798 by 11988 ", ["spell 19798 by 11988"], "GO-M4 Earthquake 19798 once enraged (boss_golemagg.cpp:132-141, rows:L240)"))


def main():
    build()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    if "--map" in sys.argv:
        update_map()
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:\n  " + "\n  ".join(DIRTY))
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards, changed %d" % (len(CARDS), len(DIRTY)))


if __name__ == "__main__":
    main()
