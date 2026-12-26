"""Blackwing Lair cards, the ZG way (owner order 2026-12-04): one card per boss mechanic group, generated, never hand edited.

Edit this script and run it again, never a card.toml:  python test-cases/BlackwingLair/bwl_cards.py [--check] [--map]
Spec: test-cases/BlackwingLair/SHEET.md (mechanic rows M/E/U/P, each M row names its card). C++ tables: maintainer docs/layer2/<boss>-cpp.md.
Uses the ZG generator's helpers (test-cases/ZulGurub/zg_cards.py); the ZG constants are overridden for map 469 before any card is built.
Engine mechanics layer 1 proved (trt docs/layer1-engine-case-table.md) are not re-proved here.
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
GENERATED_BY = "core:test-cases/BlackwingLair/bwl_cards.py"
DUNGEON = "BlackwingLair"
DISPLAY = "Blackwing Lair"
RELEASE = "the release named on the day of the run (the TC line is written then)"
DIRTY = []
CARDS = []

# ---------------------------------------------------------------- map 469
Z.UNBIND = ".instance unbind 469"
STREET = ".go xyz -7527 -1225 285.73 0"        # outside Blackrock Spire's lair door, leaves any instance
RAZ_G, VAEL_G = 84388, 84512                  # creature guids of the live spots (the old BWL cards)
RAZ_E, VAEL_E, ORB_E = 12435, 13020, 14453
RAZ, VAEL = "Razorgore the Untamed", "Vaelastrasz the Corrupt"
TRASH = ("the card plays in a fresh instance at its subject; the Setup writes Razorgore DONE (`.lab instance done 0`) and kills nothing "
         "else: the party and the room's own state are the card's premise")


def to_outside(pre_out=()):
    """Out of any instance by the street hop, then a new instance (map 469 unbind): the Z helper with BWL's hop."""
    return list(pre_out) + [Z.say(STREET, "FALLBACK, setup: out of any instance (BWL's street hop)"), Z.w(6),
            Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"),
            Z.w(2), Z.mark("ub"), Z.say(Z.UNBIND, "FALLBACK, setup: the next entry is a new instance"),
            Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


def room_acts(name, guid, done, pre_out=()):
    """A fresh instance, One (GM) at `guid`'s spot, the W2 AI read of the subject; `done`: Razorgore (read first) is written DONE by the lab command."""
    a = Z.start_acts() + to_outside(pre_out)
    a += Z.hop_to(RAZ_G, "into a fresh instance in Razorgore's room (the module's entrance state)")
    if done:
        a += Z.ai_read(RAZ)
        a += [Z.mark("d1"), Z.say(".lab instance done 0", "FALLBACK, a lab aid: Razorgore is DONE (slot, doors, room empty)"), Z.w(4), Z.w(7)]
        if guid != RAZ_G:
            a += Z.hop_to(guid, "One (GM) at the subject's live spot")
            a += Z.ai_read(name, tag="v")
    else:
        a += Z.ai_read(name)
    return a


def done_checks():
    return [Z.E("state 0 -> 3 (DONE)", "chat", after="d1", within=6, mn=1, premise=True,
                quote="`.lab instance done 0` answered `state 0 -> 3 (DONE)` (Razorgore done); otherwise cannot judge"),
            Z.F("does not offer", "chat", after="d1", within=6, premise=True,
                quote="the instance offers `.lab instance done 0` (TW_LAB_TESTS build, module loaded, One inside 469); otherwise cannot judge")]


def setup(text, name, guid, done=True, pre_out=()):
    return Z.setup_step(text, room_acts(name, guid, done, pre_out), (done_checks() + Z.ai_checks(RAZ) if done else []) + (Z.ai_checks(name, tag="v") if (done and guid != RAZ_G) else ([] if done else Z.ai_checks(name))))


class C:
    def __init__(self, cid, group, title, steps, est, header, lead="One", companion=None):
        self.cid, self.group, self.title, self.steps, self.est, self.header = cid, group, title, steps, est, header
        self.lead, self.companion = lead, companion or []
        self.setup_extra = None
        self.own_setup = False
        self.raid = False
        self.timeout = Z.timeout_of(est)


def card(*a, **k):
    CARDS.append(C(*a, **k))


# ---------------------------------------------------------------- Vaelastrasz the Corrupt (13020)
def spell(i, ent):
    return "start %d by %d " % (i, ent)


def card_vaelastrasz_timers():
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G)
    # the speech starts the fight: quest accept is not needed, a GM reads the gossip pages (BeginSpeech: line 2 at once, line 3 after 16 s,
    # the attack after 10 s more, boss_vaelastrasz.cpp:316-345); the fight is then One's, held in melee
    # his gossip is off until the intro ends: the areatrigger 3626 (-7529 -1007 409) starts it (b292c2), Nefarius speaks, and +26.0 s later
    # Vaelastrasz gets QUESTGIVER|GOSSIP (boss_vaelastrasz.cpp:296-310); a click before that finds no service
    a = [Z.say(".go xyz -7516.5 -1007.2 409 469", "parked in GM mode, 12.6 yd out of the areatrigger"), Z.w(3),
         Z.say(".gm off", "One is a player: the trigger needs one, and the gossip click needs a selectable unit"),
         Z.say(".go xyz -7529 -1007 409 469", "onto areatrigger 3626: the intro starts"), Z.w(3),
         Z.say(".go creature %d" % VAEL_G, "back to Vaelastrasz"), Z.w(28),
         Z.lua("TargetByName('%s', true) return 'v asked'" % VAEL), Z.w(1),
         Z.mark("sp"), Z.A({"click": VAEL_G}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g1'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'no!!!') ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g2'"),
         Z.wait_for("wire", Z.att(VAEL_E), 60, after="sp", mk="a", c="the speech ends in his attack on One"),
         Z.stamp("trtA"), Z.pick(VAEL, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON]
    tl = Z.TL("trtA", "t", anchor=(Z.att(VAEL_E), "wire", "sp"), keep=VAEL)
    c = [Z.E(Z.att(VAEL_E), "wire", after="sp", within=60, mn=1, premise=True, quote="he attacks One after the speech; otherwise cannot judge")]
    # Cleave 6000 / 5000..10000; Flame Breath 8000 / 5000..10000; Fire Nova 4000 / 2000; Tail Sweep 8000 / 4000..6000 (vaelastrasz-cpp.md)
    c += [Z.W(tl, spell(19983, VAEL_E), 5.5, 7.5, "V-M1 Cleave 19983: first at 6 s (boss_vaelastrasz.cpp:401-408)"),
          Z.W(tl, spell(23461, VAEL_E), 7.5, 9.5, "V-M2 Flame Breath 23461: first at 8 s (:409-416)"),
          Z.W(tl, spell(23462, VAEL_E), 3.5, 5.5, "V-M3 Fire Nova 23462: first at 4 s (:418-425)"),
          Z.W(tl, spell(15847, VAEL_E), 7.5, 12.5, "V-M4 Tail Sweep 15847: due at 8 s (:427-434), and tried every tick until it goes out: the Flame Breath cast due at 8 s holds it back until that cast ends (r493: first at +10.1 s on the C++ and +10.95 s on the rows)"),
          Z.W(tl, spell(23620, VAEL_E) if False else " 23620 x", 44, 47, "V-M5 Burning Adrenaline on the tank: first at 45 s (:358-390)", log="wire")]
    a += tl.acts() + [Z.w(1)]
    st2 = Z.Step("Fight", "Vaelastrasz fights One: the first casts at their first times, the tank's Burning Adrenaline at 45 s", a, c)
    card("bwl-vaelastrasz-timers", "Vaelastrasz", "Blackwing Lair: Vaelastrasz's first timers (Cleave, Flame Breath, Fire Nova, Tail Sweep, Burning Adrenaline on the tank)",
         Z.finish(st, [st2]), 120,
         ["Layer 3: the boss's own rows only (spell ids, first times, tank rule); engine mechanics are layer 1. Razorgore is written DONE by `.lab instance done 0` in the Setup.",
          "Rows vs C++: SHEET.md rows V-M1..V-M5. The caster Burning Adrenaline (15 s, random mana user) needs a bot with mana and stays for a later card."])


def card_vaelastrasz_intro():
    """Vaelastrasz's intro (D9 + D10) and the quest (D12): the proven b292c2 steps 2.1 and 2.2 (`_ported/vaelastrasz-intro.src.toml`), after the lab Setup."""
    import tomllib
    src = tomllib.load(open(os.path.join(HERE, "_ported", "vaelastrasz-intro.src.toml"), "rb"))
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G)
    steps = []
    for s in src["step"]:
        for ck in s.get("checks", []):
            if ck.get("after") and "within" not in ck and "before" not in ck and ("expect" in ck or "forbid" in ck):
                ck["within"] = 120
        steps.append(Z.Step(s["name"], s["card_text"], [(d, None) for d in s["actions"]], list(s.get("checks", [])), bool(s.get("control"))))
    card("bwl-vaelastrasz-intro", "Vaelastrasz", "Blackwing Lair: Vaelastrasz's intro (Nefarius, Corruption, the lines, gossip at +26 s) and the quest 8730",
           Z.finish(st, steps), 300,
           ["Layer 3: SHEET V-U2 (intro) and the quest D12, ported unchanged from b292c2 steps 2.1 and 2.2 after the lab Setup (`.lab instance done 0`).",
            "Not here: Burning Adrenaline on a mana user (V-U1, needs bots with mana) and the speech/fight (bwl-vaelastrasz-timers)."])
    CARDS[-1].setup_extra = src.get("setup") or {"quests_rewarded": [8555]}


def card_chromaggus_enrage():
    """C-U2: Enrage 28747 is a health gate, not a timer (boss_chromaggus.cpp:426-432: below 20 %, once; rows script 1402022): the card sets his health to 100000, takes it to 21 %,
    sees no Enrage, then takes it to 19 % and sees it."""
    st = setup("Setup: a new instance, Razorgore done, Chromaggus selected", CHR, CHR_G)
    a = [Z.say(".go xyz -7508.5 -1093.5 477.0 469", "beside the lever 361967 (GM mode)"), Z.w(2),
         Z.mark("lv"), Z.A({"use": {"object": 361967}}), Z.w(4),
         Z.say(".go creature %d" % CHR_G, "back to Chromaggus, who is selectable now"), Z.w(3),
         Z.lua("TargetByName('%s', true) return 'c asked ' .. tostring((UnitName('target')))" % CHR), Z.w(1),
         Z.mark("pw"), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.say(".damage 1", "the pull: a hit on the selected Chromaggus"),
         Z.wait_for("wire", Z.att(CHR_E), 30, after="pw", mk="a", c="the hit makes him attack One"),
         Z.pick(CHR, every=0.5, mx=16), Z.w(0.5), Z.FACE,
         Z.mark("e0"), Z.say(".modify hp 100000", "his health and maximum 100000: percentages are now easy to set"), Z.w(1),
         Z.say(".damage 79000", "to 21 %: above the gate"), Z.w(5),
         Z.mark("e1"), Z.say(".damage 2000", "to about 19 %: below the gate"), Z.w(6), Z.mark("e2")]
    gate = dict(text="start 28747 by %d " % CHR_E, any_=["spell 28747 by %d" % CHR_E])
    c = [Z.prem_att(CHR_E), Z.E("go~ 179116 state 1 -> 0", "wire", after="lv", within=6, mn=1, premise=True, quote="the lever opened the side door 179116; otherwise cannot judge"),
         Z.F(gate["text"], "wire", after="e0", before="e1", any_=gate["any_"], quote="no Enrage while he is at 21 % (the gate is below 20 %, :426)"),
         Z.E(gate["text"], "wire", after="e1", within=6, mn=1, mx=1, quote="Enrage 28747 once when he is below 20 % (:426-432; rows 1402022)")]
    fight = Z.Step("Fight", "Chromaggus at 100000 health: 21 % no Enrage, 19 % Enrage", a, c)
    card("bwl-chromaggus-enrage", "Chromaggus", "Blackwing Lair: Chromaggus's Enrage (28747) below 20 % health",
         Z.finish(st, [fight]), 120,
         ["Layer 3: SHEET C-U2, the health gate; `.modify hp` sets his health and maximum, `.damage` takes the percentage down (reference: .modify hp sets max)."])


def card_chromaggus_afflictions():
    """Chromaggus's Chroma Heal (D22) and Chromatic Mutation (D21): the proven b292c4 steps 4.4 and 4.5 (`_ported/chromaggus-afflictions.src.toml`) after the lab Setup and a lever pull."""
    import tomllib
    src = tomllib.load(open(os.path.join(HERE, "_ported", "chromaggus-afflictions.src.toml"), "rb"))
    st = setup("Setup: a new instance, Razorgore done, Chromaggus selected", CHR, CHR_G)
    steps = []
    for s in src["step"]:
        for ck in s.get("checks", []):
            if ck.get("after") and "within" not in ck and "before" not in ck and ("expect" in ck or "forbid" in ck):
                ck["within"] = 150
        steps.append(Z.Step(s["name"], s["card_text"], [(d, None) for d in s["actions"]], list(s.get("checks", [])), bool(s.get("control"))))
    card("bwl-chromaggus-afflictions", "Chromaggus", "Blackwing Lair: Chromaggus's Chroma Heal (a dead red player) and Chromatic Mutation (five afflictions on one player)",
         Z.finish(st, steps + [Z.Step("End", "Two logs out", [Z.say(".gm on", "FALLBACK: GM for the end"), Z.w(0.5), Z.say(".bot remove Two", "the end: Two logs out"), Z.w(2),
                                                     Z.say(".lab roll clear", "FALLBACK, a lab aid: the forced rolls and picks of this card are dropped, none stays on the world"), Z.w(1)], [], control=True)]), 330,
         ["Layer 3: SHEET C-U1 (the brood afflictions' end effects), from b292c4 steps 4.4 and 4.5 after the lab Setup, with the lever and the pull of bwl-chromaggus-timers; the kind and the victims are FORCED with `.lab roll force` / `.lab pick force` (TW_LAB_TESTS, lab/roll-force overlay): Red on One, then the four other afflictions by `.aura` and Red forced on Two. The draw tables (kinds, 1 in 5, passes, spells, mutation) are checked statically by chromaggus_kind_table_check.py.",
          "Not here: the timers (bwl-chromaggus-timers), the blue/green/bronze/black effects and the 11..15 targets per cast, Enrage (C-U2)."],
         companion=["Two"])
    CARDS[-1].god_off = "the lead dies with the red Brood Affliction so Chromaggus's Chroma Heal (23168) can be judged; it is revived and god mode is on again at once"


def card_chromaggus_lever():
    """C-U3: the door and the lever clock. The old b292c4 step Krok 4.1 (`_ported/chromaggus-lever.src.toml`): UNIT_FLAG_NOT_SELECTABLE before the
    lever 361967, the side door 179116, then the walk to the lever, to Flamegor's room and home (SetWalk, MovePoint). Its eyes clause and screenshots
    are dropped; the quotes and card texts are in English."""
    import tomllib
    src = tomllib.load(open(os.path.join(HERE, "_ported", "chromaggus-lever.src.toml"), "rb"))
    st = setup("Setup: a new instance, Razorgore done, Chromaggus selected", CHR, CHR_G)
    steps = []
    for s in src["step"]:
        for ck in s.get("checks", []):
            if ck.get("after") and "within" not in ck and "before" not in ck and ("expect" in ck or "forbid" in ck):
                ck["within"] = 120
        steps.append(Z.Step(s["name"], s["card_text"], [(d, None) for d in s["actions"]], list(s.get("checks", [])), bool(s.get("control"))))
    card("bwl-chromaggus-lever", "Chromaggus", "Blackwing Lair: Chromaggus's side door and lever (NOT_SELECTABLE before it, the walk to the lever, Flamegor's room and home)",
         Z.finish(st, steps), 120,
         ["Layer 3: SHEET C-U3, ported from b292c4 Krok 4.1 after the lab Setup: the flags, the door, the walk and the home.",
          "The old card's eyes clause and screenshots are dropped; the quotes and card texts are in English."])


# ---------------------------------------------------------------- Razorgore the Untamed (12435): the done state
def card_razorgore_done():
    st = setup("Setup: a new instance, Razorgore read, then written DONE", RAZ, RAZ_G, done=True)
    a = [Z.mark("rs"), Z.lua("TargetByName('%s', true) return 'raz target=' .. tostring((UnitName('target')))" % RAZ), Z.w(1),
         Z.mark("ls"), Z.say(".instance listbinds", "FALLBACK, a GM read: the binds of the instance"), Z.w(3)]
    c = [Z.E("raz target=nil", "lua", after="rs", within=6, mn=1,
             quote="R-M-done: the room has no Razorgore after `.lab instance done 0` (he, the orb, the eggs and the guards are removed)"),
         Z.E("map: 469", "chat", after="ls", within=6, mn=1, quote="R-M-done: the instance is a 469 instance (`.instance listbinds`)")]
    st2 = Z.Step("Done state", "Razorgore is DONE: the room has no Razorgore", a, c)
    # R-M8 (a28 Krok 0): the five bosses of the next rooms stand, each picked by name at its own spot
    b = [Z.mark("b0")]
    bc = []
    for g, nm, tag in ((85780, "Ebonroc", "eb"), (85783, "Flamegor", "fg"), (84387, "Broodlord Lashlayer", "bl"), (84572, "Firemaw", "fm"), (85784, "Chromaggus", "ch")):
        b += [Z.say(".go creature %d" % g), Z.w(4), Z.lua("TargetByName('%s', true) return 'b0 %s asked'" % (nm, tag)), Z.w(2),
              Z.lua("return 'b0 %s=' .. tostring((UnitName('target')))" % tag)]
        bc.append(dict(expect="b0 %s=%s" % (tag, nm), log="lua", after="b0", within=60, min=1, quote="R-M8: %s stands after Razorgore is DONE (spawn_flags 2: only the row loads him)" % nm))
    st3 = Z.Step("The bosses stand", "after Razorgore is DONE Ebonroc, Flamegor, Broodlord Lashlayer, Firemaw and Chromaggus stand", b, bc)
    card("bwl-razorgore-done", "Razorgore", "Blackwing Lair: Razorgore written DONE (slot, doors, empty room, the five bosses stand)", Z.finish(st, [st2, st3]), 100,
         ["R-M-done: the module's DONE state of slot 0; the fight itself is bwl-razorgore-eggs (a later piece of this generator).", "R-M8: the five bosses stand, ported from a28 Krok 0."])



# ---------------------------------------------------------------- the boss cards driven by their first and repeat times
# (entry, name, guid, group, card id, title, [(sheet row, spell, label, [(lo, hi) windows in seconds after his attack start], note)], fight seconds, header)
DRAKES = [
    (12017, "Broodlord Lashlayer", 84387, "Broodlord", "bwl-broodlord-timers",
     "Blackwing Lair: Broodlord Lashlayer's timers (Cleave, Blast Wave, Mortal Strike, Knock Away)",
     [("B-M1", 15284, "Cleave", [(7.5, 9.5)], "first 8000 (13000..20000 after); boss_broodlord.cpp"),
      ("B-M2", 23331, "Blast Wave", [(19.5, 21.5)], "first 20000 (20000..35000 after)"),
      ("B-M3", 24573, "Mortal Strike", [(24.5, 90.0)], "first 25000 (20000..30000 after); the cast is result-checked and retried every update, so it waits for melee range and sight: a Knock Away / Blast Wave chase of One can hold it back (r568 w2: the boss ran ~100 yd after One, first cast +73 s, the second 23 s later; w1 +28 s), which is legal: the window runs to 90 s (r494: +24.5 s on both worlds; a later `24573 ai no_los` is a legal refusal)"),
      ("B-M4", 18670, "Knock Away", [(19.5, 26.0)], "first 20000..25000 (12000..25000 after)")], 45,
     ["Rows vs C++ (compare 2026-12-04): all four timers OK. The 2 s zone pulse and the z-evade of the rows are rows-only (SHEET E rows)."]),
    (11983, "Firemaw", 84572, "Firemaw", "bwl-firemaw-timers",
     "Blackwing Lair: Firemaw's timers (Shadow Flame, Wing Buffet, Flame Buffet)",
     [("F-M1", 22539, "Shadow Flame", [(15.0, 18.0), (31.0, 34.5)], "first 16000, repeat 16000"),
      ("F-M2", 23339, "Wing Buffet", [(29.0, 32.5)], "first 30000, repeat 30000"),
      ("F-M3", 23341, "Flame Buffet", [(1.5, 4.0)], "first 2000, repeat 1800..3000"),
      ("F-M4", 3391, "Thrash", [(0.0, 35.0)], "one roll in 3 per ready swing (C++ boss_firemaw.cpp:123-127 after the fix, rows event 1198306); about 17 swings in the window, so at least one cast is all but certain")], 36,
     ["Rows vs C++: three timers OK. Thrash (3391) was dead code in the C++ (a typo: the gate asked for him casting) and absent from the rows; the C++ is fixed (exe b92e9e39) and the rows have the twin (script/event 1198306), so both worlds cast it on about one ready swing in three."]),
    (14601, "Ebonroc", 85780, "Ebonroc", "bwl-ebonroc-timers",
     "Blackwing Lair: Ebonroc's timers (Shadow Flame, Wing Buffet, Shadow of Ebonroc)",
     [("E-M1", 22539, "Shadow Flame", [(15.0, 18.0), (31.0, 34.5)], "first 16000, repeat 16000"),
      ("E-M2", 23339, "Wing Buffet", [(29.0, 32.5)], "first 30000, repeat 30000"),
      ("E-M3", 23340, "Shadow of Ebonroc", [(7.0, 9.5)], "first 8000, repeat 8000 (refused while the aura holds)"),
      ("E-U1", 3391, "Thrash", [(0.0, 35.0)], "one roll in 3 per ready swing (C++ boss_ebonroc.cpp:123-124, rows 1460106); about 17 swings in the window")], 36,
     ["Rows vs C++: three timers OK; Thrash is in the rows (one in three per swing)."]),
    (11981, "Flamegor", 85783, "Flamegor", "bwl-flamegor-timers",
     "Blackwing Lair: Flamegor's timers (Shadow Flame, Wing Buffet, Frenzy)",
     [("G-M1", 22539, "Shadow Flame", [(15.0, 18.0), (31.0, 34.5)], "first 16000, repeat 16000"),
      ("G-M2", 23339, "Wing Buffet", [(29.0, 32.5)], "first 30000, repeat 30000"),
      ("G-M3", 23342, "Frenzy", [(9.0, 11.5), (19.0, 21.5), (29.0, 31.5)], "first 10000, repeat 10000"),
      ("G-U1", 3391, "Thrash", [(0.0, 35.0)], "one roll in 3 per ready swing (C++ boss_flamegor.cpp:128-129, rows 1198106); about 17 swings in the window")], 36,
     ["Rows vs C++: three timers OK; Thrash is in the rows (one in three per swing)."]),
    (10162, "Lord Victor Nefarius", 85785, "Victor-Nefarius", "bwl-victor-nefarius-timers",
     "Blackwing Lair: Lord Victor Nefarius's timers (barrier, Shadow Bolt, Volley, Fear, Silence, Shadow Command)",
     [("VN-M1", 22663, "Nefarius Barrier (opening event)", [(0.3, 2.5)], "first 1000"),
      ("VN-M2", 22677, "Shadow Bolt", [(5.0, 10.0)], "first 5000, but Shadow Blink (first 1000) re-arms it to 3000..6000 after its jump; repeat 3000..10000"),
      ("VN-M3", 22665, "Shadow Bolt Volley", [(15.0, 20.0)], "first 15000 (a cast of his in progress delays it), repeat 15000"),
      ("VN-M4", 22678, "Fear", [(8.0, 13.0)], "first 8000 (a cast in progress delays it), repeat 15000..25000"),
      ("VN-M5", 22666, "Silence", [(19.5, 24.0)], "first 20000, repeat 25000..40000")], 29,
     ["Rows vs C++ (compare 2026-12-04): the six timers read DIFF/CHECK only as notation (`urand` against a range) and the phase gate (rows mask 6 = before the drakes' opening/phase 2); first times equal. Drake waves and the Scepter run are not in this card (SHEET VN-U rows)."]),
    (12460, "Death Talon Wyrmguard", 84634, "Trash", "bwl-wyrmguard-timers",
     "Blackwing Lair: Death Talon Wyrmguard's timers (Cleave, War Stomp)",
     [("T-M1", 15284, "Cleave", [(4.5, 9.5)], "first 5000..9000, repeat 5000..9000"),
      ("T-M1", 24375, "War Stomp", [(7.5, 9.5)], "first 8000, repeat 8000..14000")], 14,
     ["Rows vs C++: both OK."]),
    (12461, "Death Talon Overseer", 84557, "Trash", "bwl-overseer-timers",
     "Blackwing Lair: Death Talon Overseer's timers (Cleave, Fire Blast)",
     [("T-M3", 15284, "Cleave", [(4.5, 9.5)], "first 5000..9000, repeat 5000..9000"),
      ("T-M3", 20623, "Fire Blast", [(7.5, 9.5)], "first 8000, repeat 10000")], 14,
     ["Rows vs C++: both OK (the rows cast Fire Blast at a random attacker)."]),
    (12467, "Death Talon Captain", 84519, "Death-Talon", "bwl-death-talon-captain-timers",
     "Blackwing Lair: Death Talon Captain's timers (Cleave, Commanding Shout, Mark of Flames, Mark of Detonation)",
     [("D-M1", 15496, "Cleave", [(3.5, 8.5)], "first 4000..8000"),
      ("D-M2", 22440, "Commanding Shout", [(11.5, 25.5)], "first 12000..25000"),
      ("D-M3", 25050, "Mark of Flames", [(5.5, 7.5)], "first 6000, repeat 15000; cast by the marked attacker"),
      ("D-M4", 22438, "Mark of Detonation", [(9.5, 11.5)], "first 10000, repeat 20000")], 27,
     ["Rows vs C++: all four OK. Mark of Flames and Detonation are cast through a random attacker; the line is matched on the spell id and caster entry or player."]),
    (12464, "Death Talon Seether", 84521, "Death-Talon", "bwl-death-talon-seether-timers",
     "Blackwing Lair: Death Talon Seether's timers (Frenzy, Flame Buffet)",
     [("D-M5", 22428, "Frenzy", [(14.5, 20.0)], "first 15000 (a cast of his in progress delays it), repeat 15000"),
      ("D-M6", 22433, "Flame Buffet", [(4.5, 10.5)], "first 5000..10000, repeat 8000..12000")], 18,
     ["Rows vs C++: both in the rows (rows 1246411, 1246412); the Seether is entry 12464 (MOB_RONGE_GRIFFEMORT, the same ids in the rows 1246411/1246412); 12457 is the Blackwing Spellbinder. Flame Buffet is armed only once his victim is in melee reach (:205-209), then 5-10 s."]),
]


THREAT = {12017: (18670, "B-M4", "Knock Away"), 11983: (23339, "F-M2", "Wing Buffet"), 14601: (23339, "E-M4", "Wing Buffet"), 11981: (23339, "G-M4", "Wing Buffet")}
TRIGGERED = {22438}   # Mark of Detonation: the Captain's cast triggers it on the victim


def threat_hook():
    """the old cards' lua capture (TRTG: chat clocks, `.list threat` into TRTV), the first step of `_ported/vaelastrasz-intro.src.toml`"""
    import tomllib
    h = tomllib.load(open(os.path.join(HERE, "_ported", "vaelastrasz-intro.src.toml"), "rb"))["step"][0]
    return Z.Step(h["name"], h["card_text"], [(d, None) for d in h["actions"]], [], True)


def threat_step(ent, name, th):
    """B-M4 / F-M2 / E-M4 / G-M4: a hit of Knock Away / Wing Buffet halves the victim's threat (C++ -50 %, rows 1201705 / 1460103 / 1198103)."""
    sp, row, label = th
    a = []
    if ent == 12017:
        # ScriptedAI::EnterEvadeIfOutOfCombatArea: the Broodlord evades once he stands at z 448.6 or lower ("not move down stairs"), and a Knock Away
        # chase takes him down to z 441 (r574, both worlds: evade at fight+66 s, again 5 s after each new aggro): One stands on his platform
        # (his home -7573.9 -1035.3 449.7) before the threat is read, so the next Knock Away is the first chase of a fresh pull
        a += [Z.say(".go xyz -7576 -1033 449.7 469", "FALLBACK, a lab aid: One back on the platform beside his home, he evades once a chase takes him below z 448.6 (C++ ScriptedAI)"), Z.w(6)]
    a += [Z.pick(name, every=0.5, mx=16), Z.w(0.5),
         Z.say(".damage 5000", "FALLBACK, a lab aid: a known threat on the boss's list (a held melee never swings: 0 threat)"),
         *([Z.A({"melee": True}, "a hold, to end it at once (a `melee = false` alone is dropped by finish: no hold in the step)"), Z.w(0.5), Z.A({"melee": False}, "the `.damage` leaves One auto-attacking (r588: swing refused facing/range while the boss walks and a Knock Away throws him): the swing stops here, he stands idle as the card says")] if ent == 12017 else []),
         Z.w(2),
         Z.lua("TRTV = {} return 'th reset a'"), Z.mark("ta"), Z.say(".list threat"), Z.w(2),
         Z.lua("TRTA = TRTV.One return 'th a=' .. tostring(TRTA)")]
    a += [Z.wait_for("wire", "spell %d by %d hit" % (sp, ent), 55, after="ta", mk="hit", c="the next %s hits One" % label), Z.w(1.5),
         ]
    a += [
         Z.lua("TRTV = {} return 'th reset b'"), Z.mark("tb"), Z.say(".list threat"), Z.w(2),
         Z.lua("local a, b = TRTA, TRTV.One if a and b and a > 1000 and b >= a * 0.45 and b <= a * 0.55 then return 'th halved a=' .. a .. ' b=' .. b end return 'th bad a=' .. tostring(a) .. ' b=' .. tostring(b)")]
    c = [dict(expect="th a=", log="lua", after="ta", within=10, min=1, premise=True, quote="Premise: the threat of One on %s was read before the hit; otherwise cannot judge" % name),
         dict(expect="spell %d by %d hit" % (sp, ent), log="wire", after="ta", within=55, min=1, premise=True, quote="Premise: %s hit One; otherwise cannot judge" % label),
         dict(expect="th halved", log="lua", after="tb", within=10, min=1, quote="%s: a hit of %s halves the victim's threat (b between 45 and 55 %% of a)" % (row, label)),
         dict(forbid="th bad", log="lua", after="tb", within=10, quote="%s Must not: the threat unchanged or otherwise off after the hit" % row)]
    return Z.Step("Threat", "%s's %s hits One idle: his threat on %s is halved" % (name, label, name), a, c)


# ---------------------------------------------------------------- the raid companion block (a boss mechanic read on a second player)
# Glue over Z.pre_out_bots / Z.party_step / Z.join_acts. `raid_join` selects a bot only to root it, and every such select
# happens before One selects the boss for the fight (the click), so the card's later reads keep the boss as the selection.
# UNVERIFIED: `.bot strategy +passive <name>` is the word named by pitfalls.md:10; the first run is the probe.
RAID_LUA = (
    "function trtunit(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "function trtmc(n) local u = trtunit(n) if not u then return nil end return UnitIsCharmed(u) end "
    "if not TRTR then TRTR = CreateFrame('Frame') TRTR:RegisterEvent('CHAT_MSG_SYSTEM') TRTV = TRTV or {} trtord = {} "
    "TRTR:SetScript('OnEvent', function() local s = tostring(arg1) "
    "if string.find(s, '^Threat list for') then trtord = {} TRTV = {} end "
    "local _, _, v, n = string.find(s, '^%s*([%d%.e%+%-]+) %- Player (%a+)') "
    "if v then trtord[table.getn(trtord) + 1] = n TRTV[n] = tonumber(v) end end) end "
    "return 'raid helpers'")


def raid_setup_pre(names):
    return Z.pre_out_bots(names)


def raid_party(names):
    return Z.party_step(names)


def raid_join(names, roles, hold=True, root=None, passive=True, tag=""):
    """The bots come in as a raid at One's spot, then hold, take no action and (optionally) are rooted where they stand."""
    a = Z.join_acts(names, role=roles, attack=False, tag=tag)
    for n in names:
        if hold:
            a += [Z.say(".bot stay %s" % n, "FALLBACK: %s holds where he stands (the card reads him there)" % n), Z.w(1)]
    for n in names:
        if passive:
            a += [Z.say(".bot strategy +passive %s" % n, "FALLBACK: %s takes no action but staying" % n), Z.w(1)]
    if root:
        for n in names:
            a += [Z.until("local u = trtunit('%s') if not u then return false end TargetUnit(u) return UnitName('target') == '%s'" % (n, n),
                          every=0.5, mx=6, c="FALLBACK: %s is selected before the root is applied" % n), Z.w(1),
                  Z.say(".aura %d" % root, "FALLBACK: %s is rooted where he was read (Root %d, the old Victor card's way)" % (n, root)),
                  Z.w(1)]
    a += [Z.mark("rj" + tag), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")]
    return a


def raid_premises(names, tag=""):
    c = [Z.god_premise(n, tag) for n in names] + [Z.near_premise(n, tag) for n in names]
    c.append(Z.E("raid=%d" % (len(names) + 1), "lua", after="rj" + tag, within=5, mn=1, premise=True,
                 quote="the group is a raid of %d (One and the bots, GetNumRaidMembers()); otherwise cannot judge" % (len(names) + 1)))
    return c


def threat_read(mk, names):
    """Clear the `.list threat` capture, read the list, and print the values with the first printed name as the top."""
    cols = ["One"] + [n for n in names if n != "One"]
    expr = "local s = 'th %s top=' .. tostring(trtord[1])" % mk
    for n in cols:
        expr += " .. ' %s=' .. tostring(TRTV['%s'])" % (n, n)
    return [Z.mark(mk), Z.lua("trtord = {} TRTV = {} return 'th reset %s'" % mk, "the threat capture is cleared before the read"),
            Z.say(".list threat", "FALLBACK, a GM read: the boss's threat list, the first line is the top"),
            Z.w(2), Z.lua(expr + " return s", "the threat read: the values and the first name printed")]


def th_check(mk, names, lo=None, hi=None, top=None, lead=None):
    """A Lua verdict on the last read: every value in range, the top, and One ahead of the bots by `lead`."""
    cols = ["One"] + [n for n in names if n != "One"]
    cond = []
    for n in cols:
        if lo is not None:
            cond.append("TRTV['%s'] and TRTV['%s'] >= %d" % (n, n, lo))
        if hi is not None:
            cond.append("TRTV['%s'] and TRTV['%s'] <= %d" % (n, n, hi))
    if top:
        cond.append("trtord[1] == '%s'" % top)
    if lead:
        for n in [x for x in cols if x != "One"]:
            cond.append("TRTV['One'] and TRTV['%s'] and TRTV['One'] >= TRTV['%s'] + %d" % (n, n, lead))
    raw = "local s = 'top=' .. tostring(trtord[1])"
    for n in cols:
        raw += " .. ' %s=' .. tostring(TRTV['%s'])" % (n, n)
    return Z.lua("if %s then return 'th ok %s' end %s return 'th bad %s ' .. s" % (" and ".join(cond), mk, raw, mk),
                 "the verdict on the read %s (a missing value reads nil)" % mk)


def raid_end(names):
    """The control step that logs the bots out."""
    a = [Z.say(".gm on", "FALLBACK: GM for the end"), Z.w(1)]
    for n in names:
        a += [Z.say(".bot remove %s" % n, "FALLBACK: %s logs out" % n), Z.w(4)]
    return Z.Step("End", "the bots log out; the card is over", a, [], True)


def trace_mark(tag):
    """`.trace mark <tag>` in the map One is in: its reply names the trace file of that instance, so the run's harvest finds it (a card that
    only hops by `.go creature` names no map for the harvest to look for, and the instance's trace is not the open world's)."""
    m = "tm_" + tag
    return [Z.mark(m), Z.say(".trace mark bwl-%s" % tag, "FALLBACK, a GM read: the trace file of this instance"),
            Z.wait_for("chat", "trace mark bwl-%s" % tag, 10, after=m), Z.w(0.5)]


def aura_step(ent, name):
    """T-E1: the Death Talons re-put their picked brood power / vulnerability in their own update (C++ blackwing_lair_trash.cpp:129-133,
    rows every 100 ms), even outside the fight: take every pick off and see one come back. The Overseer has no brood power."""
    ids = (list(POWER) if ent == 12460 else []) + list(VULN)
    a = trace_mark("aura%d" % ent) + [Z.pick(name, every=0.5, mx=16), Z.w(0.5), Z.mark("us"),
         Z.lua("if UnitName('target') ~= '%s' then return 'ua bad' end if UnitIsDead('target') then return 'ua dead' end return 'ua target=%s'" % (Z.esc(name), name),
               "the premise read: the mob is alive and selected"),
         Z.w(0.5)]
    # the mark comes before the takes-off: a mark is the client's clock and the commands reach the server after it, so the mob's
    # re-put of the last pick lies after `ua` (the old cards' mark-then-command order, e.g. the lever's `lvk41`)
    a += [Z.mark("ua")]
    for i in ids:
        a += [Z.say(".unaura %d" % i, "the mob's own %d is taken off (it puts one back in its update)" % i)]
    a += [Z.w(4)]
    c = [Z.E("ua target=%s" % name, "lua", after="us", within=6, mn=1, premise=True,
             quote="the Fight step ran and %s is alive and selected; otherwise cannot judge" % name)]
    # The trace file's clock is the map's creation second plus its ms, so a trace line reads up to a second EARLIER than the wire and the client's
    # marks (r632: the re-put 0.13 s after the take-off lay before `ua`). The window starts at the trace mark of the step, before any take-off: nothing
    # puts an aura on the mob between that mark and the take-offs, so a line in it is the re-put.
    # UNVERIFIED: the judge matches `expect` as a substring of the trace line; `by` is the mob itself for a self-cast aura (the sample
    # line `aura_add by 12461 on 12461 22278`), and the first lab run is the probe.
    c.append(Z.E("aura_add by %d on %d %d" % (ent, ent, VULN[0]), "trace", after="tm_aura%d" % ent, within=8, mn=1,
                 any_=["aura_add by %d on %d %d" % (ent, ent, i) for i in VULN[1:]],
                 quote="T-E1: one vulnerability (22277..22281) is put back in the mob's own update (blackwing_lair_trash.cpp:129-133; rows every 100 ms)"))
    if ent == 12460:
        c.append(Z.E("aura_add by %d on %d %d" % (ent, ent, POWER[0]), "trace", after="tm_aura%d" % ent, within=8, mn=1,
                     any_=["aura_add by %d on %d %d" % (ent, ent, i) for i in POWER[1:]],
                     quote="T-E1: the Wyrmguard's brood power (22283, 22285..22288) is also put back in its own update (blackwing_lair_trash.cpp:129-133)"))
    return Z.Step("Aura", "%s's picked auras are taken off and come back in its own update" % name, a, c)


def card_drake(d):
    ent, name, guid, group, cid, title, rows, secs, header = d
    st = setup("Setup: a new instance, Razorgore done, %s selected" % name, name, guid)
    victor = ent == 10162
    if victor:
        # Victor is friendly, sits with a gossip and never "attacks": the third gossip page starts the event (boss_victor_nefarius.cpp:201, :250-266); the
        # clock is the Nefarius Barrier 22663 (first 1000 after the event's start), so every window is counted from the barrier less its 1 s
        BAR = "aura+ %d 22663" % ent
        # his gossip item is offered only once Chromaggus (slot 6) is DONE (GossipHello :645); the lab command writes it (r496: no option, the pages timed out)
        a = [Z.say(".go creature %d" % guid, "One beside Victor, a GM"), Z.w(3),
             Z.mark("d6"), Z.say(".lab instance done 6", "FALLBACK, a lab aid: Chromaggus (slot 6) is DONE, as Victor's gossip needs"), Z.w(4),
             Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
             Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
             Z.mark("pw"), Z.A({"click": guid}),
             Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
             Z.lua("SelectGossipOption(1) return 'g1'"),
             Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'riddles') ~= nil", 1, 10),
             Z.lua("SelectGossipOption(1) return 'g2'"),
             Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Please do') ~= nil", 1, 10),
             Z.mark("ev"), Z.lua("SelectGossipOption(1) return 'g3'"),
             Z.wait_for("wire", BAR, 30, after="ev", mk="a", c="the third gossip page starts the event; the mark is the Nefarius Barrier"),
             Z.stamp("trtA")]
        tl = Z.TL("trtA", "t", anchor=(BAR, "wire", "pw"))
        c = [Z.E("encounter 6: state 0 -> 3 (DONE)", "chat", after="d6", within=6, mn=1, premise=True, quote="`.lab instance done 6` answered `Instance encounter 6: state 0 -> 3 (DONE)` (Chromaggus done, Victor's gossip offered); otherwise cannot judge"),
             Z.E(BAR, "wire", after="ev", within=30, mn=1, premise=True, quote="the gossip started the event: Nefarius Barrier 22663 on him; otherwise cannot judge")]
        rows = [r for r in rows if r[0] != "VN-M1"]
        rows = [(s, sp, l, [(lo - 1, hi - 1) for lo, hi in w], n) for s, sp, l, w, n in rows]
    else:
        a = Z.pull_boss(ent, name, guid)
        tl = Z.TL("trtA", "t", anchor=(Z.att(ent), "wire", "pw"), keep=name)
        c = [Z.prem_att(ent)]
    for sheet, sp, label, wins, note in rows:
        for k, (lo, hi) in enumerate(wins):
            q = "%s %s %d: %s %s (%s)" % (sheet, label, sp, "first" if k == 0 else "repeat %d" % (k + 1), "cast", note)
            if sp in TRIGGERED:
                # the effect is a triggered cast by the player's side (r491: `spell 22438 by player hit on player`, `aura+ player 22438`), never a `start ... by <boss>` line
                c.append(Z.W(tl, "aura+ player %d" % sp, lo, hi, q + " -- read as the aura on its victim", any_=["spell %d by player" % sp]))
            elif sp == 3391:
                # instant self-cast: a plain cast has a start line, a script cast a launch line only
                c.append(Z.W(tl, spell(sp, ent), lo, hi, q, any_=["spell %d by %d" % (sp, ent)]))
            else:
                c.append(Z.W(tl, spell(sp, ent), lo, hi, q))
    if ent == 12017:
        # ScriptedAI::EnterEvadeIfOutOfCombatArea evades him below z 448.6 and a Knock Away chase (12-25 s, then repeated) takes him there (r574/r580):
        # One is put back on the platform beside his home every 8 s from 14 s, so a chase is cut short and Mortal Strike (result-checked, retried
        # every update, first 20-30 s; an evade resets the timers) has a boss that stands to be hit through the 90 s window
        for t in range(14, int(max(hi for _, _, _, w, _ in rows for _, hi in w)) - 4, 8):
            tl.do(t, [Z.say(".go xyz -7576 -1033 449.7 469", "FALLBACK, a lab aid: One back on the platform beside his home (a Knock Away chase takes him below z 448.6, where the core evades him)")])
    tl.do(secs, [])
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "%s fights One: each timer's casts inside their windows from his attack start" % name, a, c)
    steps = [fight]
    extra = 0
    if ent in THREAT:
        steps, extra = [threat_hook(), fight, threat_step(ent, name, THREAT[ent])], 60
        header = header + ["%s: the threat halving on a hit (%s %d) is read with `.list threat` before and after the hit, One idle in between." % (THREAT[ent][1], THREAT[ent][2], THREAT[ent][0])]
    if ent in (12460, 12461):
        steps = steps + [aura_step(ent, name)]
        extra += 20
        header = header + ["T-E1: every pick is taken off and one is back in the mob's own update within 3 s (C++ :129-133)."]
    card(cid, group, title, Z.finish(st, steps), secs + 90 + extra, ["Layer 3: the boss's own rows only; engine mechanics are layer 1. Razorgore is written DONE by `.lab instance done 0` in the Setup."] + header)


def card_death_talon_captain_aura():
    """D-E1: the Death Talon Captain puts Aura of Flames 22436 on his pack within 15 yd on every update (blackwing_lair_death_talon_captain.cpp:76-108)
    and takes it off when he dies (JustDied, :66-69). The Seether is a `.npc summon` beside him; the existing timers card stays unchanged."""
    ent, name, guid, seether = 12467, "Death Talon Captain", 84519, 12464
    st = setup("Setup: a new instance, Razorgore done, Death Talon Captain selected", name, guid)
    a = [Z.say(".go creature %d" % guid, "One (GM) beside the Captain, where the Seether is put"), Z.w(3)] + trace_mark("captain") + [
         Z.say(".npc summon %d" % seether, "FALLBACK, setup: a Death Talon Seether beside One, within 15 yd of the Captain"), Z.w(4),
         Z.mark("sm"), Z.lua("TargetByName('Death Talon Seether', true) return 'seether=' .. tostring((UnitName('target')))",
                             "the premise read: the summoned Seether is there"), Z.w(0.5)]
    a += Z.pull_boss(ent, name, guid)
    a += [Z.w(2), Z.pick(name, every=0.5, mx=16), Z.w(0.5),
          Z.mark("kd"), Z.say(".damage 999999", "the Captain is killed: the pack's Aura of Flames goes with him"), Z.w(4),
          Z.mark("kd1")]
    c = [Z.E("seether=Death Talon Seether", "lua", after="sm", within=6, mn=1, premise=True,
             quote="a Death Talon Seether stands beside the Captain after `.npc summon 12464`; otherwise cannot judge"),
         Z.prem_att(ent)]
    # UNVERIFIED: whether the `by` part is the Captain or the Seether is not known; the clause matches the shortest safe text
    # `on 12464 22436` (the add is the only aura on the Seether in this window). The first lab run is the probe.
    c.append(Z.E("aura_add by 12467 on 12464 22436", "trace", after="pw", within=4, mn=1, any_=["aura_add by 12464 on 12464 22436"],
                 quote="D-E1: within 4 s of the pull the Captain puts Aura of Flames 22436 on the Seether 12464 within 15 yd (blackwing_lair_death_talon_captain.cpp:76-108)"))
    c.append(Z.E("hp- %d 0/" % ent, "wire", after="kd", within=6, mn=1, premise=True,
                 quote="the Captain died (`.damage 999999`, his hp line reads 0); otherwise the removal cannot be judged"))
    c.append(Z.E("aura_remove by 12467 on 12464 22436", "trace", after="kd", within=4, mn=1, any_=["aura_remove by 12464 on 12464 22436"],
                 quote="D-E1: the aura goes off the pack when the Captain dies (JustDied -> SetAuraFlames(false), blackwing_lair_death_talon_captain.cpp:66-69, :96-116)"))
    card("bwl-death-talon-captain-aura", "Death-Talon", "Blackwing Lair: the Death Talon Captain's Aura of Flames on his pack and its removal at his death",
         Z.finish(st, [Z.Step("Aura", "A Seether beside the Captain takes Aura of Flames 22436; the Captain's death takes it off", a, c)]), 120,
         ["Layer 3: SHEET D-E1: the pack aura on the trace; bwl-death-talon-captain-timers is unchanged.",
          "The Seether is a `.npc summon` 12464: a temporary unit, nothing permanent is left behind."])


CHR_E, CHR, CHR_G = 14020, "Chromaggus", 85784
VULN = [22277, 22278, 22279, 22280, 22281]
POWER = [22283, 22285, 22286, 22287, 22288]
BREATH = [23308, 23310, 23313, 23315, 23187]
AFFL = [23153, 23154, 23155, 23170, 23169]


def anyof(ids, ent):
    """A cast of any of `ids` by `ent` (a triggered cast has a launch line only, a plain one a start line: Z.cast takes either)."""
    first = Z.cast(ids[0], ent)
    return dict(text=first["text"], any_=first["any_"] + [x for i in ids[1:] for x in (["spell %d by %d" % (i, ent)] + ["start %d by %d" % (i, ent)])])


def WA(tl, spec, lo, hi, quote):
    return Z.W(tl, spec["text"], lo, hi, quote, any_=spec["any_"])


def card_chromaggus():
    st = setup("Setup: a new instance, Razorgore done, Chromaggus selected", CHR, CHR_G)
    # he is NOT_SELECTABLE and immune until the lever 361967 opens the side door 179116 (boss_chromaggus.cpp:87, :141-143, :222-242); then he walks
    # (lever, Flamegor, home) and a GM is ignored by aggro: the pull is a `.damage 1` from a player on the selected boss, as the old Krok 4.3 did
    a = [Z.say(".go xyz -7508.5 -1093.5 477.0 469", "beside the lever 361967 (GM mode)"), Z.w(2),
         Z.mark("lv"), Z.A({"use": {"object": 361967}}), Z.w(4),
         Z.say(".go creature %d" % CHR_G, "back to Chromaggus, who is selectable now"), Z.w(3),
         Z.lua("TargetByName('%s', true) return 'c asked ' .. tostring((UnitName('target')))" % CHR), Z.w(1),
         Z.mark("pw"), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.say(".damage 1", "the pull: a hit on the selected Chromaggus"),
         Z.wait_for("wire", Z.att(CHR_E), 30, after="pw", mk="a", c="the hit makes him attack One; the mark is his attack start"),
         Z.stamp("trtA"), Z.pick(CHR, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON]
    tl = Z.TL("trtA", "t", anchor=(Z.att(CHR_E), "wire", "pw"), keep=CHR)
    c = [Z.prem_att(CHR_E), Z.E("go~ 179116 state 1 -> 0", "wire", after="lv", within=6, mn=1, premise=True, quote="the lever opened the side door 179116; otherwise cannot judge")]
    c += [WA(tl, dict(text="aura+ %d %d" % (CHR_E, VULN[0]), any_=["aura+ %d %d" % (CHR_E, v) for v in VULN[1:]] + [x for v in VULN for x in ("spell %d by %d" % (v, CHR_E), "start %d by %d" % (v, CHR_E))]), 0, 3, "C-M1 Shimmer: one of the five vulnerabilities (22277..22281) on himself at the start (first 0, repeat 20000), read as the aura: the C++ casts it, the rows cast it triggered (no start line, r495)"),
          WA(tl, anyof(AFFL, CHR_E), 7, 9.5, "C-M2 Brood Affliction: a cast of one of the five afflictions every 7500 (triggered; the first at 7.5 s)"),
          WA(tl, Z.cast(23128, CHR_E), 14, 17, "C-M3 Frenzy 23128: first 15000, repeat 15000"),
          WA(tl, anyof(BREATH, CHR_E), 29, 61.5, "C-M4 Breath One: one of the five breaths (first 30000..60000)")]
    # C-U1: the affliction passes of one cast: the C++ draws urand(11, 15) as the loop bound on every pass (count 11..15, skewed low); One alone is every random pick
    # and a resist is a line too. A burst comes every 7.5 s plus a tick (~7.8 s apart in the 2026-12-04 runs): window n = [7.5n - 0.5, 7.9n + 1.0]
    for n in range(1, 7):
        c.append(Z.W(tl, "spell %d by %d" % (AFFL[0], CHR_E), 7.5 * n - 0.5, 7.9 * n + 1.0,
                     "C-U1 Brood Affliction, cast %d: 11..15 passes (every pass is one hit or resist line on One)" % n, mn=11, mx=15,
                     any_=["spell %d by %d" % (i, CHR_E) for i in AFFL[1:]]))
    tl.do(63, [])
    a += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Chromaggus fights One: Shimmer at once, Brood Affliction at 7.5 s, Frenzy at 15 s, a breath between 30 and 60 s", a, c)
    card("bwl-chromaggus-timers", "Chromaggus", "Blackwing Lair: Chromaggus's timers (Shimmer, Brood Affliction, Frenzy, the first breath)",
         Z.finish(st, [fight]), 160,
         ["Rows vs C++ (compare 2026-12-04): Frenzy OK; the C++ names breaths and the vulnerability as picks, the rows hold the five spells apiece (SHEET C-N rows: tool names, not a difference to prove by this card).",
          "The five spells are matched as `any`: which two breaths a Chromaggus holds is picked at construction (DATA_CHROM_BREATH), so the card reads the timing, not the pick."])


NEF_E, NEF = 11583, "Nefarian"
NEF_SPOT = ".go xyz -7496 -1252.4 476.8 469"   # the old Nefarian cards' spot (b292n1); `.npc summon` puts a Nefarian beside One
CLASS_CALLS = [23397, 23418, 23436, 23414, 23401, 23425, 23410, 23427, 23398]


def card_nefarian_timers():
    st = setup("Setup: a new instance, Razorgore done", RAZ, RAZ_G)
    a = [Z.say(NEF_SPOT, "FALLBACK, setup: One (GM) at the Nefarian spot of the old cards"), Z.w(4),
         Z.say(".npc summon %d" % NEF_E, "FALLBACK, setup: a Nefarian beside One (a temporary unit, nothing permanent)"), Z.w(4)]
    a += Z.ai_read(NEF, tag="n")
    a += [Z.mark("pw"), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.say(".damage 1", "FALLBACK, the pull: One's first damage"),
          Z.wait_for("wire", Z.att(NEF_E), 30, after="pw", mk="a", c="his attack start on One"), Z.stamp("trtA"), Z.pick(NEF, every=0.5, mx=16), Z.w(0.5), Z.FACE]
    tl = Z.TL("trtA", "t", anchor=(Z.att(NEF_E), "wire", "pw"), keep=NEF)
    c = Z.ai_checks(NEF, tag="n") + [Z.prem_att(NEF_E),
         Z.E("start 20691 by %d " % NEF_E, "wire", after="pw", within=60, mx=9, premise=True,
             quote="Premise: at most 9 Cleaves in the fight means the lab runs Nefarian.TimerScale 1.0 (7..10 s apart: at most 6 in 46 s); at scale 0.2 there would be about 20, and the card cannot judge")]
    # the timers run once his transition is done (b_TransitionDone; rows: the phase gate) a few seconds after the pull: windows start at the C++ first time and carry the transition
    c += [Z.W(tl, "start 22539 by %d " % NEF_E, 18, 32, "N-M1 Shadow Flame 22539: first 18000..25000 after the transition (boss_nefarian.cpp:307-313)"),
          Z.W(tl, "start 22686 by %d " % NEF_E, 25, 38, "N-M2 Bellowing Roar 22686: first 25000..30000"),
          Z.W(tl, "start 22687 by %d " % NEF_E, 14.5, 22, "N-M3 Veil of Shadow 22687: first 15000"),
          Z.W(tl, "start 20691 by %d " % NEF_E, 6.5, 15, "N-M4 Cleave 20691: first 7000..10000"),
          Z.W(tl, "start 23364 by %d " % NEF_E, 9.5, 18, "N-M5 Tail Lash 23364: first 10000"),
          WA(tl, dict(text="aura+ player 23397", any_=["aura+ player %d" % i for i in CLASS_CALLS[1:]]), 25, 44,
             "N-M6 Class Call: a call (one is a warrior, 23397 lands on him) 25000..35000 after the transition; a class nobody plays is dropped and the next picked the same update (:350-368; rows script 4690231 step 19)")]
    tl.do(46, [])
    a += tl.acts() + [Z.w(1), Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    fight = Z.Step("Fight", "Nefarian fights One: the six timers at their first times (after the transition)", a, c)
    card("bwl-nefarian-timers", "Nefarian", "Blackwing Lair: Nefarian's timers (Shadow Flame, Bellowing Roar, Veil of Shadow, Cleave, Tail Lash, Class Call)",
         Z.finish(st, [fight]), 150,
         ["Rows vs C++ (compare 2026-12-04): the six timers read DIFF only as a phase gate: the rows pause them in phase mask 4 (the transition) and the C++ runs them after `b_TransitionDone` (boss_nefarian.cpp:303): the same behaviour, a nit. "
          "Class Call: the C++ drops a class nobody plays and retries at once (:353-362); the rows re-arm 1 ms in script 4690231 step 19 and 25000..35000 after a resolved call (step 18): equal, so the compare's `1 one-shot` is the event row only.",
          "A `.npc summon` Nefarian: nothing permanent is left behind. The windows carry the transition time; the first run sets them tighter."])


def card_victor_waves():
    """VN-M7: the drake waves of the event (boss_victor_nefarius.cpp:393-427): a pair of drakonids 6000 after the start, then every 6000..7000; two Chromatic
    Drakonids 7000..9000 after the start, then every 35000. The opening is the timers card's (gossip to the third page, the Nefarius Barrier is the clock)."""
    ent, guid = 10162, 85785
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", guid)
    BAR = "aura+ %d 22663" % ent
    a = [Z.say(".go creature %d" % guid, "One beside Victor, a GM"), Z.w(3),
         Z.mark("d6"), Z.say(".lab instance done 6", "FALLBACK, a lab aid: Chromaggus (slot 6) is DONE, as Victor's gossip needs"), Z.w(4),
         Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
         Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.mark("pw"), Z.A({"click": guid}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g1'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'riddles') ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g2'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Please do') ~= nil", 1, 10),
         Z.mark("ev"), Z.lua("SelectGossipOption(1) return 'g3'"),
         Z.wait_for("wire", BAR, 30, after="ev", mk="a", c="the third gossip page starts the event; the mark is the Nefarius Barrier"),
         Z.stamp("trtA")]
    tl = Z.TL("trtA", "t", anchor=(BAR, "wire", "pw"))
    DR = [14263, 14261, 14264, 14262, 14265]
    drakes = dict(text="attack start by %d " % DR[0], any_=["attack start by %d " % i for i in DR[1:]])
    c = [Z.E("encounter 6: state 0 -> 3 (DONE)", "chat", after="d6", within=6, mn=1, premise=True, quote="`.lab instance done 6` answered DONE (Chromaggus done, Victor's gossip is offered); otherwise cannot judge"),
         Z.E(BAR, "wire", after="ev", within=30, mn=1, premise=True, quote="the gossip started the event: Nefarius Barrier 22663 on him; otherwise cannot judge"),
         # the clock is the Barrier (event start + 1000), the first add pass is 6000 after the event start: 5.0..6.5 s after the Barrier
         Z.W(tl, drakes["text"], 4.5, 7.0, "VN-M7 the first pair of drakonids: two of one or two kinds, 6000 after the start (:393-406)", mn=2, any_=drakes["any_"]),
         Z.W(tl, "attack start by 14302 ", 5.5, 9.5, "VN-M8 the first two Chromatic Drakonids 14302: 7000..9000 after the start (:411-423)", mn=2),
         Z.W(tl, drakes["text"], 10.0, 15.0, "VN-M7 the second pair: the repeat of 6000..7000 after the first (:406)", mn=2, any_=drakes["any_"])]
    tl.do(50, [])
    a += tl.acts() + [Z.w(1), Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    fight = Z.Step("Fight", "The event runs: the drake pairs and the Chromatic Drakonids appear on their timers", a, c)
    card("bwl-victor-drake-waves", "Victor-Nefarius", "Blackwing Lair: Victor Nefarius's drake waves (pairs every 6-7 s, Chromatic Drakonids)",
         Z.finish(st, [fight]), 200,
         ["Layer 3: SHEET VN-M7, VN-M8. The kinds of the pair are picked at the start (five possible), so the card counts attack starts of any of the five and expects two per pass (the pair stands at two spawn points).",
          "Not here: the 42 kills that end the waves and start phase 2 (VN-U1), the Scepter run (VN-U2)."])


def victor_event_open():
    """The opening of the waves card: Victor's gossip to the third page, the Nefarius Barrier is the clock (marks d6, pw, ev; trtA stamped)."""
    ent, guid = 10162, 85785
    BAR = "aura+ %d 22663" % ent
    a = [Z.say(".go creature %d" % guid, "One beside Victor, a GM"), Z.w(3),
         Z.mark("d6"), Z.say(".lab instance done 6", "FALLBACK, a lab aid: Chromaggus (slot 6) is DONE, as Victor's gossip needs"), Z.w(4),
         Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
         Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.mark("pw"), Z.A({"click": guid}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g1'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'riddles') ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g2'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Please do') ~= nil", 1, 10),
         Z.mark("ev"), Z.lua("SelectGossipOption(1) return 'g3'"),
         Z.wait_for("wire", BAR, 30, after="ev", mk="a", c="the third gossip page starts the event; the mark is the Nefarius Barrier")]
    c = [Z.E("encounter 6: state 0 -> 3 (DONE)", "chat", after="d6", within=6, mn=1, premise=True, quote="`.lab instance done 6` answered DONE (Chromaggus done, Victor's gossip is offered); otherwise cannot judge"),
         Z.E(BAR, "wire", after="ev", within=30, mn=1, premise=True, quote="the gossip started the event: Nefarius Barrier 22663 on him; otherwise cannot judge")]
    return a, c


DRAKONID_NAMES = ["Bronze Drakonid", "Blue Drakonid", "Red Drakonid", "Green Drakonid", "Black Drakonid", "Chromatic Drakonid"]


def drakonid_killer_lua():
    """Lua: `trtk()` takes one living drakonid of Victor's waves as the target and `.damage 99999`s it (counted in TRTK); false when none is in reach."""
    names = ", ".join("'%s'" % n for n in DRAKONID_NAMES)
    return ("function trtk() local n = {%s} for i = 1, table.getn(n) do TargetByName(n[i], true) "
            "if UnitExists('target') and UnitName('target') == n[i] and not UnitIsDead('target') then SendChatMessage('.damage 99999', 'SAY') "
            "TRTK = (TRTK or 0) + 1 return true end end return false end TRTK = 0 return 'killer armed'") % names


def drakonid_killer_lua_safe():
    """Lua: the two-phase `trtk()`: a call only selects one living drakonid of Victor's waves and returns false; the next call, when the server
    has that client-side selection, `.damage 99999`s it, counts it in TRTK, clears the stored name and returns true. Sending the damage in the
    same call as the pick hits the previous selection: the server's target is a frame behind the client's."""
    names = ", ".join("'%s'" % n for n in DRAKONID_NAMES)
    return ("function trtk() local n = {%s} if TRTKS and TRTKS ~= '' and UnitExists('target') and UnitName('target') == TRTKS "
            "and not UnitIsDead('target') then SendChatMessage('.damage 99999', 'SAY') TRTK = (TRTK or 0) + 1 TRTKS = '' return true end "
            "for i = 1, table.getn(n) do TargetByName(n[i], true) "
            "if UnitExists('target') and UnitName('target') == n[i] and not UnitIsDead('target') then TRTKS = n[i] return false end end "
            "TRTKS = '' return false end TRTK = 0 TRTKS = '' return 'safe killer armed'") % names


def drakonid_killer_lua_counted():
    """Lua: `trtk(n)`: true once n drakonids of Victor's waves are dead. One call selects a living one, the next (the server has the selection by
    then) sends `.damage 99999`, the one after counts it in TRTK only when it is dead. A call that finds n dead kills nothing more."""
    names = ", ".join("'%s'" % n for n in DRAKONID_NAMES)
    return ("function trtk(want) local n = {%s} local up = UnitExists('target') and not UnitIsDead('target') "
            "if TRTKS == 'hit' then TRTKS = '' if not up then TRTK = TRTK + 1 end end "
            "if TRTK >= want then return true end "
            "if TRTKS == 'sel' and up then SendChatMessage('.damage 99999', 'SAY') TRTKS = 'hit' return false end "
            "TRTKS = '' for i = 1, table.getn(n) do TargetByName(n[i], true) "
            "if UnitExists('target') and UnitName('target') == n[i] and not UnitIsDead('target') then TRTKS = 'sel' return false end end "
            "return false end TRTK = 0 TRTKS = '' return 'killer armed'") % names


DRAKE_COUNT_LUA = ("local seen, byname, comb, n = {}, {}, {}, 0 "
                   "for i = 1, 90 do TargetNearestEnemy() if UnitExists('target') and not UnitIsDead('target') then local nm = UnitName('target') "
                   "local g = (UnitGUID and UnitGUID('target')) or (nm .. i) "
                   "if string.find(nm, 'Drakonid') and not seen[g] then seen[g] = 1 n = n + 1 byname[nm] = (byname[nm] or 0) + 1 "
                   "if UnitAffectingCombat('target') then comb[nm] = (comb[nm] or 0) + 1 end end end end "
                   "local o = 'drake count %s: ' .. n .. ' live drakonids' for k, v in pairs(byname) do o = o .. '; ' .. k .. '=' .. v .. ' (in combat ' .. (comb[k] or 0) .. ')' end return o")


def card_victor_drake_probe():
    """Probe, no verdict of its own: how many drakonids of Victor's waves are alive 2, 4 and 6 min into the event, with nobody killing them (the rows
    and the C++ differ: the rows pile up to the 100-summon limit). The counts are the `drake count` lines of the Lua log; nothing is killed."""
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", 85785)
    a, c = victor_event_open()
    for m in (2, 4, 6):
        a += [Z.w(120 if m == 2 else 120 - 8), Z.lua(DRAKE_COUNT_LUA % ("%d min" % m), "a log-only count of the living drakonids at %d min" % m), Z.w(2)]
    a += [Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    fight = Z.Step("Fight", "The event runs six minutes with no kill; the living drakonids are counted at 2, 4 and 6 min", a, c)
    card("bwl-victor-drake-probe", "Victor-Nefarius", "Blackwing Lair: Victor Nefarius's drakonids alive at 2, 4 and 6 min (probe, no kills)",
         Z.finish(st, [fight]), 420,
         ["Probe for the rows vs C++ drakonid pile-up: the rows' drakonids stay in combat and reach Victor's 100-summon limit, the C++'s do not. Read the `drake count` Lua lines of both worlds; "
          "`TargetNearestEnemy` walks up to 90 targets (UnitGUID counts distinct ones where benilla has it; otherwise the count is an upper bound)."])


def card_victor_killcount(scaled):
    """VN-U1 / N-E2: the kills that end the waves and call Nefarian (C++ `MAX_DRAKE_KILLED` 42, Nefarian at 40; every summoned add that dies counts:
    boss_victor_nefarius.cpp:293-320, :385, :432). SCALED (lab knob Victor.KillCount 5 on w2, the rows twin re-pointing the four count users on w1):
    Nefarian appears at the 3rd kill, not before. RETAIL (knob unset, twin undone): five kills and no Nefarian: the proof of the restore."""
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", 85785)
    a, c = victor_event_open()
    a += [Z.say(".god on", "FALLBACK, a lab aid: the drakonids cannot kill One while the card kills them"), Z.w(1)]
    if scaled:
        # `k3` stands BEFORE the third kill: Nefarian comes within a tenth of a second of it, sooner than an `until` that saw the kill can set its mark
        a += [Z.lua(drakonid_killer_lua_counted(), "the kill helper: select a living drakonid, `.damage 99999` it, count it once it is dead"), Z.w(1),
              Z.until("return trtk(2)", 1, 60, mk="k2", c="kills 1 and 2"),
              Z.w(1), Z.lua("return 'kills=' .. tostring(TRTK)"), Z.w(4), Z.mark("k3"),
              Z.until("return trtk(3)", 1, 60, mk="k3d", c="kill 3: Nefarian is called"),
              Z.w(1), Z.lua("return 'kills=' .. tostring(TRTK)"),
              Z.until("return trtk(5)", 1, 60, mk="k5", c="kills 4 and 5: the waves go on until the fifth"),
              Z.w(1), Z.lua("return 'kills=' .. tostring(TRTK)"), Z.w(26)]
        c += [Z.E("kills=2", "lua", after="k2", within=4, mn=1, premise=True, quote="Premise: two drakonids were killed; otherwise cannot judge"),
              Z.E("kills=3", "lua", after="k3d", within=4, mn=1, premise=True, quote="Premise: three drakonids were killed; otherwise cannot judge")]
    else:
        a += [
          Z.lua(drakonid_killer_lua(), "the kill helper: one living drakonid per call, `.damage 99999` on it, counted"), Z.w(1),
          Z.until("if (TRTK or 0) >= 3 then return true end trtk() return false", 1, 90, mk="k3",
                  c="kills 1..3 (every summoned add that dies counts for Victor)"),
          Z.w(1), Z.lua("return 'kills=' .. tostring(TRTK)"), Z.mark("k3x"), Z.w(8),
          Z.until("if (TRTK or 0) >= 5 then return true end trtk() return false", 1, 60, mk="k5",
                  c="kills 4 and 5 (adds spawned before the third kill are alive: the waves stop at the third)"),
          Z.w(1), Z.lua("return 'kills=' .. tostring(TRTK)"), Z.w(20)]
        c += [Z.E("kills=3", "lua", after="k3", within=4, mn=1, premise=True, quote="Premise: three drakonids were killed; otherwise cannot judge")]
    c += [Z.E("kills=5", "lua", after="k5", within=4, mn=1, premise=True, quote="Premise: five drakonids were killed; otherwise cannot judge")]
    if scaled:
        c += [Z.F("seen 11583", "wire", after="ev", before="k3", quote="VN-U1 Must not: Nefarian before the third kill (the scaled count; retail needs 40)"),
              Z.E("seen 11583", "wire", after="k3", within=25, mn=1,
                  quote="VN-U1: with the count 5 Nefarian is summoned at the third kill (count - 2: boss_victor_nefarius.cpp:432; rows condition 531446 in event 1016250); this also proves the scaled value live"),
              # UNVERIFIED (N-E2's precondition): whether a drakonid's death leaves the bones object 179804 the phase-3 constructs rise from; a probe
              Z.E("go+ 179804", "wire", after="k3", within=40, mn=1, quote="N-E2 precondition: the killed drakonids leave bones (object 179804) that Nefarian's phase 3 raises as constructs 14605"),
              Z.F("seen 1426", "wire", after="k5", within=25, quote="VN-U1: no new drakonid (14261-14265, a pair every 6-7 s until then) after the fifth kill: the waves stop at the count itself, not at the hand-off")]
        title = "Blackwing Lair: Victor Nefarius's kill count scaled to 5 (Nefarian called at the third kill)"
    else:
        c += [Z.F("seen 11583", "wire", after="ev", within=300, quote="VN-U1 restore: five kills do not call Nefarian when the count is back to 42 (the knob unset, the rows twin undone)")]
        title = "Blackwing Lair: Victor Nefarius's kill count restored (five kills call no Nefarian)"
    fight = Z.Step("Fight", "The event runs; One's helper kills drakonids; Nefarian appears at the third kill only when the count is scaled", a, c)
    card("bwl-victor-killcount" + ("" if scaled else "-retail"), "Victor-Nefarius", title, Z.finish(st, [fight]), 300,
         ["Layer 3: SHEET VN-U1 (the 42 / 40 kills) and N-E2's precondition. " + ("Needs the lab knob mod-blackwing-lair.Victor.KillCount = 5 on w2 and the rows twin 20261226130000 on w1." if scaled else "Runs with the knob unset and the twin's undo applied: the restore proof."),
          "UNVERIFIED: the drakonid names are the creature names of 14261-14265 and 14302 as the client shows them; `seen 11583` is the wire's first sighting line of the summoned Nefarian (his flight is visible)."])
    if scaled:
        CARDS[-1].conf = ["mod-blackwing-lair.Victor.KillCount=5"]


SCEPTER_TEXTS = [("I wonder, heroes", "first taunt (-1469038)"), ("A chip in the shard", "taunt 1 (-1469040)"), ("Would it not be glorious", "taunt 2 (-1469041)"),
                 ("Not even my father", "taunt 3 (-1469042)"), ("the protective layer is nearly gone", "taunt 4 (-1469043)")]


def card_victor_scepter(scaled):
    """VN-U2: the Scepter run clock: a taunt 25 min after the start, then every 50 min, the fail 25 min after the last taunt (C++ 5 h run, six slots, the
    sixth silent; rows generic 4690224 step 3, 4690223 steps 0 and 1). SCALED x0.01 (the knob Victor.ScepterScale on w2, twin 20261226140000 on w1):
    first taunt +15 s, then every 30 s (+45, +75, +105, +135), the silent slot at +165, the fail at +180. RETAIL: the start yell and no taunt in the
    first 150 s (the 25 min itself is proven by the old b292c5 card on C++)."""
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", 85785)
    S0 = "Looking for this"
    PROBE = ("local g = GetGossipAvailableQuests() return 'qp gossip=' .. tostring(GossipFrame:IsVisible()) .. ' quest=' .. tostring(QuestFrame:IsVisible())"
             " .. ' greet=' .. tostring(QuestFrameGreetingPanel:IsVisible()) .. ' detail=' .. tostring(QuestFrameDetailPanel:IsVisible())"
             " .. ' nq=' .. tostring(table.getn({GetGossipAvailableQuests()}) / 2) .. ' no=' .. tostring(table.getn({GetGossipOptions()})) .. ' q1=' .. tostring(g)"
             " .. ' text=' .. tostring((GetGossipText())) .. ' tgt=' .. tostring((UnitName('target')))")
    a = [Z.say(".quest remove 8730 One", "FALLBACK: One has no 8730 row from an earlier run (an accepted or logged quest is not offered again, a28's recipe of Krok 2)"), Z.w(2),
         Z.say(".go xyz -7516.5 -1007.2 409 469", "parked in GM mode, out of the areatrigger (the old Krok 5.5)"), Z.w(3),
         Z.say(".gm off"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.mark("i5"), Z.say(".go xyz -7529 -1007 409 469", "onto areatrigger 3626: Vaelastrasz offers the quest after ~26 s"), Z.w(3),
         Z.say(".go creature 84512", "beside Vaelastrasz (the recipe of bwl-vaelastrasz-intro: the trigger, 3 s, the hop, 28 s)"), Z.w(28),
         Z.lua("TargetByName('Vaelastrasz the Corrupt', true) return 'v asked'", "FALLBACK: the click works on a selected Vaelastrasz as in bwl-vaelastrasz-intro"), Z.w(1),
         Z.mark("q5"), Z.A({"click": 84512})]
    for k in range(6):
        a += [Z.lua(PROBE, "probe: what the client has after the click (every 2 s)"), Z.w(2)]
    a += [Z.until("if QuestFrameDetailPanel:IsVisible() then return true end if GossipFrame:IsVisible() and table.getn({GetGossipAvailableQuests()}) > 0 then SelectGossipAvailableQuest(1) elseif QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) end return false", 1, 12,
                    c="the quest detail frame opens (the select is repeated each second until it shows)"),
          Z.mark("st"), Z.lua("if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'q accepted ' .. tostring((GetTitleText())) end return 'q no detail'"), Z.w(3),
          Z.lua("CloseGossip() CloseQuest() return 'q closed'"), Z.w(1),
         Z.mark("vv"), Z.say(".go creature 85785", "beside Victor: his watcher starts the run (the old card: the run starts at the accept)"), Z.w(6),
         Z.say(".gm on"), Z.w(2)]
    tail = 190 if scaled else 150
    for k in range(tail // 10):
        a += [Z.w(10)]
    c = [Z.E(" nq=1 ", "lua", after="q5", within=20, mn=1, premise=True, quote="after the click Vaelastrasz's gossip offers one quest (8730 needs 8555 rewarded, the Setup's quests_rewarded); nq=0 means the prerequisite is missing"),
         Z.E("q accepted", "lua", after="q5", within=40, mn=1, premise=True, quote="Premise: quest 8730 was accepted from Vaelastrasz; otherwise cannot judge"),
         Z.E(S0, "chat", after="q5", within=45, mn=1, mx=1, premise=True, quote="the run starts: Victor's start yell (-1469031) after the accept")]
    if scaled:
        # run clock: the knob/twin scaled the three timers x0.01 (the start yell is the zero)
        for i, (t, lab) in enumerate(SCEPTER_TEXTS):
            lo = 15 + 30 * i
            c.append(Z.E(t, "chat", anchor=S0, anchor_log="chat", plus=lo - 2, within=5, mn=1, mx=1,
                         quote="VN-U2: the %s at +%d s from the start yell (15 s, then every 30 s: the 25 min / 50 min scaled x0.01)" % (lab, lo)))
        c.append(Z.E("laughter echoes through the halls", "chat", anchor=S0, anchor_log="chat", plus=13, within=5, mn=1, mx=1,
                     quote="VN-U2: the first taunt comes with Victor's laughter (-1469039)"))
        c.append(Z.E("The scepter shard is no more", "chat", anchor=S0, anchor_log="chat", plus=178, within=6, mn=1, mx=1,
                     quote="VN-U2: the run fails 15 s after the last (silent) slot, +180 s (the 25 min fail after the last taunt, scaled)"))
        c.append(Z.E("laughter can once more be heard", "chat", anchor=S0, anchor_log="chat", plus=178, within=6, mn=1, mx=1,
                     quote="VN-U2: the fail comes with Victor's laughter (-1469044)"))
        c.append(Z.F("I wonder, heroes", "chat", anchor=S0, anchor_log="chat", plus=3, within=10,
                     quote="VN-U2 Must not: a taunt before 13 s (the first taunt is the scaled 25 min)"))
        c.append(Z.F("The scepter shard is no more", "chat", anchor=S0, anchor_log="chat", plus=3, within=170,
                     quote="VN-U2 Must not: the fail before the sixth slot's 15 s (the silent slot, index 5, says nothing)"))
        title = "Blackwing Lair: the Scepter run clock scaled (taunts every 30 s from 15 s, the fail at 180 s)"
    else:
        c.append(Z.F("I wonder, heroes", "chat", anchor=S0, anchor_log="chat", plus=3, within=140,
                     quote="VN-U2 restore: with the knob unset and the twin undone the first taunt is not at the scaled 15 s (retail 25 min)"))
        title = "Blackwing Lair: the Scepter run clock restored (no taunt in the first 140 s)"
    fight = Z.Step("Run", "Vaelastrasz's quest starts the Scepter run; Victor's taunts and the fail follow the clock", a, c)
    card("bwl-victor-scepter" + ("" if scaled else "-retail"), "Victor-Nefarius", title, Z.finish(st, [fight]), 330,
         ["Layer 3: SHEET VN-U2. " + ("Needs Victor.ScepterScale = 0.01 on w2 and the rows twin 20261226140000 on w1." if scaled else "Runs with the knob unset and the twin undone."),
          "UNVERIFIED: the quest recipe is the old b292c5 Krok 5.5's (a fresh instance with Razorgore DONE by the lab command is not what that card had); the text fragments are from the module's script texts."])
    CARDS[-1].setup_extra = {"quests_rewarded": [8555]}  # 8730 needs 8555 rewarded (PrevQuestId); without it Vaelastrasz offers no quest (r800/r810: nq=0)


def card_nefarian_phase3():
    """N-M7: Nefarian under 20 % health: the yell and the bones (boss_nefarian.cpp:415-427; rows 1158304 / script 4690100). A gate on health, so the card sets his health to
    100000 with `.modify hp` and takes it to 21 % (nothing) and then to 19 % (the yell once)."""
    st = setup("Setup: a new instance, Razorgore done", RAZ, RAZ_G)
    a = [Z.say(NEF_SPOT, "FALLBACK, setup: One (GM) at the Nefarian spot of the old cards"), Z.w(4),
         Z.say(".npc summon %d" % NEF_E, "FALLBACK, setup: a Nefarian beside One (a temporary unit, nothing permanent)"), Z.w(4)]
    a += [Z.mark("pw"), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.say(".damage 1", "FALLBACK, the pull: One's first damage"),
          Z.wait_for("wire", Z.att(NEF_E), 30, after="pw", mk="a", c="his attack start on One"), Z.pick(NEF, every=0.5, mx=16), Z.w(10),
          Z.mark("e0"), Z.say(".modify hp 100000", "his health and maximum 100000: percentages are easy to set"), Z.w(1),
          Z.say(".damage 79000", "to 21 %: above the gate"), Z.w(6),
          Z.mark("e1"), Z.say(".damage 2000", "to about 19 %: below the gate"), Z.w(6), Z.mark("e2"), Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    c = [Z.prem_att(NEF_E),
         Z.F("Rise my minions", "chat", after="e0", before="e1", quote="no raising yell while he is at 21 % (the gate is below 20 %, :415)"),
         Z.E("Rise my minions", "chat", after="e1", within=8, mn=1, mx=1, quote="N-M7 the yell `Impossible! Rise my minions!` once when he is below 20 % (:415-427; rows script 4690100 step 0)")]
    fight = Z.Step("Fight", "Nefarian at 100000 health: 21 % no yell, 19 % the bones' yell", a, c)
    card("bwl-nefarian-phase3", "Nefarian", "Blackwing Lair: Nefarian below 20 % health (the raising yell)",
         Z.finish(st, [fight]), 150,
         ["Layer 3: SHEET N-M7. The bone constructs themselves need the drakonid bones (GO 179804) of a drake event, so they are not judged here (N-E2).",
          "A `.npc summon` Nefarian: nothing permanent is left behind."])


def card_razorgore_eggs():
    """Razorgore's own test: the egg path (his timers run only once he is free of possession). The steps are the proven b292c1 steps
    (`_ported/razorgore-eggs.src.toml`, the old flat card's source, kept here so the old card can be retired); comments of the source are not carried."""
    import tomllib
    src = tomllib.load(open(os.path.join(HERE, "_ported", "razorgore-eggs.src.toml"), "rb"))
    steps = []
    for s in src["step"]:
        for ck in s.get("checks", []):
            if ck.get("after") and "within" not in ck and "before" not in ck and ("expect" in ck or "forbid" in ck):
                ck["within"] = 600  # the window ran to the step's end anyway: now said (the lint wants a bound)
        st = Z.Step(s["name"], s["card_text"], [(d, None) for d in s["actions"]], list(s.get("checks", [])), bool(s.get("control")))
        steps.append(st)
    cc = C("bwl-razorgore-eggs", "Razorgore", "Blackwing Lair: Razorgore the Untamed on the egg path (his timers, the add waves, the 30 eggs, the room)",
           steps, 700, ["Razorgore's own test: the egg run is legitimate here (his timers run only once he is free of possession; `.lab instance done 0` leaves no Razorgore). "
                        "Ported unchanged from b292c1 (D1-D8, D40): SHEET R-M1..R-M6.",
                        "The old card's pass lines are kept as they were proven; a later pass trims what layer 1 now proves (the retry of a refused cast)."])
    cc.setup_extra = src.get("setup")
    cc.own_setup = True
    CARDS.append(cc)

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
    """The card's `[needs]` table: what the parallel runner reads to schedule it beside other cards."""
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
    conf = list(getattr(c, "conf", []) or [])
    if conf:
        out.append("conf = [%s]" % ", ".join(Z.jstr(v) for v in conf))
    if map_id is not None:
        out.append("map = %d" % map_id)
    out.append("instanced = %s" % ("true" if instanced else "false"))
    out.append("module = %s" % Z.jstr(module))
    out.append("exclusive_world = %s" % ("true" if exclusive else "false"))
    out.append("knobs = [%s]" % ", ".join(Z.jstr(k) for k in knobs))
    out.append("needs_two_bot = %s" % ("true" if two else "false"))
    out.append("reload = %s" % ("true" if reload else "false"))
    out.append("")
    return out


def render(c):
    L = ["# GENERATED by test-cases/BlackwingLair/bwl_cards.py -- edit the script and run it again, never this file.",
         "# Spec: test-cases/BlackwingLair/SHEET.md (the rows cited in the quotes). C++ run: w2. Rows run: w1.",
         "# TC release: %s" % RELEASE, "# Lead faction: %s: Blackwing Lair is neutral raid content, %s leads." % (c.lead, c.lead)]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    if getattr(c, "god_off", None):
        L += ["", "god_off_reason = %s" % Z.jstr(c.god_off)]
    if c.raid:
        L.append("companion = [%s]   # the bots of the party, brought in by the Party step of the card"
                 % ", ".join("{ name = %s, role = %s }" % (Z.jstr(n), Z.jstr(Z.COMPANION_ROLES.get(n, "dps"))) for n in c.companion))
    L += ["", "timeout = %d" % c.timeout, 'trash = "keep"', "trash_why = %s" % Z.jstr(TRASH), "setup_reason = %s" % Z.jstr(
        "the Setup is the raid entry every card needs (unbind 469, the hop into a fresh instance in Razorgore's room, `.lab instance done 0`, the W2 read of the AI class) and kills nothing"),
        "", "[card]", "id = %s" % Z.jstr(c.cid), "title = %s" % Z.jstr(c.title), 'family = "bwl"', "generated_by = %s" % Z.jstr(GENERATED_BY),
        'suites = ["BlackwingLair"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = [", '  "modules/mod-blackwing-lair/",', "]",
        "dungeon = %s" % Z.jstr(DISPLAY), "depends = [", '  "core:modules/mod-blackwing-lair/",', '  "rows:Blackwing Lair",', "]", "",
        "[preconditions]", "lab = false", "", "[env]", "party = %s" % Z.tv([c.lead] + list(c.companion)),
        "group = %s" % ("true" if c.companion else "false"), ""]
    L += needs_lines(c, 469, True, "mod-blackwing-lair")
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


# ---------------------------------------------------------------- the ported old-card proofs (a28/a28r/ar04/b292c5p), both worlds
def raw(cid, text, who, **kw):
    """a raw check dict (the old cards' form) with an English quote"""
    return dict(kw, quote=who + ": " + text)


def vael_to_gossip():
    """parked in GM mode, onto areatrigger 3626 (the intro), back to Vaelastrasz; his gossip exists 26 s after the trigger"""
    return [Z.say(".go xyz -7516.5 -1007.2 409 469", "parked in GM mode, 12.6 yd out of the areatrigger"), Z.w(3),
            Z.say(".gm off", "One is a player: the trigger needs one, and the gossip click needs a selectable unit"),
            Z.say(".go xyz -7529 -1007 409 469", "onto areatrigger 3626: the intro starts"), Z.w(3),
            Z.say(".go creature %d" % VAEL_G, "back to Vaelastrasz"), Z.w(28),
            Z.lua("TargetByName('%s', true) return 'v asked'" % VAEL), Z.w(1)]


def vael_gossip_pages():
    return [Z.mark("v0"), Z.A({"click": VAEL_G}),
            Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
            Z.lua("local t = GetGossipOptions() local x = GetGossipText() SelectGossipOption(1) return 'v1 opts=' .. tostring(t) .. ' text=' .. tostring(x)"),
            Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'no!!!') ~= nil", 1, 10),
            Z.lua("local t = GetGossipOptions() local x = GetGossipText() return 'v2 opts=' .. tostring(t) .. ' text=' .. tostring(x)"),
            Z.mark("sp"), Z.lua("SelectGossipOption(1) return 'v2 picked'")]


def card_vaelastrasz_gossip():
    """V-M7 gossip pages and the speech chain, V-U3 the red at 36 s and the 15 % yell, V-M9 the doors on aggro and on death (ported from ar04 Krok 4 and a28r Krok 2)."""
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G)
    a = vael_to_gossip() + vael_gossip_pages() + [Z.w(36), Z.FACE, Z.w(47),
         Z.lua("TargetByName('%s', true) return 'v4 asked'" % VAEL), Z.w(1),
         Z.mark("hl"), Z.say(".modify hp 400000 4324100", "FALLBACK, a lab aid: his health to 15 %"), Z.w(4),
         Z.mark("k4"), Z.say(".die"), Z.w(6)]
    c = [raw(0, "first option `I cannot, Vaelastrasz! Surely something can be done to heal you!`", "V-M7", expect="v1 opts=I cannot, Vaelastrasz", log="lua", after="v0", within=15, min=1),
         raw(0, "first page text `I... I have failed, ...` (7156)", "V-M7", expect="text=I... I have failed", log="lua", after="v0", within=15, min=1),
         raw(0, "second option `Vaelastrasz, no!!!`", "V-M7", expect="v2 opts=Vaelastrasz, no!!!", log="lua", after="v0", within=25, min=1),
         raw(0, "second page text `I perform one final service...` (7256)", "V-M7", expect="text=I perform one final service", log="lua", after="v0", within=25, min=1),
         raw(0, "`Too late, friends!...` at once", "V-M7", expect="Too late, friends", log="chat", after="sp", within=4, min=1, max=1),
         raw(0, "`I beg you, mortals - FLEE!...` after 10 s (line 2, once)", "V-M7", expect="I beg you, mortals", log="chat", after="sp+8", within=5, min=1, max=1),
         raw(0, "`FLAME! DEATH! DESTRUCTION!...` after 26 s (line 3, once)", "V-M7", expect="FLAME! DEATH! DESTRUCTION!", log="chat", after="sp+24", within=5, min=1, max=1),
         raw(0, "Essence of the Red 23513 at 36 s", "V-U3", expect="Essence of the Red", log="combat", after="sp+34", within=6, min=1),
         raw(0, "no attack before the speech is over", "V-U3", forbid="attack start by 13020 on", log="wire", after="sp", before="sp+33"),   # not log=combat: it has no line in the quiet window, so the judge cannot say "absent" (r556)
         raw(0, "the aggro shuts the door behind One (slot 1 IN_PROGRESS)", "V-M9", expect="go~ 176965 state 0 -> 1", log="wire", after="sp+33", within=8, min=1),
         raw(0, "below 15 % `Nefarius' hate has made me stronger than ever before!...` once", "V-M9", expect="Nefarius' hate has made me stronger", log="chat", after="hl", within=5, min=1, max=1),
         raw(0, "Vaelastrasz dies", "V-M9", expect="Vaelastrasz the Corrupt dies", log="combat", after="k4", within=6, min=1),
         raw(0, "his own door opens (slot 1 DONE)", "V-M9", expect="go~ 179364 state 1 -> 0", any=["go+ 179364 state 0"], log="wire", after="k4", within=8, min=1),
         raw(0, "Razorgore's door opens again", "V-M9", expect="go~ 176965 state 1 -> 0", log="wire", after="k4", within=8, min=1),
         dict(forbid_err=True, log="console", after="sp", quote="Must not: an error in the console")]
    fight = Z.Step("Gossip, speech, fight", "the gossip pages and their texts, the speech chain, the red at 36 s, the 15 % yell, the death doors", a, c)
    card("bwl-vaelastrasz-gossip", "Vaelastrasz", "Blackwing Lair: Vaelastrasz's gossip, speech, Essence of the Red, 15 % yell and doors",
         Z.finish(st, [fight]), 200,
         ["Layer 3: SHEET V-M7, V-U3, V-M9, ported from ar04 Krok 4 and a28r Krok 2 after the lab Setup. His gossip is reached through the areatrigger intro (26 s).",
          "The 15 % point is set with `.modify hp 400000 4324100` (a lab aid, as the old card). The wipe is bwl-vaelastrasz-wipe, the technicians bwl-vaelastrasz-technicians."])


def card_vaelastrasz_wipe():
    """V-M8: a wipe sends Vaelastrasz home, hostile, at 30 % health, attackable again (a28r Krok 3). The player leaves the room while the fight runs."""
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G)
    a = vael_to_gossip() + vael_gossip_pages() + [
         Z.wait_for("wire", Z.att(VAEL_E), 60, after="sp", mk="a", c="the speech ends in his attack on One"), Z.w(2),
         Z.mark("w3"), Z.say(".gm on", "FALLBACK: a GM is no one's enemy, so the fight ends with nobody in combat"),
         Z.w(1), Z.say(".go creature %d" % RAZ_G, "away to Razorgore's room: Vaelastrasz evades"), Z.w(25),
         Z.say(".go creature %d" % VAEL_G), Z.w(4),
         Z.lua("TargetByName('%s', true) return 'v3 asked'" % VAEL), Z.w(2),
         Z.lua("local m = UnitHealthMax('target') or 0 return 'v3 hp=' .. (m > 0 and math.floor(UnitHealth('target') * 100 / m + 0.5) or -1) .. ' '"),
         Z.say(".gm off"), Z.w(1),
         Z.lua("return 'v3 attack=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' enemy=' .. (UnitIsEnemy('player', 'target') and 'yes' or 'no')"),
         Z.say(".gm on"), Z.w(1)]
    c = [raw(0, "the fight started: he attacks One", "V-M8", expect=Z.att(VAEL_E), log="wire", after="sp", within=60, min=1, premise=True) if False else
         dict(expect=Z.att(VAEL_E), log="wire", after="sp", within=60, min=1, premise=True, quote="Premise: he attacked One after the speech; otherwise cannot judge"),
         raw(0, "home at 30 % health", "V-M8", expect="v3 hp=30 ", any=["v3 hp=29 ", "v3 hp=31 "], log="lua", after="w3", within=45, min=1),
         raw(0, "hostile (not the friendly gossip form)", "V-M8", expect="enemy=yes", log="lua", after="w3", within=45, min=1),
         raw(0, "attackable again after `.gm off`", "V-M8", expect="v3 attack=yes", log="lua", after="w3", within=45, min=1),
         dict(forbid_err=True, log="console", after="w3", quote="Must not: an error in the console")]
    fight = Z.Step("Wipe", "the fight runs, the player leaves, Vaelastrasz is back home hostile at 30 %", a, c)
    card("bwl-vaelastrasz-wipe", "Vaelastrasz", "Blackwing Lair: Vaelastrasz after a wipe (home, hostile, 30 % health, attackable)",
         Z.finish(st, [fight]), 200, ["Layer 3: SHEET V-M8, ported from a28r Krok 3 after the lab Setup."])


def card_vaelastrasz_technicians():
    """T-E2: after Razorgore DONE the technicians of Vaelastrasz's room are attackable (flag 0x2 off); T-M2: a technician casts Bottle of Poison and Bomb (a28r Krok 0 and 5)."""
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G)
    a = [Z.say(".go xyz -7495 -1022 409 469", "beside a technician of Vaelastrasz's room"), Z.w(3),
         Z.lua("TargetByName('Blackwing Technician', true) return 'b0 tech=' .. tostring((UnitName('target')))"), Z.w(2),
         Z.mark("t0"), Z.say(".npc info"), Z.w(2),
         Z.say(".go xyz -7457.5 -862.5 465.1 469", "to the technicians' own room"), Z.w(3),
         Z.mark("t5"), Z.say(".gm off", "One is a player: they attack"), Z.w(20), Z.say(".gm on"), Z.w(1)]
    c = [raw(0, "a technician of Vaelastrasz's room is selected", "T-E2", expect="b0 tech=Blackwing Technician", log="lua", after="t0", within=12, min=1, premise=True) if False else
         dict(expect="b0 tech=Blackwing Technician", log="lua", after="Setup", within=300, min=1, premise=True, quote="Premise: a technician of Vaelastrasz's room is selected; otherwise cannot judge") if False else
         dict(expect="Unit Flags:", log="chat", after="t0", within=3, min=1, premise=True, quote="Premise: `.npc info` answered; otherwise cannot judge"),
         raw(0, "no spawning flag 0x2 on the technician after Razorgore is DONE (instance_blackwing_lair.cpp:661-666, rows generic 4690037)", "T-E2", forbid="Unit Flags: 2.", log="chat", after="t0", before="t5"),
         raw(0, "Bottle of Poison: first after 2 s, then every 3.5-6 s", "T-M2", expect="Bottle of Poison", log="combat", after="t5", within=22, min=1),
         raw(0, "Bomb on a victim between the bottles", "T-M2", expect="Bomb", log="combat", after="t5", within=22, min=1),
         dict(forbid_err=True, log="console", after="t0", quote="Must not: an error in the console")]
    fight = Z.Step("Technicians", "a technician is attackable and, once One is a player, throws Bottle of Poison and Bomb", a, c)
    card("bwl-vaelastrasz-technicians", "Vaelastrasz", "Blackwing Lair: the technicians (attackable after Razorgore, Bottle of Poison, Bomb)",
         Z.finish(st, [fight]), 120, ["Layer 3: SHEET T-E2, T-M2, ported from a28r Krok 0 and 5 after the lab Setup."])


def card_vaelastrasz_adrenaline():
    """V-U1: Burning Adrenaline 23620 on a mana user (15000, random pick; boss_vaelastrasz.cpp:358-378).
    One (no mana) is the tank; the bots Mago and Kleri carry mana and fight, so the caster timer fires several times in ~100 s."""
    names = ["Mago", "Kleri"]
    st = setup("Setup: a new instance, Razorgore done, Vaelastrasz selected", VAEL, VAEL_G,
               pre_out=raid_setup_pre(names))
    party = raid_party(names)
    hook = threat_hook()
    j = [Z.lua(RAID_LUA, "the raid helpers: the unit by name"), Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    j += raid_join(names, Z.COMPANION_ROLES, hold=False, passive=False)
    j += [Z.mark("bm"),
          Z.lua("local function pt(n) local u = trtunit(n) if not u then return -1 end return UnitPowerType(u) end "
                "local m, k = pt('Mago'), pt('Kleri') local o = UnitPowerType('player') "
                "return 'botmana ok=' .. ((m == 0 and k == 0 and o ~= 0) and 'yes' or 'no') .. ' mago=' .. m .. ' kleri=' .. k .. ' one=' .. o",
                "the power types by raid name: Mago and Kleri mana, One not"), Z.w(1)]
    jc = raid_premises(names) + [
        Z.E("botmana ok=yes", "lua", after="bm", within=6, mn=1, premise=True,
            quote="Mago and Kleri are mana users (UnitPowerType 0) and One is not; otherwise the caster timer's pick cannot be judged")]
    join = Z.Step("Join", "Mago and Kleri join the raid at Vaelastrasz's spot, not held and not passive; the mana premise", j, jc)
    a = vael_to_gossip() + vael_gossip_pages() + [
         Z.wait_for("wire", Z.att(VAEL_E), 60, after="sp", mk="a", c="the speech ends in his attack"),
         # UNVERIFIED: whether a bot's triggered self-cast writes a `spell 23620 by player-` wire line: the first run is the probe.
         # UNVERIFIED: whether the bots stay on his threat list after `.bot attack`: the first run is the probe.
         Z.say(".bot attack Mago", "the player's own bot command: Mago attacks One's target (he must be on the list)"), Z.w(0.5),
         Z.say(".bot attack Kleri", "the player's own bot command: Kleri attacks One's target (he must be on the list)"), Z.w(0.5),
         Z.w(100), Z.mark("e")]
    c = [Z.E(Z.att(VAEL_E), "wire", after="sp", within=45, mn=1, premise=True,
             quote="he attacked after the speech; otherwise the fight's window cannot be judged"),
         Z.E("spell 23620 by player-", "wire", after="a", before="e", mn=2,
             quote="V-U1: the 15 s caster timer makes a random living mana user without the aura cast Burning Adrenaline on himself "
                   "(pPlayer->CastSpell(pPlayer, 23620), boss_vaelastrasz.cpp:358-378); at least two such self-casts in the ~100 s "
                   "fight (the tank's 45 s self-cast has the same player- caster form)"),
         Z.E("spell 23620 by player-", "wire", after="a", before="e", per_unit=True, mn=1,
             quote="V-U1: the pick is random over the two mana users, so two distinct victims are likely but not certain in ~100 s (the "
                   "15 s timer rests while both carry the aura): at least one distinct unit is judged")]
    fight = Z.Step("Fight", "the gossip pages and the speech; he attacks; Mago and Kleri fight ~100 s while the caster timer burns a mana user",
                   a, c)
    card("bwl-vaelastrasz-adrenaline", "Vaelastrasz", "Blackwing Lair: Burning Adrenaline on a mana user (the 15 s caster timer, a bot's self-cast)",
         Z.finish(st, [party, hook, join, fight, raid_end(names)]), 400,
         ["Layer 3: SHEET V-U1. In boss_vaelastrasz.cpp:358-378 every 15 s a random living mana user without the aura casts 23620 on "
          "himself; the 45 s tank timer (V-M5) makes the victim do the same.",
          "Mago and Kleri carry mana; One does not. UNVERIFIED: whether a bot's triggered self-cast writes a `spell 23620 by player-` wire "
          "line (the first run is the probe); whether the bots stay on his threat list."],
         companion=names)
    CARDS[-1].raid = True


def card_victor_gossip():
    """VN-M9 gossip texts and the speech, VN-M10 the opening state (faction 103, no gossip flag, root, 10000 threat, the blinks), VN-M11 the wipe back to gossip,
    VN-M12 Victor in UBRS not selectable (b292c5p Krok 5.1, 5.3, 5.4; the root, threat and faction need the hook step's `.list` captures)."""
    import tomllib
    src = tomllib.load(open(os.path.join(HERE, "_ported", "vaelastrasz-intro.src.toml"), "rb"))
    hook = src["step"][0]
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", 85785)
    hooks = Z.Step(hook["name"], hook["card_text"], [(d, None) for d in hook["actions"]], [], True)
    BAR = "aura+ 10162 22663"
    a = [Z.say(".go creature 85785", "One beside Victor, a GM"), Z.w(3),
         Z.mark("d6"), Z.say(".lab instance done 6", "FALLBACK, a lab aid: Chromaggus (slot 6) is DONE, as Victor's gossip needs"), Z.w(4),
         Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
         Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.lua("TargetUnit('player') return 'k5 sel One'"), Z.w(1), Z.say(".gps", "FALLBACK, a GM read: One's own position before the blink"), Z.w(1),
         Z.lua("TRTP1X = TRTX TRTP1Y = TRTY return 'k5 p1 ' .. tostring(TRTP1X)"),
         Z.mark("n1"), Z.A({"click": 85785}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("local t = GetGossipOptions() local x = GetGossipText() SelectGossipOption(1) return 'k5 g1 opts=' .. tostring(t) .. ' text=' .. tostring(x)"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'riddles') ~= nil", 1, 10),
         Z.lua("local t = GetGossipOptions() local x = GetGossipText() SelectGossipOption(1) return 'k5 g2 opts=' .. tostring(t) .. ' text=' .. tostring(x)"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Please do') ~= nil", 1, 10),
         Z.lua("local t = GetGossipOptions() local x = GetGossipText() return 'k5 g3 opts=' .. tostring(t) .. ' text=' .. tostring(x)"),
         Z.mark("ev"), Z.lua("SelectGossipOption(1) return 'k5 g3 picked'"),
         Z.w(14), Z.lua("TRTV = {} return 'k5 threat reset'"), Z.say(".list threat"), Z.w(2),
         Z.lua("local a = TRTV.One if a and a >= 9999 and a <= 10600 then return 'k5 threat ok One=' .. a end return 'k5 threat bad One=' .. tostring(a)"),
         Z.say(".npc info"), Z.w(3),
         Z.lua("TRTID = {} return 'k5 auras reset'"), Z.mark("ra"), Z.say(".list auras"), Z.w(2),
         Z.lua("if not TRTID[22663] then return 'k5 auras unread' end if TRTID[17507] then return 'k5 root on ' .. TRTID[17507] end return 'k5 root missing'"), Z.w(2),
         Z.mark("bk"), Z.say(".gps", "FALLBACK, a GM read: Victor's position after the blink (he is selected)"), Z.w(1),
         Z.lua("local function ne(px, py) if not px or not TRTX then return false end local dx = TRTX - px local dy = TRTY - py return dx > -0.7 and dx < 8.7 and dy > -0.7 and dy < 8.7 end if ne(TRTP1X, TRTP1Y) then return 'k5 blink NE of One dx=' .. string.format('%.1f', TRTX - TRTP1X) .. ' dy=' .. string.format('%.1f', TRTY - TRTP1Y) end return 'k5 blink not NE of One'")]
    c = [dict(expect="k5 g1 opts=I've made no mistakes. text=Do you expect me to cower", log="lua", after="n1", within=15, min=1, quote="VN-M9: first page, option `I've made no mistakes.` (boss_victor_nefarius.cpp:646)"),
         dict(expect="k5 g2 opts=You have lost your mind. You speak in riddles. text=In your rush to glory", log="lua", after="n1", within=25, min=1, quote="VN-M9: second page `You have lost your mind...` (:658)"),
         dict(expect="k5 g3 opts=Please do. text=It's simple really", log="lua", after="n1", within=35, min=1, quote="VN-M9: third page `Please do.` (:663)"),
         dict(expect="In this world where time is your enemy", log="chat", after="ev", within=4, min=1, max=1, quote="VN-M9: after 1 s the first line (SAY_GAMESBEGIN_1, :330), once"),
         dict(expect="Let the games begin!", log="chat", after="ev+6", within=5, min=1, max=1, quote="VN-M9: 7 s later the second line (SAY_GAMESBEGIN_2, :335), once"),
         dict(expect=BAR, log="wire", after="ev+9", within=6, min=1, max=1, quote="VN-M1: 4 s later Nefarian's Barrier 22663 (:342), once"),
         dict(expect="Faction Template: 103.", log="chat", after="ev+14", within=8, min=1, quote="VN-M10: after 12 s the faction is 103, the black dragons (:343)"),
         dict(expect="npcFlags: 0.", log="chat", after="ev+14", within=8, min=1, quote="VN-M10: after the start no gossip flag (:670)"),
         dict(expect="k5 threat ok", log="lua", after="ev+14", within=5, min=1, quote="VN-M10: Victor holds 10000 threat on One (AddThreat 10000.0f on every living player of the map, :344-347)"),
         dict(forbid="k5 auras unread", log="lua", after="ra", quote="Premise: Victor's `.list auras` was read (the barrier 22663 is in it); otherwise cannot judge"),
         dict(expect="k5 root on", log="lua", after="ra", within=8, min=1, quote="VN-M10: Victor is rooted, Root 17507 (:349, a hidden passive aura: `.list auras` shows it)"),
         dict(expect="spell 24180 by 10162", log="wire", after="ev+12", within=6, min=2, max=2, quote="VN-M10: the first blink is two visual 24180 casts, before and after the jump (:508-509, :519); the jump's geometry stays with the old b292c5p"),
         dict(expect="k5 blink NE of One", log="lua", after="bk", within=5, min=1, quote="VN-M10: after the blink Victor stands 0..8 yd +x and +y of his target, One (NearTeleportTo x + urand(0,8), y + urand(0,8), :518)"),
         dict(forbid="k5 blink not NE", log="lua", after="bk", within=5, quote="VN-M10 Must not: Victor south or west of One after the blink"),
         dict(forbid_err=True, log="console", after="n1", quote="Must not: an error in the console")]
    s1 = Z.Step("Gossip and opening", "the three gossip pages with their texts, the two lines, the barrier, faction 103, no gossip flag, root, 10000 threat, the first blink", a, c)
    w = [Z.say(".go creature 85785"), Z.w(2), Z.lua("TargetByName('Lord Victor Nefarius', true) return 'w asked'"), Z.w(1),
         Z.mark("w0"), Z.say(".god off", "FALLBACK: One can die"), Z.w(1), Z.say(".die", "the last player dies: a wipe"), Z.w(2), Z.say(".gm on"), Z.w(55),
         Z.lua("TargetUnit('player') return 'w self'"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1), Z.say(".gm off"), Z.w(1), Z.say(".go creature 85785"), Z.w(4),
         Z.mark("w1k53"), Z.A({"click": 85785}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("local o = GetGossipOptions() CloseGossip() return 'k5 wipe gossip=' .. tostring(o)"), Z.w(1),
         Z.mark("w2k53"), Z.say(".npc info"), Z.w(3)]
    wc = [dict(expect="Mode GOD : [OFF]", log="chat", after="w0", within=10, min=1, premise=True, quote="Premise: `.god off` answered `Mode GOD : [OFF]`; otherwise One cannot die and there is no wipe"),
          dict(expect="aura- 10162 22663", log="wire", after="w0", within=55, min=1, quote="VN-M11: the evade removes the barrier 22663"),
          dict(expect="k5 wipe gossip=I've made no mistakes.", log="lua", after="w1k53", within=15, min=1, quote="VN-M11: Victor offers his gossip again after the reset (:196-197, :277)"),
          dict(expect="Faction Template: 35.", log="chat", after="w2k53", within=5, min=1, quote="VN-M11: the friendly faction 35 again (:194, :265)"),
          dict(expect="npcFlags: 1.", log="chat", after="w2k53", within=5, min=1, quote="VN-M11: the gossip flag is back (:197)"),
          dict(forbid="Faction Template: 103.", log="chat", after="w2k53", within=5, quote="Must not: Victor stays hostile after the wipe")]
    s2 = Z.Step("Wipe", "the last player dies: Victor evades, the barrier goes, the gossip, the faction 35 and the flag are back", w, wc)
    u = [Z.mark("u0"), Z.say(".go creature 41809", "to Victor in Upper Blackrock Spire (guid 41809)"), Z.w(5), Z.say(".go xyz 158.5 -448.5 122.1 229"), Z.w(3),
         Z.say(".gm off"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.lua("TargetUnit('player') return 'k5 ubrs sel One'"), Z.w(1),
         Z.lua("TargetByName('Lord Victor Nefarius', true) local n = UnitName('target') if n == 'Lord Victor Nefarius' then return 'k5 ubrs selectable' end return 'k5 ubrs not selectable (' .. tostring(n) .. ')'"),
         Z.w(1), Z.say(".gm on"), Z.w(1)]
    uc = [dict(expect="seen 10162 hp", log="wire", after="u0", within=8, min=1, premise=True, quote="Premise: Victor in UBRS is in view; otherwise cannot judge"),
          dict(expect="k5 ubrs not selectable", log="lua", after="u0", within=14, min=1, quote="VN-M12: Victor in Upper Blackrock Spire cannot be selected (NOT_SELECTABLE, :631-639)"),
          dict(forbid="k5 ubrs selectable", log="lua", after="u0", within=14, quote="Must not: Victor in UBRS can be selected")]
    s3 = Z.Step("UBRS", "Victor in Upper Blackrock Spire is not selectable", u, uc)
    card("bwl-victor-nefarius-gossip", "Victor-Nefarius", "Blackwing Lair: Victor Nefarius's gossip, opening state, wipe and the UBRS Victor",
         Z.finish(st, [hooks, s1, s2, s3]), 300,
         ["Layer 3: SHEET VN-M9..VN-M12, ported from b292c5p Krok 5.1, 5.3 and 5.4 after the lab Setup (Chromaggus DONE is written by `.lab instance done 6`).",
          "Not here, kept with b292c5p: the root's and threat's reading on a SECOND player (Two in a raid), Mind Control with the threat restore (VN-M6), the 25 min taunt (VN-U2)."])
    CARDS[-1].setup_extra = src.get("setup") or {"quests_rewarded": [8555]}
    CARDS[-1].god_off = "VN-M11: the wipe step lets the player die (the last player dying is what sends Victor home); god mode is back on right after the revive"


def card_victor_mind_control():
    """VN-M6: Shadow Command 22667 picks uniformly over the threat list from position 1 on, so the top is skipped; every living player
    got 10000 threat at the barrier, the card makes One the top and reads the charm on Two and Mago (three players: one excluded, two
    candidates). VN-M10's threat read on a second player is here too."""
    names = ["Two", "Mago"]
    st = setup("Setup: a new instance, Razorgore done, Victor selected", "Lord Victor Nefarius", 85785,
               pre_out=raid_setup_pre(names))
    party = raid_party(names)
    hook = threat_hook()
    j = [Z.lua(RAID_LUA, "the raid helpers: the unit by name, the print order and the charm read"),
         Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    j += raid_join(names, Z.COMPANION_ROLES, hold=True, root=17507, passive=True)
    join = Z.Step("Join", "Two and Mago join the raid at Victor's spot, hold, take no action and are rooted; the raid has three players",
                  j, raid_premises(names))
    BAR = "aura+ 10162 22663"
    a = [Z.mark("l6"), Z.say(".lab instance done 6", "FALLBACK, a lab aid: Chromaggus (slot 6) is DONE, as Victor's gossip needs"), Z.w(4),
         Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
         Z.say(".gm off", "One is a player: the gossip needs one"), Z.w(1), Z.say(".gm visible on"), Z.w(1),
         Z.mark("pw"), Z.A({"click": 85785}),
         Z.until("return GossipFrame:IsVisible() and GetGossipOptions() ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g1'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'riddles') ~= nil", 1, 10),
         Z.lua("SelectGossipOption(1) return 'g2'"),
         Z.until("local t = GetGossipOptions() return GossipFrame:IsVisible() and t ~= nil and string.find(t, 'Please do') ~= nil", 1, 10),
         Z.mark("ev"), Z.lua("SelectGossipOption(1) return 'g3'"), Z.w(14)]
    a += threat_read("t0", names) + [th_check("t0", names, lo=9999, hi=10600)]
    # No threat aid here: the port has no threat-only command and `.damage` pulls the unattackable Victor into combat, where he evades and
    # despawns (r607). The list stays tied at 10000; whoever the core prints first is the top, and that unit is the one the charm excludes.
    a += [Z.lua("TRTTOP = trtord[1] return 'top is ' .. tostring(TRTTOP)", "the top of the tied list, read from the first name printed")]
    # PROBE (the lab notes: no 22667, no attack start by 10162 in 9 runs; trace-469: Victor casts only 22663/17507 and then nothing for 120 s). The module's
    # UpdateAI returns without a victim; a creature with UNIT_FLAG_IMMUNE_TO_PLAYER (0x100) cannot target players (Unit.cpp:6473), and the converted
    # row sets it (static flag 0x20). These reads only print: the unit flags, the full info and the AI class at the first Shadow Command's due time.
    a += [Z.mark("pf"), Z.lua("TargetByName('Lord Victor Nefarius', true) return 'probe sel ' .. tostring(UnitName('target'))", "PROBE: Victor is selected for the flag reads"), Z.w(0.5),
          Z.say(".unit show unitflags", "FALLBACK, a GM read (probe): Victor's unit flags, 0x100 is IMMUNE_TO_PLAYER"), Z.w(1.5),
          Z.say(".npc info", "FALLBACK, a GM read (probe): Victor's info with the unit flags and the faction"), Z.w(2.5),
          Z.say(".npc aiinfo", "FALLBACK, a GM read (probe): the AI class and the script name"), Z.w(1.5)]
    # Keep Open running past ev+45: clause 4's 45 s window (the 25..40 s cadence plus a margin) must not be clipped by the end of the step
    # (the first Shadow Command lands inside this wait, before Draws starts; the draws count the casts after it).
    a += [Z.w(27)]
    oc = [Z.E("encounter 6: state 0 -> 3 (DONE)", "chat", after="l6", within=6, mn=1, premise=True,
              quote="`.lab instance done 6` answered DONE (Chromaggus done, Victor's gossip is offered); otherwise cannot judge"),
          Z.E(BAR, "wire", after="ev", within=30, mn=1, premise=True,
              quote="the gossip started the event: Nefarius Barrier 22663 on him; otherwise cannot judge"),
          Z.E("th ok t0", "lua", after="t0", within=10, mn=1,
              quote="VN-M10 second player: after the barrier One, Two and Mago each hold 9999..10600 threat on Victor (AddThreat 10000 on every living player, vic:344-347)"),
          Z.E("top is ", "lua", after="t0", within=10, mn=1, premise=True,
              quote="Premise: the top of the list is read (the first name printed); otherwise the exclusion of the top cannot be judged")]
    open_ = Z.Step("Open", "the gossip starts the event; the threat list is read tied at 10000 and its top (the first name printed) noted",
                   a, oc)
    d = [Z.mark("m0"), Z.lua(drakonid_killer_lua_safe(), "the two-phase kill helper for the idle stretches (summon limit)")]
    dc = [Z.E("spell 22667 by 10162 hit on player", "wire", after="m0", before="me", mn=8, mx=13,
              quote="VN-M6: Shadow Command 22667 lands on a player below the top at each 25..40 s cadence, 8 draws"),
          Z.E("spell 22667 by 10162 hit on player", "wire", after="m0", before="me", per_unit=True, mn=2, mx=2,
              quote="VN-M6: the pick is random over the candidates after the top (ATTACKING_TARGET_RANDOM from position 1 on, vic:552-560): the two players below the top are picked across the eight draws, never a third"),
          Z.E("spell 22667 by 10162 hit on player", "wire", after="ev", within=45, mn=1,
              quote="VN-M6: the first Shadow Command within the 25..40 s cadence after the event's start (r591: +37.3 s, a 30 s window was shorter than the cadence)")]
    for i in range(1, 9):
        mk = "dc%d" % i
        charm = ("local function ch(n) if n == 'One' then return UnitIsCharmed('player') end return trtmc(n) end "
                 "local top = TRTTOP local k = 0 "
                 "if top and ch(top) then return 'mc %s top' end "
                 "for _, n in ipairs({'One', 'Two', 'Mago'}) do if n ~= top and ch(n) then k = k + 1 end end "
                 "if k == 1 then return 'mc %s ok' end if k == 2 then return 'mc %s both' end return 'mc %s none'") % (mk, mk, mk, mk)
        d += [Z.wait_for("wire", "spell 22667 by 10162 hit on", 90 if i == 1 else 45, mk=mk,
                         c="the %d. Shadow Command hit (25..40 s after the one before)" % i),
              Z.w(2), Z.lua(charm, "the charm read: the hit's target carries Shadow Command (no selection change)")]
        if i <= 3:
            # the threat is read for draws 1..3 only: a kill leaves a drakonid selected and Victor cannot be re-selected during the event
            d += [Z.w(16), Z.w(1), Z.mark("v%d" % i),
                  Z.lua("local n = UnitName('target') if n == 'Lord Victor Nefarius' then return 'mc sel r%d ok' end return 'mc sel r%d bad name=' .. (n or 'nil') .. ' exists=' .. (UnitExists('target') and 'yes' or 'no') .. ' dead=' .. (UnitIsDead('target') and 'yes' or 'no')" % (i, i),
                        "the selection premise: Victor is the target of the threat read; a bad one names the unit, its existence and its death")]
            d += threat_read("r%d" % i, names) + [th_check("r%d" % i, names, lo=9999),
                  Z.lua("if trtord[1] == TRTTOP then return 'top same r%d' end return 'top moved r%d ' .. tostring(trtord[1])" % (i, i), "the top against the one noted at the start")]
        if i >= 3:
            # Victor's waves (every ~7 s, 4-5 spawns) reach the core's 100-summon limit per summoner after ~5 min and every later TEMP_SUMMON
            # logs an error; retail ends the waves by 42 kills. Six kills in this stretch, 36 in all: under the 40 that call Nefarian
            d += [Z.lua("TRTK = 0 TRTKS = '' return 'clear armed'"),
                  Z.until("if (TRTK or 0) >= 6 then return true end trtk() return false", 1, 18, c="a lab aid: six drakonids killed so the waves stay under the core's summon limit (two calls per kill)", face=True)]
        dc += [Z.E("mc %s ok" % mk, "lua", after=mk, within=6, mn=1,
                   quote="VN-M6: exactly one player below the top carries the charm after the hit (UnitIsCharmed)"),
               Z.F("mc %s top" % mk, "lua", after=mk, within=6, quote="VN-M6: the top of the threat list is never charmed (ATTACKING_TARGET_RANDOM from position 1 on)"),
               Z.F("mc %s none" % mk, "lua", after=mk, within=6, quote="VN-M6: no player carries the charm after the hit"),
               Z.F("mc %s both" % mk, "lua", after=mk, within=6, quote="VN-M6: both players below the top carry the charm at once")]
        if i <= 3:
            dc += [Z.E("mc sel r%d ok" % i, "lua", after="v%d" % i, within=6, mn=1, premise=True,
                       quote="Victor is the selected unit for the threat read; otherwise cannot judge"),
                   Z.E("th ok r%d" % i, "lua", after="r%d" % i, within=10, mn=1,
                       quote="VN-M6: the saved threat came back after the charm (Two and Mago >= 9999, vic:531-541)"),
                   Z.E("top same r%d" % i, "lua", after="r%d" % i, within=10, mn=1, premise=True,
                       quote="Premise: the top did not move during draw %d; otherwise the exclusion of the top cannot be judged" % i)]
    d += [Z.mark("me")]
    draws = Z.Step("Draws", "eight Shadow Commands: each lands on one of the two players below the top, never on the top, both are picked; the threat is read for draws 1..3",
                   d, dc)
    # the end: the next Shadow Command's aura fades (13 s after its hit), nobody is charmed when the bots log out
    e = [Z.wait_for("wire", "spell 22667 by 10162", 45, mk="dcE"),
         Z.w(13, "UNVERIFIED: the 13 s offset is from the cadence, not proven"),
         Z.mark("ec"),
         Z.until("return (not trtmc('Two')) and (not trtmc('Mago'))", 1, 20,
                 c="a lab aid: no bot is charmed when the bots log out (a charmed player's logout makes the core log an error)"),
         Z.w(1),
         Z.lua("local a = trtmc('Two') local b = trtmc('Mago') if a or b then return 'mc end charmed' end return 'mc end clear'"),
         Z.say(".gm on", "FALLBACK: GM for the end"), Z.say(".bot remove Two", "FALLBACK: Two logs out"), Z.say(".bot remove Mago", "FALLBACK: Mago logs out"), Z.w(1)]
    ec = [Z.E("mc end clear", "lua", after="ec", within=25, mn=1, premise=True,
              quote="Premise: no bot is charmed when the bots log out; otherwise cannot judge"),
          Z.F("mc end charmed", "lua", after="ec", within=25,
              quote="Must not: a bot is still charmed when the bots log out")]
    end = Z.Step("End", "the aura fades, the bots are read and log out; the card is over", e, ec, True)
    card("bwl-victor-mind-control", "Victor-Nefarius", "Blackwing Lair: Victor Nefarius's Shadow Command on a second player (random below the top, threat restored)",
         Z.finish(st, [party, hook, join, open_, draws, end]), 640,
         ["Layer 3: SHEET VN-M6 and VN-M10's second-player read. Razorgore is written DONE by `.lab instance done 0` in the Setup; Chromaggus (slot 6) by `.lab instance done 6` before the gossip.",
          "Three players (One, Two, Mago): the top is excluded from the random pick, so the card makes One the top with `.damage 3000` and reads the charm on the two bots. Eight draws keep the false pass of the exclusion near 4 %.",
          "The threat is read for draws 1..3 only: a kill leaves a drakonid selected and Victor cannot be re-selected during the event (click: no service; by name: no change; friendly cycle: ends on the bots).",
          "UNVERIFIED: six kills in each of draws 3..8 (36, under the 40 that call Nefarian) keep the summoner under the core's 100-summon limit to the end of the run."],
         companion=names)
    CARDS[-1].raid = True



def card_broodlord_zone():
    """B-E1: SetInCombatWithZone every 2 s pulls the whole map into his threat list (boss_broodlord_lashlayer.cpp:66,78,108,156-157;
    the rows have the same step). Two stands in Razorgore's room, out of his sight and reach; the pull adds him at 0 threat, which
    `.list threat` prints (Commands.cpp HandleListThreatCommand walks every entry of getThreatList, a zero included)."""
    ent, name, guid = 12017, "Broodlord Lashlayer", 84387
    names = ["Two"]
    st = setup("Setup: a new instance, Razorgore done, One in his room", RAZ, RAZ_G, pre_out=raid_setup_pre(names))
    party = raid_party(names)
    hook = threat_hook()
    j = [Z.lua(RAID_LUA, "the raid helper and the threat capture"),
         Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    j += raid_join(names, Z.COMPANION_ROLES, hold=True, passive=True)
    join = Z.Step("Join", "Two joins the raid in Razorgore's room, holds and takes no action", j, raid_premises(names))
    a = [Z.say(".go creature %d" % guid, "One (GM) to the Broodlord's live spot; Two stays in Razorgore's room"), Z.w(4),
         Z.pick(name, every=0.5, mx=16), Z.w(1)]
    a += threat_read("z0", names)
    a += [Z.lua("if TRTV['Two'] == nil then return 'zone pre none' end return 'zone pre two=' .. tostring(TRTV['Two'])",
                "the premise: Two is not on the Broodlord's threat list before the pull")]
    a += Z.pull_boss(ent, name, guid)
    a += threat_read("z1", names)
    a += [Z.lua("local v = TRTV['Two'] if v == nil then return 'zone bad no Two' end return 'zone two=' .. tostring(v)",
                "the zone pull: the bot's zero-threat entry in the list")]
    c = [Z.E("zone pre none", "lua", after="z0", within=10, mn=1, premise=True,
             quote="Premise: Two is not on the Broodlord's threat list before the pull (he stands in Razorgore's room); otherwise the zone pull cannot be judged"),
         Z.E("zone two=0", "lua", after="a", within=6, mn=1,
             quote="B-E1: after the pull the 2 s SetInCombatWithZone pulse puts Two on his threat list at 0 threat (boss_broodlord_lashlayer.cpp:66,78,108,156-157); `.list threat` prints the zero entry"),
         Z.F("zone bad", "lua", after="z1", within=10,
             quote="Must not: Two is still missing from the list after the pull")]
    fight = Z.Step("Pull", "One pulls the Broodlord; the zone pulse adds Two, parked in Razorgore's room, to his threat list", a, c)
    card("bwl-broodlord-zone", "Broodlord", "Blackwing Lair: Broodlord Lashlayer pulls the whole zone into combat (a parked bot joins his threat list at 0)",
         Z.finish(st, [party, hook, join, fight, raid_end(names)]), 220,
         ["Layer 3: SHEET B-E1. `SetInCombatWithZone` runs on aggro and every 2000 ms (boss_broodlord_lashlayer.cpp:66,78,108,156-157); the rows have the same step. "
          "Two is parked in Razorgore's room, out of his sight and reach; `EnterCombatWithTarget` adds him with AddThreat 0, and `.list threat` prints every entry, the zero included (Commands.cpp HandleListThreatCommand).",
          "The threat capture is the raid block's (the hook and `threat_read`); a bot's zero-threat entry has no wire line of its own."],
         companion=names)
    CARDS[-1].raid = True


def card_broodlord_leash():
    """B-E2: EnterEvadeIfOutOfCombatArea evades him at z <= 448.60 with SAY_LEASH (-1469001) (the rows: event 1201796, every 2.5 s at that height).
    His platform is z ~449.7, so One, once he has the boss's attention, stands at the foot of the ramp where earlier runs saw him chase (z 440.6..442.4,
    -7599 -1005): the boss runs down after him and evades. The pull is his sight (no `.damage`, no face, no melee hold: the card is not a fight step,
    the runner's swing guard has nothing to refuse)."""
    ent, name, guid = 12017, "Broodlord Lashlayer", 84387
    st = setup("Setup: a new instance, Razorgore done, Broodlord selected", name, guid)
    a = Z.hop_to(guid, "One (GM) beside the boss again, where he stands now", wait=1)
    a += trace_mark("leash")
    a += [Z.mark("pw"), Z.say(".gm off", "One is a player beside the boss"), Z.w(1),
          Z.say(".gm visible on", "FALLBACK: One is visible (the lab account logs in GM-invisible)"), Z.w(0.5),
          Z.wait_for("wire", Z.att(ent), 30, after="pw", mk="a", c="his sight takes the player; the mark is his attack start"),
          Z.w(1), Z.mark("dn"),
          Z.say(".go xyz -7599.0 -1004.9 441.0 469", "FALLBACK: One (a player, god mode from the setup) to the foot of the ramp, below the leash height; the boss follows"),
          Z.w(45), Z.mark("le")]
    c = [Z.prem_att(ent),
         Z.E("combat_leave by %d" % ent, "trace", after="pw", within=70, mn=1,
             quote="B-E2: EnterEvadeIfOutOfCombatArea evades him once he stands at z <= 448.60 (ScriptedAI.cpp:321-325, NPC_BROODLORD; rows event 1201796): he follows One down the ramp and leaves combat (the same `combat_leave` trace row on both worlds; the rows' own `evade ... cmd33` row is rows-only, the C++ EnterEvadeMode writes threat_clear + combat_leave)"),
         Z.E("threat_clear by %d" % ent, "trace", after="pw", within=70, mn=1,
             quote="B-E2: the evade clears his threat list (threat_clear on both worlds)"),
         Z.E("not so easily lured away from my sanctum", "chat", after="pw", within=70, mn=1,
             quote="B-E2: his leash yell SAY_LEASH (-1469001) with the evade: `Clever Mortals but I am not so easily lured away from my sanctum!` (tw_world_script_texts.sql)")]
    fight = Z.Step("Leash", "One takes the boss's attention and goes down the ramp; the Broodlord follows below z 448.60 and evades with his leash yell", a, c)
    card("bwl-broodlord-leash", "Broodlord", "Blackwing Lair: Broodlord Lashlayer's leash (z <= 448.60, EnterEvadeIfOutOfCombatArea, the leash yell)",
         Z.finish(st, [fight]), 240,
         ["Layer 3: SHEET B-E2. `EnterEvadeIfOutOfCombatArea` (ScriptedAI.cpp:321-325, NPC_BROODLORD 12017) evades him at z <= 448.60; the rows have it as event 1201796 (every 2.5 s).",
          "One pulls by the boss's sight and teleports to the foot of the ramp (-7599 -1005 441, the spot earlier runs saw him chase to, z 440.6..442.4); the card has no `.damage`, no face and no melee hold, so it is not a swing-guard fight step."])


def card_broodlord_whelps():
    """B-U2: each Corrupted Whelp carries the immunity of its colour, red 7942 (fire), green 7941 (nature), blue 7940 (frost), bronze 33020 (arcane)
    (instance_blackwing_lair.cpp:362-378, 395-425). The four spawn guids are the old card's list (step 3.1, git c0142a1e4)."""
    name, guid = "Broodlord Lashlayer", 84387
    st = setup("Setup: a new instance, Razorgore done, Broodlord selected", name, guid)
    hook = threat_hook()
    a = [Z.lua("function trtwh(tag) local n = UnitName('target') or 'nil' local id = 0 if string.find(n, 'Red', 1, true) then id = 7942 elseif string.find(n, 'Green', 1, true) then id = 7941 elseif string.find(n, 'Blue', 1, true) then id = 7940 elseif string.find(n, 'Bronze', 1, true) then id = 33020 end return tag .. ' name=' .. n .. ' want=' .. id end return 'wh armed'",
               "the helper: the colour in the whelp's name names the immunity it must hold")]
    c = []
    for k, g in enumerate((1062321, 1062349, 1062351, 1062567), 1):
        t = "w%d" % k
        a += [Z.say(".go creature %d" % g, "FALLBACK: One (GM) to whelp %d's spot" % k), Z.w(4),
              Z.lua("TRTID = {} TargetNearestEnemy() return '%s asked'" % t, "the nearest whelp is selected"), Z.w(1),
              Z.mark(t), Z.say(".list auras", "FALLBACK, a GM read: the whelp's auras"), Z.w(3),
              Z.lua("local m = trtwh('%s') local _, _, want = string.find(m, 'want=(%%d+)') want = tonumber(want) if want and want > 0 and TRTID[want] then return '%s ok ' .. m end return '%s bad ' .. m" % (t, t, t),
                    "the whelp's immunity is the one of its colour")]
        c.append(Z.E("%s ok" % t, "lua", after=t, within=8, mn=1,
                     quote="B-U2: whelp %d (spawn guid %d) holds the immunity of its colour (instance_blackwing_lair.cpp:362-378, 395-425)" % (k, g)))
    fight = Z.Step("Whelps", "One reads the auras of four Corrupted Whelps: the immunity matches the colour", a, c)
    card("bwl-broodlord-whelps", "Broodlord", "Blackwing Lair: the Corrupted Whelps' colour immunities", Z.finish(st, [hook, fight]), 90,
         ["Layer 3: SHEET B-U2 (steps from the deleted b292c3, step 3.1, git c0142a1e4). `.list auras` on each selected whelp; the colour in its name picks the expected spell.",
          "UNVERIFIED: that TargetNearestEnemy picks the whelp at the guid's spot (the old card did the same); a `bad` line names what it picked."])


def card_broodlord_suppression():
    """B-U3: the suppression device (GO guid 232800) puts Suppression 22247 on a non-GM, alive, unstealthed player within 15 yd every 6 s
    (instance_blackwing_lair.cpp:1040-1105); a game master gets none."""
    name, guid = "Broodlord Lashlayer", 84387
    st = setup("Setup: a new instance, Razorgore done, Broodlord selected", name, guid)
    a = [Z.say(".gm on", "FALLBACK: One is a GM"), Z.w(1), Z.say(".go object 232800", "FALLBACK: One (GM) beside the suppression device"), Z.mark("dv0"), Z.w(22), Z.mark("dv1"), Z.say(".gm off", "One is a player beside the device"), Z.w(1), Z.w(22), Z.mark("dv2"),
         Z.lua("TargetUnit('player') return 'dv self'", "One selects himself: `.unaura` reads the selection"), Z.w(1),
         Z.say(".unaura 22247", "FALLBACK: the aura is taken off"), Z.w(2), Z.say(".gm on", "FALLBACK: One is a GM again"), Z.w(2)]
    c = [Z.F("aura+ player 22247", "wire", after="dv0", before="dv1", quote="B-U3: no Suppression 22247 on a game master beside the device (instance_blackwing_lair.cpp:1068 IsGameMaster)"),
         Z.E("aura+ player 22247", "wire", after="dv1", within=22, mn=1, quote="B-U3: a non-GM player within 15 yd of the device gets 22247 within ~12 s (:1061-1069)"),
         Z.E("aura- player 22247", "wire", after="dv2", within=5, mn=1, premise=True, quote="Premise: the aura could be taken off (`.unaura`); otherwise cannot judge")]
    fight = Z.Step("Device", "One beside the suppression device: nothing as GM, Suppression 22247 as a player", a, c)
    card("bwl-broodlord-suppression", "Broodlord", "Blackwing Lair: the suppression device's aura 22247 (not on a GM)", Z.finish(st, [fight]), 90,
         ["Layer 3: SHEET B-U3 (steps from the deleted b292c3, step 3.2, git c0142a1e4). The device ticks every 6 s; the first tick after `.gm off` came 0.8 s later in the old run, so `dv1` marks `.gm off`.",
          "UNVERIFIED: that `.go object 232800` puts One within 15 yd of the device (the old card did the same)."])


def card_broodlord_feign():
    """B-U4: a player feigning death within 40 yd does not pull Broodlord (MoveInLineOfSight, boss_broodlord_lashlayer.cpp:98-110); the same
    player without the feign does. Feign Death 5384 is put on One as the GM (`.aura`), the old card's way (step 3.3); One stays put when he goes
    `.gm off`, because 5384's interrupt flags drop it on a move (b292r3 i3-20261029-193943)."""
    name, ent, guid = "Broodlord Lashlayer", 12017, 84387
    st = setup("Setup: a new instance, Razorgore done, Broodlord selected", name, guid)
    a = [Z.say(".gm on", "FALLBACK: One is a GM"), Z.w(1), Z.say(".go creature %d" % guid, "FALLBACK: One (GM) at the Broodlord's spawn: nothing pulls"), Z.w(4),
         Z.lua("TargetUnit('player') return 'f1 self'", "One selects himself: `.aura` goes on the selection"), Z.w(1),
         Z.say(".aura 5384", "FALLBACK: Feign Death on One"), Z.w(2), Z.mark("fa"), Z.say(".list auras", "FALLBACK, a GM read: the feign is on"), Z.w(3),
         Z.mark("fd"), Z.say(".gm off", "One is a player, feigning, within 40 yd"), Z.w(13), Z.mark("fe"),
         Z.say(".unaura 5384", "FALLBACK: the control, the same One no longer feigning"), Z.w(1),
         Z.mark("pd"), Z.say(".go creature %d" % guid, "FALLBACK: One steps onto the spawn again"), Z.w(4),
         Z.say(".go creature %d" % guid), Z.w(4), Z.say(".go creature %d" % guid), Z.w(4), Z.mark("pe"),
         Z.say(".gm on", "FALLBACK: One is a GM again"), Z.w(2)]
    c = [Z.E("id: 5384", "chat", after="fa", within=4, mn=1, premise=True, quote="Premise: Feign Death 5384 is on One; otherwise cannot judge"),
         Z.F("aura- player 5384", "wire", after="fa", before="fe", quote="Premise: Feign Death holds through fd..fe (a drop would void the read)"),
         Z.F("target %d -> player" % ent, "wire", after="fd", before="fe", quote="B-U4: the Broodlord does not go for a player feigning death within 40 yd (boss_broodlord_lashlayer.cpp:98-110)"),
         Z.E("target %d -> player" % ent, "wire", after="pd", before="pe", mn=1, premise=True, quote="Premise: without the feign the same player pulls him; otherwise cannot judge")]
    fight = Z.Step("Feign", "One feigns death beside the Broodlord: no pull; the same One without it: a pull", a, c)
    card("bwl-broodlord-feign", "Broodlord", "Blackwing Lair: a feigning player does not pull the Broodlord", Z.finish(st, [fight]), 80,
         ["Layer 3: SHEET B-U4 (steps from the deleted b292c3, step 3.3, git c0142a1e4). The SHEET said it needs a feign-death bot; the old card put Feign Death 5384 on One with `.aura`, which is what this card does (no bot).",
          "UNVERIFIED: that `.aura 5384` holds while One is a player (the old b292r3 run showed it held when One did not move)."])


def card_chromaggus_pair():
    """C-U4 (the breath pair): the pair of breaths is the instance's DATA_CHROM_BREATH (boss_chromaggus.cpp:80-87), so a wipe and a new pull bring the same two breaths
    in the same order, 30 s and 60 s after the pull again (Reset restarts the timers, :112-145). Fight A, a wipe (One goes GM: the boss evades), fight B; the
    breath names are read from the combat log by the hook's TRTB capture (the old Krok 4.3 / 4.6 of b292c4, git c0142a1e4). One is a god and alone, so the
    old card's bot (Two, killed and raised round the wipe) is not needed for the wipe; "Two joins the fight" was that card's set-up, not a C++ clause."""
    st = setup("Setup: a new instance, Razorgore done, Chromaggus selected", CHR, CHR_G)
    hook = threat_hook()

    def pull(tag, wipe_first):
        a = []
        if wipe_first:
            a += [Z.say(".go creature %d" % CHR_G, "FALLBACK: One (GM) back to Chromaggus, home again after the evade"), Z.w(3)]
        a += [Z.lua("TRTB = {} TRTBL = {} return '%s breaths reset'" % tag, "the breath capture is cleared"),
              Z.lua("TargetByName('%s', true) return '%s sel ' .. tostring(UnitName('target'))" % (CHR, tag), "Chromaggus is selected"), Z.w(1),
              Z.mark(tag), Z.say(".gm off", "One is a player"), Z.w(1), Z.say(".gm visible on"), Z.w(0.5), Z.say(".damage 1", "the pull: a hit on the selected Chromaggus"),
              Z.wait_for("wire", Z.att(CHR_E), 30, after=tag, mk=tag + "a", c="the hit makes him attack One"),
              Z.pick(CHR, every=0.5, mx=16), Z.w(0.5), Z.FACE, Z.MELEE_ON,
              Z.until("return table.getn(TRTBL) >= 2", 1, 150, face=True), Z.w(1)]
        return a
    a = [Z.say(".go xyz -7508.5 -1093.5 477.0 469", "beside the lever 361967 (GM mode)"), Z.w(2),
         Z.mark("lv"), Z.A({"use": {"object": 361967}}), Z.w(4),
         Z.say(".go creature %d" % CHR_G, "back to Chromaggus, who is selectable now"), Z.w(3)]
    a += pull("pw", False)
    a += [Z.lua("TRTPA = table.concat(TRTBL, ',') TRTNA = table.getn(TRTBL) return 'pair A n=' .. TRTNA .. ' ' .. TRTPA", "the pair of fight A, in order"),
          Z.MELEE_OFF, Z.mark("wp"), Z.say(".gm on", "FALLBACK: One is a GM in the fight: every creature evades (the wipe)"), Z.w(50)]
    a += pull("pb", True)
    a += [Z.lua("local b = table.concat(TRTBL, ',') local nb = table.getn(TRTBL) if (TRTNA or 0) < 2 or nb < 2 then return 'pair unread A=' .. tostring(TRTPA) .. ' B=' .. b end if b == TRTPA then return 'pair same ' .. b end return 'pair differ A=' .. TRTPA .. ' B=' .. b",
                "the verdict: the second fight's pair against the first"), Z.w(2), Z.mark("pe")]
    c = [Z.prem_att(CHR_E),
         Z.E("go~ 179116 state 1 -> 0", "wire", after="lv", within=6, mn=1, premise=True, quote="the lever opened the side door 179116; otherwise cannot judge"),
         Z.F("pair unread", "lua", after="pw", quote="Premise: both pairs of breaths were read from the combat log (two each); otherwise cannot judge"),
         Z.E("pair same", "lua", after="pb", within=180, mn=1,
             quote="C-U4 after the wipe the same pair of breaths in the same order (DATA_CHROM_BREATH, boss_chromaggus.cpp:80-87)"),
         Z.F("pair differ", "lua", after="pb", within=180, quote="C-U4 the pair changed after the wipe"),
         Z.E("start 23308 by 14020", "wire", after="pb", within=75, mn=1, any_=["start %d by 14020" % i for i in BREATH[1:]],
             quote="C-U4 the timers came back with the reset: a first breath within 75 s of the new pull, 30 s after the engage (boss_chromaggus.cpp:119); a Chromatic Mutation 23174 (all five afflictions on One) drops the combat once and the engage, with it the breath timer, restarts (q351 w1: 38 s after the pull)")]
    fight = Z.Step("Wipe", "Chromaggus: fight, wipe, fight again: the same two breaths", a, c)
    card("bwl-chromaggus-pair", "Chromaggus", "Blackwing Lair: Chromaggus keeps his pair of breaths after a wipe", Z.finish(st, [hook, fight]), 480,
         ["Layer 3: SHEET C-U4 (steps 4.3 and 4.6 of the deleted b292c4, git c0142a1e4). The breath names come from the hook's TRTB capture of the combat log; each fight is read until two breaths are in the capture (up to 150 s; his cadence varies per world).",
          "UNVERIFIED: that `.gm on` with One alone in the fight evades him in 50 s (the old card killed the bot first because a passive bot could keep the threat list); that the hook's TRTB capture also runs without the raid block."])


def card_talons_counts():
    """T-U1: a Death Talon Wyrmguard holds exactly one Brood Power and one Elemental Shield, the Overseer only a Shield (npc_death_talonAI: RandomPower and
    RandomSensibility, blackwing_lair_trash.cpp:129-133). `.list auras` prints one line per effect: the Shield has two effects, so two `Elemental Shield` lines
    are one shield (the old ar04 step 5, git c0142a1e4)."""
    name, guid = "Death Talon Wyrmguard", 84639
    st = setup("Setup: a new instance, Razorgore done, Death Talon Wyrmguard selected", name, guid)
    a = [Z.say(".go creature 84639", "FALLBACK: One (GM) beside a Wyrmguard"), Z.w(4),
         Z.mark("t1"), Z.lua("TargetByName('Death Talon Wyrmguard', true) return 't1 asked'", "the Wyrmguard is selected"), Z.w(1),
         Z.lua("return 't1 target=' .. tostring(UnitName('target'))", "the premise read"), Z.say(".list auras", "FALLBACK, a GM read: the Wyrmguard's auras"), Z.w(3),
         Z.mark("t1e"),
         Z.say(".go creature 84557", "FALLBACK: One (GM) beside an Overseer"), Z.w(4),
         Z.mark("t2"), Z.lua("TargetByName('Death Talon Overseer', true) return 't2 asked'", "the Overseer is selected"), Z.w(1),
         Z.lua("return 't2 target=' .. tostring(UnitName('target'))", "the premise read"), Z.say(".list auras", "FALLBACK, a GM read: the Overseer's auras"), Z.w(3),
         Z.mark("t2e")]
    c = [Z.E("t1 target=Death Talon Wyrmguard", "lua", after="t1", within=6, mn=1, premise=True, quote="Premise: a Wyrmguard is selected; otherwise cannot judge"),
         Z.E("t2 target=Death Talon Overseer", "lua", after="t2", within=6, mn=1, premise=True, quote="Premise: an Overseer is selected; otherwise cannot judge"),
         Z.E("Brood Power", "chat", after="t1", before="t1e", mn=1, mx=1, quote="T-U1 the Wyrmguard holds exactly one Brood Power (RandomPower, blackwing_lair_trash.cpp:129-133)"),
         Z.E("Elemental Shield", "chat", after="t1", before="t1e", mn=2, mx=2, quote="T-U1 the Wyrmguard holds exactly one Elemental Shield (RandomSensibility; two effect lines make one shield)"),
         Z.E("Elemental Shield", "chat", after="t2", before="t2e", mn=2, mx=2, quote="T-U1 the Overseer holds exactly one Elemental Shield (two effect lines)"),
         Z.F("Brood Power", "chat", after="t2", before="t2e", quote="T-U1 the Overseer holds no Brood Power")]
    fight = Z.Step("Counts", "One reads the auras of a Wyrmguard and an Overseer: one Brood Power and one Shield, and only a Shield", a, c)
    card("bwl-talons-counts", "Death-Talon", "Blackwing Lair: the Wyrmguard's and Overseer's aura counts (one Brood Power, one Elemental Shield)",
         Z.finish(st, [fight]), 80,
         ["Layer 3: SHEET T-U1 (step 5 of the deleted ar04, git c0142a1e4). Counted in the chat of `.list auras`, a line per effect.",
          "UNVERIFIED: that the Wyrmguard 84639 / Overseer 84557 are still alive and keep their aura when One stands beside them as a GM (the old card did the same)."])


CC_LUA = ("local w, p, m = TRTCN.war or 0, TRTCN.pri or 0, TRTCN.mag or 0 local n = w + p + m "
          "if n >= 8 and w >= 1 and p >= 1 and m >= 1 then return 'cc ok n=' .. n .. ' war=' .. w .. ' pri=' .. p .. ' mag=' .. m end "
          "return 'cc bad n=' .. n .. ' war=' .. w .. ' pri=' .. p .. ' mag=' .. m")


def card_nefarian_classcalls():
    """N-E1 and N-U1 gaps 3-4: with Mago (mage) and Kleri (priest) in the raid and the lab's Nefarian.TimerScale at 0.2, the class calls
    run every 5-7 s: at least 8 calls in 150 s from the pool of the nine, Mago's polymorph 23603 after the mage call, Kleri's 23401 after
    the priest call. The six classes nobody plays stay out (SHEET N-U1)."""
    names = ["Mago", "Kleri"]
    st = setup("Setup: a new instance, Razorgore done, One in his room", RAZ, RAZ_G, pre_out=raid_setup_pre(names))
    party = raid_party(names)
    hook = threat_hook()
    j = [Z.lua(RAID_LUA, "the raid helper: the unit by name"),
         Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)]
    j += raid_join(names, Z.COMPANION_ROLES, hold=True, passive=True)
    join = Z.Step("Join", "Mago and Kleri join the raid in Razorgore's room, out of Nefarian's sight, hold and take no action",
                  j, raid_premises(names))
    a = [Z.say(NEF_SPOT, "FALLBACK, setup: One (GM) at the Nefarian spot of the old cards"), Z.w(4),
         Z.say(".npc summon %d" % NEF_E, "FALLBACK, setup: a Nefarian beside One (a temporary unit, nothing permanent)"), Z.w(4)]
    a += Z.ai_read(NEF, tag="n")
    summon = Z.Step("Summon", "Nefarian is summoned beside One; the bots stay in Razorgore's room", a, Z.ai_checks(NEF, tag="n"))
    a = [Z.mark("pw"), Z.say(".gm off", "One is a player on Nefarian"), Z.w(1),
         Z.say(".gm visible on", "FALLBACK: One is visible"), Z.w(0.5),
         Z.pick(NEF, every=0.5, mx=16), Z.w(0.5),
         Z.say(".damage 1", "the pull: a hit on the selected Nefarian"),
         Z.wait_for("wire", Z.att(NEF_E), 30, after="pw", mk="a", c="his attack start on One; the mark is the fight's clock"),
         Z.A({"melee": True}, "a hold, to end the auto-attack at once (a `melee = false` alone is dropped by finish: no hold in the step)"), Z.w(0.5),
         Z.A({"melee": False}, "the `.damage` left One auto-attacking: he idles from here (Cleave and the calls move Nefarian, swings are refused facing/range until the mage call)"),
         Z.until("return (TRTCN.mag or 0) >= 1", every=1, mx=320, mk="le", c="the class-call window: ends at the mage yell, 300 s at most"),
         Z.w(3), Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    # UNVERIFIED: whether a bot's own Polymorph cast reaches the wire as `spell 23603 by ... hit on player-`, and that the first mage and
    # priest calls' effects land inside these windows; the first lab run is the probe.
    c = [Z.prem_att(NEF_E),
         Z.E("Mages too?", "chat", after="a", within=300, mn=1, premise=True,
             quote="Premise: the mage call came within 300 s (a call hits one of the three classes with a player, so about 1 in 3 per 25..35 s); otherwise the card cannot judge"),
         Z.E("23410", "wire", anchor="Mages too?", anchor_log="chat", after="a", plus=0, within=6, mn=1,
             quote="N-E1 (the bots are `player-NN` on the wire, One `player`: the aura id is on the wire as an `aura+ ... 23410 x1` delta or, for a bot first in view, in a `seen ... auras: 23410` line, so the id alone is read): a mage call puts 23410 on Mago, the only mage in the raid"),
         Z.E("23603", "wire", anchor="Mages too?", anchor_log="chat", after="a", plus=0, within=7, mn=1,
             quote="N-E1: within the mage call's 5 s loop Mago casts Polymorph 23603 on a threat-list player: `spell 23603 by ... hit on player-`, or the aura 23603 in a `seen player-NN ... auras:` line when the cast was not in view (Mago is the only mage)")]
    fight = Z.Step("Fight", "One pulls Nefarian and idles until the mage call (300 s at most): Mago's mage call brings the polymorph", a, c)
    card("bwl-nefarian-classcalls", "Nefarian", "Blackwing Lair: Nefarian's class calls at real values: the mage call's polymorph; the table is checked statically",
         Z.finish(st, [party, hook, join, summon, fight, raid_end(names)]), 420,
         ["Layer 3: SHEET N-E1, N-U1 gaps 3-4. The nine class calls are checked statically: the C++ table against the rows. (test-cases/BlackwingLair/classcall_table_check.py); this card reads only the mage call's polymorph.",
          "Mago (mage) and Kleri (priest) are in the raid with One (warrior): the pool keeps the classes with players.",
          "UNVERIFIED: One survives the 300 s wait at real values (god mode; the calls and Cleave move him).",
          "UNVERIFIED: the premise's odds: a call hits one of the three classes with a player, about 1 in 3 per 25..35 s.",
          "UNVERIFIED: whether a bot's own Polymorph cast writes `spell 23603 by player-...` to the wire.",
          "The first lab run is the probe."],
         companion=names)
    CARDS[-1].raid = True


def card_nefarian_call_lead(cid, lead, cls, spell_id, note):
    """N-U1: the class calls of the classes the lab's Human bots cannot play. The lead character IS the class (Pali = Human Paladin, Rogo = Rogue), alone with
    Nefarian: the C++ drops every class nobody plays and retries at once (:353-362), so the first resolved call is his class (:160-258)."""
    st = setup("Setup: a new instance, Razorgore done, One's character in his room", RAZ, RAZ_G)
    a = [Z.say(NEF_SPOT, "FALLBACK, setup: the lead (GM) at the Nefarian spot of the old cards"), Z.w(4),
         Z.say(".npc summon %d" % NEF_E, "FALLBACK, setup: a Nefarian beside the lead (a temporary unit, nothing permanent)"), Z.w(4)]
    a += Z.ai_read(NEF, tag="n")
    summon = Z.Step("Summon", "Nefarian is summoned beside the lead", a, Z.ai_checks(NEF, tag="n"))
    a = [Z.mark("pw"), Z.say(".gm off", "the lead is a player on Nefarian"), Z.w(1), Z.say(".gm visible on", "FALLBACK: visible"), Z.w(0.5),
         Z.pick(NEF, every=0.5, mx=16), Z.w(0.5), Z.say(".damage 1", "the pull: a hit on the selected Nefarian"),
         Z.wait_for("wire", Z.att(NEF_E), 30, after="pw", mk="a", c="his attack start on the lead; the mark is the fight's clock"),
         Z.A({"melee": True}, "a hold, to end the auto-attack at once"), Z.w(0.5), Z.A({"melee": False}, "the `.damage` left the lead auto-attacking: he idles from here"),
         Z.stamp("trtC"),
         Z.until("return GetTime() - trtC >= 55", every=1, mx=75, mk="le", c="the 55 s class-call window"),
         Z.w(2), Z.say(".gm on", "FALLBACK, GM for the end"), Z.w(1)]
    others = ["aura+ player %d" % i for i in CLASS_CALLS if i != spell_id]
    c = [Z.prem_att(NEF_E),
         Z.E("aura+ player %d" % spell_id, "wire", after="a", within=55, mn=1,
             quote="N-U1: the %s call %d lands on the lead, the only %s in the room (boss_nefarian.cpp:160-258)" % (cls, spell_id, cls)),
         Z.F(others[0], "wire", after="a", within=55, any_=others[1:],
             quote="Must not: a call of another class lands on the lead (the C++ drops a class nobody plays)")]
    fight = Z.Step("Fight", "The lead pulls Nefarian and idles: his own class call arrives", a, c)
    card(cid, "Nefarian", "Blackwing Lair: Nefarian's %s class call on a lone %s" % (cls, cls), Z.finish(st, [summon, fight]), 150,
         ["Layer 3: SHEET N-U1 (the %s call). %s" % (cls, note),
          "The lab sets Nefarian.TimerScale; the window of 55 s holds the real 25..35 s timer and the transition. UNVERIFIED: that the lead's own character can fight in the room as One does."],
         lead=lead)


def build():
    card_razorgore_done()
    card_vaelastrasz_timers()
    card_vaelastrasz_intro()
    card_vaelastrasz_gossip()
    card_vaelastrasz_wipe()
    card_vaelastrasz_technicians()
    card_vaelastrasz_adrenaline()
    card_victor_gossip()
    card_victor_mind_control()
    for d in DRAKES:
        card_drake(d)
    card_razorgore_eggs()
    card_chromaggus()
    card_chromaggus_afflictions()
    card_chromaggus_lever()
    card_chromaggus_enrage()
    card_victor_waves()
    card_victor_drake_probe()
    for sc in (True, False):
        card_victor_killcount(sc)
        card_victor_scepter(sc)
    card_nefarian_phase3()
    card_nefarian_timers()
    card_nefarian_classcalls()
    card_nefarian_call_lead("bwl-nefarian-call-paladin", "Pali", "paladin", 23418, "Pali is the Human Paladin lead.")
    card_nefarian_call_lead("bwl-nefarian-call-rogue", "Rogo", "rogue", 23414, "Rogo is the Rogue lead (Horde); the call also teleports the rogue 5 yd from Nefarian, not judged (he already stands beside him).")
    card_death_talon_captain_aura()
    card_broodlord_zone()
    card_broodlord_leash()
    card_broodlord_whelps()
    card_broodlord_suppression()
    card_broodlord_feign()
    card_chromaggus_pair()
    card_talons_counts()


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
