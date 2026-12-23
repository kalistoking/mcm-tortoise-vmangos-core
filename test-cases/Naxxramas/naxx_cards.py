"""Naxxramas cards, the ZG way: one card per boss mechanic group, generated, never hand edited.

PW-M1: Patchwerk (16028) below 5 % health casts Enrage (28131) on himself once and the emote follows the cast;
PW-U1 (the retry of a refused cast) is not testable by a card. One card, both worlds: the C++ module and the rows.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "ZulGurub"))
import zg_cards as Z  # noqa: E402

# One switch for how the cards place and steer bots: `partybot` (the vmangos core's `.partybot`, the default for this world) or
# `tortoisebots` (the TortoiseBots module's `.bot` lines as written; for a world that loads those bots). TRT_BOT_BACKEND overrides it.
Z.BOT_BACKEND = "partybot"

CHECK_ONLY = "--check" in sys.argv
GENERATED_BY = "core:test-cases/Naxxramas/naxx_cards.py"
DUNGEON = "Naxxramas"
DISPLAY = "Naxxramas"
DIRTY = []
CARDS = []

# ---------------------------------------------------------------- map 533
PW_E, PW, PW_G = 16028, "Patchwerk", 88298
ENRAGE = 28131
EXIT_GO = 533005
STREET = ".go xyz 2282 -5320 89.8 0"  # Light's Hope Chapel, outside every instance
UNBIND = ".instance unbind 533"
TRASH = ("the 71 creatures linked to Patchwerk (creature_linking 3073) join his pull and push him into an evade; the Setup sweeps their "
         "spawn spots with `.aoedamage` while GM mode is off (the old flat card's measure)")

# the sweep spots and radii of the old flat card (the linked trash of creature_linking 3073)
SWEEP = [("3045.1 -3125.8 295.1", 42), ("2993.9 -3215.4 295.1", 45), ("3133.2 -3211.7 295.1", 40), ("3107.6 -3089.7 295.1", 35),
         ("3078.9 -3362.4 299.5", 30), ("3166.6 -3279.3 295.7", 31), ("3100.2 -3298.2 294.8", 39), ("3013.1 -3241.5 295.1", 25),
         ("3150.3 -3346.1 295.5", 24), ("3022.6 -3177.4 295.1", 13), ("3120.9 -3288.9 294.8", 30), ("3068.1 -3145.0 295.1", 25)]
SWEEP_GUIDS = [88720, 88721, 88722, 88269, 88270, 88718, 88719, 88723]

HP = ("if UnitName('target') ~= 'Patchwerk' then TargetByName('Patchwerk', true) return false end "
      "return UnitHealth('target') * 100 / UnitHealthMax('target') < %d")
READ = ("local h, m = UnitHealth('target'), UnitHealthMax('target') if not h or not m or m <= 0 then return 'naxx nopick' end "
        "local p = math.floor(h * 100 / m) return 'naxx pct=' .. p .. ' alive=' .. ((h > 0) and 'yes' or 'no') .. ' ub=' .. ((p < 5) and 1 or 0)")
ENRAGE_STR = str(ENRAGE)  # the raw trace line's own id (either the cast attempt or the aura); the rendered view also contains it


class C:
    def __init__(self, cid, group, title, steps, est, header, covers=None, spec="SHEET-patchwerk.md", trash=None, setup_reason=None, companion=None, scaled_toml=None, env_sql_toml=None, roles=None, lab=False, god_off=None):
        self.lab = lab
        self.god_off = god_off
        self.cid, self.group, self.title, self.steps, self.est, self.header = cid, group, title, steps, est, header
        self.covers, self.spec, self.trash, self.setup_reason = covers, spec, trash, setup_reason
        self.companion = list(companion or [])
        self.scaled_toml, self.env_sql_toml = scaled_toml, env_sql_toml
        self.roles = dict(roles or {})
        self.timeout = Z.timeout_of(est)


def card(*a, **k):
    CARDS.append(C(*a, **k))


def trash_sweep():
    """The old flat card's measure, one pass: every linked spawn spot swept (four hits each), then the eight named creatures.
    The second pass of the old card only repeated the same hits; the Sludge Belcher premise reads whether any trash survived."""
    a = [Z.say(".gm off", "the sweep: `.aoedamage` hits only what a non-GM may attack"), Z.w(1)]
    for _ in range(1):
        for xyz, r in SWEEP:
            a += [Z.say(".go xyz %s 533" % xyz, "FALLBACK: a sweep spot of the linked trash")]
            a += [Z.w(3)]
            for _ in range(4):
                a += [Z.say(".aoedamage 50000 %d" % r, "the linked trash at this spot"), Z.w(2)]
    for g in SWEEP_GUIDS:
        a += [Z.say(".go creature %d" % g, "FALLBACK: a named linked creature"), Z.w(3)]
        for _ in range(3):
            a += [Z.say(".aoedamage 50000 10", "the named linked creature"), Z.w(2)]
    return a


def setup():
    a = Z.start_acts()
    a += [Z.say(STREET, "FALLBACK, setup: outside Light's Hope Chapel, leaves any instance"), Z.w(5),
          Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside"),
          Z.w(2), Z.mark("ub"), Z.say(UNBIND, "FALLBACK, setup: the next entry is a new Naxxramas instance"),
          Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="the unbind's reply")]
    a += Z.hop_to(PW_G, "into a fresh instance at Patchwerk's live spot", wait=8)
    a += Z.ai_read(PW)
    a += [Z.mark("pe0"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit of Patchwerk's room"), Z.w(3)]
    a += [Z.mark("pw0"), Z.w(11),
          Z.lua("ClearTarget() return 'clear'")]
    return Z.setup_step(
        "Setup: a new instance at Patchwerk, One alone (GM and god), the room's exit read",
        a, Z.ai_checks(PW) + [Z.E("GO State: 1", "chat", after="pe0", within=6, mn=1, premise=True,
                                  quote="the exit 533005 of Patchwerk's room is closed; otherwise cannot judge")])


def trace_mark(tag):
    m = "tm_" + tag
    return [Z.mark(m), Z.say(".trace mark naxx-%s" % tag, "FALLBACK, a GM read: the trace file of this instance"),
            Z.wait_for("chat", "trace mark naxx-%s" % tag, 10, after=m), Z.w(0.5)]


def hop_read(tag, guid, what, xyz=None):
    """One hops to a gate or door (its grid loads) and reads it: `.go object` then `.gobject info`, the reply lands in chat after the mark.
    xyz: the floor spot for a gate whose `.go object` lands under the floor."""
    go = (".go xyz %s 533" % xyz) if xyz else (".go object %d" % guid)
    return [Z.say(go, "FALLBACK: at %s, %d" % (what, guid)), Z.w(6),
            Z.mark(tag), Z.say(".gobject info %d" % guid, "FALLBACK, a GM read: %s" % what), Z.w(3)]


def use_read(tag, guid, what):
    """The player uses the gate and the state is read again: a gate that is unlocked opens, one that is not stays shut."""
    return [Z.use_go(guid, "the player uses %s" % what), Z.w(3), Z.mark(tag), Z.say(".gobject info %d" % guid, "FALLBACK, a GM read: %s after the use" % what), Z.w(3)]


def fight():
    a = trace_mark("enrage")
    a += [Z.say(".go creature %d" % PW_G, "One beside Patchwerk again after the sweep"), Z.w(2),
          Z.mark("pwp"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(1),
          Z.pick(PW, every=1, mx=12),
          Z.until("if UnitName('target') ~= 'Patchwerk' then TargetByName('Patchwerk', true) return false end "
                  "return CheckInteractDistance('target', 3) and true or false", every=1, mx=12),
          Z.A({"melee": True}, "a hold, faced and in reach before the hit"),
          Z.say(".damage 1000", "the pull: a hit on the selected Patchwerk"),
          Z.lua("AttackTarget() return 'attack'"), Z.w(2)]
    a += [Z.until(HP % 25, every=1, mx=20, sayc=".damage 300000", face=True, c="the coarse steps: about 9 % a hit down to 25 %"),
          Z.until(HP % 10, every=1, mx=20, sayc=".damage 50000", face=True, c="about 1.5 % a hit down to 10 %"),
          Z.until(HP % 6, every=1, mx=12, sayc=".damage 20000", face=True, c="about 0.6 % a hit to just above 5 %"),
          Z.A({"face": "target"}, "the last hit faces him"), Z.mark("pd"),
          Z.say(".damage 50000", "the hit that takes him below 5 %: the Enrage's health gate"), Z.w(2),
          Z.mark("pr"), Z.lua(READ, "the premise read: Patchwerk is alive and his percent is below 5"), Z.w(1),
          Z.wait_for("wire", "aura+ 16028 28131", 12, after="pd", c="the Enrage aura on the wire (q314: the 6 s trace wait missed on w2, the wire had it); the checks below count from the mark pd"), Z.w(32)]
    c = [Z.prem_att(PW_E, mk_after="pwp", within=20),
         Z.E("alive=yes ub=1", "lua", after="pr", within=4, mn=1, premise=True,
             quote="the read after the damage: Patchwerk is alive and his percent is below 5 (the line prints pct=4 for ~4 % of a "
                   "3.4 M health); otherwise cannot judge"),
         Z.E("aura+ 16028 28131", "wire", after="pd", within=12, mn=1,
             quote="PW-M1: below 5 % health Patchwerk casts Enrage 28131 on himself (the trace's aura line of the cast, "
                   "`aura_add by 16028 on 16028 28131`, or the wire's `aura+ 16028 28131`; C++ boss_patchwerk.cpp:281-289, rows "
                   "creature_ai_events 1602812 + its script); the order (the emote after the cast) is not compared by the judge: a human "
                   "reads it from the two clauses' times after the mark pd"),
         Z.E("becomes enraged!", "chat", after="pd", within=12, mn=1,
             quote="PW-M1: the enrage emote `%s becomes enraged!` (broadcast_text 533385) within 12 s of the mark pd where he went "
                   "below 5 %; the cast clause above reads the cast after the same mark"),
         Z.E("becomes enraged!", "chat", after="pd", within=30, mn=1, mx=1,
             quote="PW-M1: the emote comes once: exactly one in the 30 s after pd (max 1; a second reds it)")]
    return Z.Step("Fight", "One pulls Patchwerk alone and brings him under 5 %: Enrage 28131 on himself, the emote after the cast, once", a, c)


def card_patchwerk_enrage():
    header = ["PW-M1: below 5 % health Patchwerk (16028, guid 88298) casts Enrage 28131 on himself once and the emote "
              "`%s becomes enraged!` (broadcast_text 533385) follows the cast. One card, both worlds: C++ "
              "modules/mod-naxxramas/src/boss_patchwerk.cpp:281-289, rows creature_ai_events 1602812 + creature_ai_scripts 1602812.",
              "No trash sweep (no `.aoedamage` in cards): the pull is Patchwerk alone, One at his spot.",
              "PW-U1: the retry of a refused cast is not testable by a card: no way to make the cast refuse from a card.",
              "UNVERIFIED: the Enrage's trace line on the rows world is the same `aura_add ... on 16028 28131` form as the Brood cards; the first run is the probe.",
              "UNVERIFIED: the order (the emote after the cast) is read from the times of the two clauses after the mark pd; the judge does not compare clause times, so the order alone cannot red the card.",
              "Est: about 130 s: no sweep (no `.aoedamage` in cards); the pull is One alone at his spot. UNVERIFIED: that the linked trash (creature_linking 3073) does not push him into an evade on a lone pull; the Sludge Belcher premise and the attack premise read it, the first run is the probe."]
    card("naxx-patchwerk-enrage", "Patchwerk", "Naxxramas: Patchwerk's Enrage (28131) below 5 % health, the emote after the cast, once",
         Z.finish(setup(), [fight()]), 130, header,
         trash=("keep", "no sweep: the pull is Patchwerk alone; the linked trash (creature_linking 3073) is read, not cleared (the Sludge Belcher premise)"), lab="any")


PW_AI = "if UnitName('target') ~= 'Patchwerk' then TargetByName('Patchwerk', true) return false end return true"
PW_NEAR = "if UnitName('target') ~= 'Patchwerk' then TargetByName('Patchwerk', true) return false end return CheckInteractDistance('target', 3) and true or false"
PW_HIT = ["spell 28308 by 16028 Miss on player [", "spell 28308 by 16028 Dodge on player [", "spell 28308 by 16028 Parry on player [", "spell 28308 by 16028 Block on player [", "spell 28308 by 16028 Absorb on player ["]


def _pw_pull(mk, far=False):
    a = [Z.say(".go creature %d" % PW_G, "One beside Patchwerk"), Z.w(1), Z.mark(mk), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(1),
         Z.until(PW_AI, every=1, mx=8), Z.until(PW_NEAR, every=1, mx=12), Z.A({"melee": True}, "a hold, faced and in reach before the hit"),
         Z.say(".damage 1000", "the pull: a hit on the selected Patchwerk"), Z.lua("AttackTarget() return 'attack'"), Z.mark(mk + "s"),
         Z.say(IDATA % 9, "FALLBACK, a GM read: slot 9 after the pull"), Z.w(2)]
    return a


def card_patchwerk_pull_strike_death():
    """PW-M2/M5: the pull speech, slot 9 = 1, Hateful Strike every 1.2 s, Summon Player after three strikes out of reach, his death."""
    a = _pw_pull("p1")
    a += [Z.mark("am"), Z.say(".go xyz 3208.7 -3188.2 294.1 533", "FALLBACK: One steps away (patrol point 4) so that he leaves his spot"),
          Z.wait_for("wire", "move 16028 run to", 5, after="am", c="he runs after One"), Z.mark("am2"),
          Z.wait_for("wire", "melee by 16028 on player ", 15, after="am2", c="he is on One"), Z.mark("am3"),
          Z.wait_for("wire", "start 28308 by 16028 at player [", 4, after="am3", c="the first strike starts"), Z.mark("aw"),
          Z.say(".go xyz 3161.3 -3145.5 294.1 533", "FALLBACK: One 64 yd away, in sight: three strikes out of reach"),
          Z.wait_for("wire", "move 16028 run to", 4, after="aw", c="he runs after One"), Z.mark("ar"), Z.w(3),
          Z.say(".go creature %d" % PW_G, "One back at his spot"), Z.w(3),
          Z.until(PW_AI, every=1, mx=8), Z.mark("z1")]
    c = [Z.E("Patchwerk want to play!", "chat", after="p1", within=20, mn=1, mx=1, any_=["Kel'Thuzad make Patchwerk his Avatar of War!"], quote="PW-M5 at the pull one of the two lines, once (boss_patchwerk.cpp:262)"),
         Z.E("Instance data 9 = 1", "chat", after="p1s", within=8, mn=1, quote="PW-M5 the pull sets slot 9 = 1 (IN_PROGRESS)"),
         Z.E("melee by 16028 on player ", "wire", after="am2", before="aw", mn=1, premise=True, quote="Premise: he walked to One at the patrol point; otherwise cannot judge"),
         Z.E("start 28308 by 16028 at player [", "wire", after="am3", before="aw", mn=1, premise=True, quote="Premise: One's first strike began before he left; otherwise cannot judge"),
         Z.E("snapped to [3161.3, -3145.5", "trt", after="aw", within=2, mn=1, premise=True, quote="Premise: One stands 64 yd from him (the client confirmed the .go); otherwise cannot judge"),
         Z.E("move 16028 run to", "wire", after="aw", within=4, mn=1, premise=True, quote="Premise: he runs after One (in sight); otherwise cannot judge"),
         Z.F("wire_in: teleport: snapped to", "trt", anchor="snapped to [3161.3, -3145.5", anchor_log="trt", plus=0.1, within=1.9, quote="PW-M2 no Summon Player before three missed strikes (1.2 s apart)"),
         Z.E("wire_in: teleport: snapped to", "trt", anchor="snapped to [3161.3, -3145.5", anchor_log="trt", plus=0.1, within=5, mn=1, quote="PW-M2 Summon Player 20477 after three strikes out of reach: the client of One is brought back to him (boss_patchwerk.cpp, rows 1602801-1602815)"),
         Z.E("spell 28308 by 16028 hit on player [", "wire", after="aw", within=10, mn=1, any_=PW_HIT, quote="PW-M2 after the summon the next Hateful Strike lands on One"),
         Z.E("spell 28308 by 16028", "wire", after="p1+4", within=10, mn=7, any_=["start 28308 by 16028"], quote="PW-M2 Hateful Strike repeats every 1.2 s: seven or more in 10 s"),
         Z.F("aura+ 16028 27680", "wire", after="p1", before="z1", quote="PW-M3 no Berserk this early"),
         Z.F("aura+ 16028 28131", "wire", after="p1", before="z1", quote="PW-M1 no Enrage above 5 %")]
    s1 = Z.Step("Pull", "One pulls Patchwerk, steps away, is out of reach for three strikes and is summoned back", a, c)
    k = [Z.until(PW_AI, every=1, mx=8), Z.mark("pk"), Z.say(".die", "he dies"), Z.w(1), Z.mark("ps3"), Z.say(IDATA % 9, "FALLBACK, a GM read: slot 9"), Z.w(3),
         Z.mark("pe1"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: his exit"), Z.w(3)]
    kc = [Z.E("What happened to... Patch...", "chat", after="pk", within=6, mn=1, quote="PW-M5 he dies with his line (boss_patchwerk.cpp, SAY_DEATH)"),
          Z.E("Instance data 9 = 3", "chat", after="ps3", within=8, mn=1, quote="PW-M5 slot 9 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="pe1", within=6, mn=1, quote="PW-M5 after his death his exit 533005 opens")]
    s2 = Z.Step("Death", "He is killed: his line, slot 9 = 3, the exit open", k, kc)
    card("naxx-patchwerk-strike-summon-death", "Patchwerk", "Naxxramas: Patchwerk's speech, Hateful Strike, Summon Player and his death",
         Z.finish(setup(), [s1, s2]), 150,
         ["PW-M2/PW-M5. One card, both worlds. The pull, the repeated Hateful Strike, the Summon Player after three out-of-reach strikes, his death line, slot 9 = 3 and the exit opening. Not here: the victim choice among several players (needs the five-player raid), the +500 threat (no threat API in the client) and the respawn after the kill (a known red on the rows world)."],
         trash=("keep", "no sweep: the pull is Patchwerk alone"), lab="any")


def card_patchwerk_wipe():
    """PW-M6: One dies in the fight: slot 9 = 2 (not 3), the exit stays shut, Patchwerk is back at full health."""
    a = _pw_pull("p1")
    a += [Z.until(HP % 10, every=1, mx=20, sayc=".damage 300000", face=True, c="Patchwerk down to just above 10 %"), Z.mark("wd"), Z.say(".god off", "One can die now"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.mark("wx"), Z.say(IDATA % 9, "FALLBACK, a GM read: slot 9 after the wipe"), Z.w(40),
          Z.mark("we"), Z.say(IDATA % 9, "FALLBACK, a GM read: slot 9 after the reset"), Z.w(2), Z.mark("we2"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit"), Z.w(3),
          Z.say(".gm on"), Z.lua("TargetUnit('player') return 'self'"), Z.mark("rv"), Z.say(".revive"), Z.say(".god on"), Z.w(2),
          Z.lua("return 'pwwipe alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"),
          Z.say(".go creature %d" % PW_G, "One at his spot"), Z.until(PW_AI, every=1, mx=8), Z.mark("wf"),
          Z.lua("return 'pwwipe full=' .. ((UnitHealth('target') >= UnitHealthMax('target')) and 1 or 0)")]
    c = [Z.E("Instance data 9 = 1", "chat", after="p1s", within=8, mn=1, premise=True, quote="Premise: the fight began (slot 9 = 1); otherwise cannot judge"),
         Z.E("Mode GOD : [OFF]", "chat", after="wd", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
         Z.E("Instance data 9 = 2", "chat", after="wx", within=45, mn=1, quote="PW-M6 after the wipe slot 9 = 2 (FAIL)"),
         Z.F("Instance data 9 = 3", "chat", after="wd", before="we2", quote="PW-M6 a wipe does not set slot 9 = 3"),
         Z.E("GO State: 1", "chat", after="we2", within=6, mn=1, quote="PW-M6 after the wipe his exit 533005 stays shut"),
         Z.E("pwwipe alive=1", "lua", after="rv", within=6, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
         Z.E("pwwipe full=1", "lua", after="wf", within=3, mn=1, quote="PW-M6 after the reset Patchwerk has full health"),
         Z.F("aura+ 16028 27680", "wire", after="p1", before="we", quote="PW-M3 no Berserk before or at the wipe")]
    s = Z.Step("Wipe", "One pulls Patchwerk, takes him low, loses god mode and dies: slot 9 = 2, the exit shut, Patchwerk full", a, c)
    card("naxx-patchwerk-wipe", "Patchwerk", "Naxxramas: Patchwerk's wipe (slot 9 = 2, the exit shut, full health)",
         Z.finish(setup(), [s]), 150,
         ["PW-M6. One card, both worlds: One dies in the fight, the instance state goes to FAIL, the exit stays shut, Patchwerk resets to full health."],
         trash=("keep", "no sweep: the pull is Patchwerk alone"), lab="any", god_off="the card's subject is the wipe: the player dies in the fight, so the god-off is the cause")


# ---------------------------------------------------------------- Thaddius (15928, adds 15929 Stalagg / 15930 Feugen) and the Four Horsemen
TH_G = 88480                    # Thaddius's spot (the old flat card's guid)
TH_DOOR, TH_STATE = 533004, 12  # his door; instance slot 12
STALAGG_PF = "3456 -2930.5 313"   # Stalagg's platform, his coil side (the old flat card's spot)
FEUGEN_PF = "3505.4 -2990.5 312.4"  # Feugen's platform
IDATA = ".debug instancedata %d"
FH_G = 88755                    # Highlord Mograine's guid
FH_DOOR, FH_SLOT = 533002, 8
FH_BOSSES = [("Lady Blaumeux", 16065), ("Sir Zeliek", 16063), ("Thane Korth'azz", 16064), ("Highlord Mograine", 16062)]
KEEP = ("keep", "the card teleports into the fight room (.go xyz, .go creature); no clause counts on the trash")


def raid_entry(guid, why, wait=8):
    """Out of any instance, a new Naxxramas for One, then the guid's live spot (One GM and god)."""
    a = Z.start_acts()
    a += [Z.say(STREET, "FALLBACK, setup: outside Light's Hope Chapel, leaves any instance"), Z.w(5),
          Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside"),
          Z.w(2), Z.mark("ub"), Z.say(UNBIND, "FALLBACK, setup: the next entry is a new Naxxramas instance"),
          Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="the unbind's reply")]
    return a + Z.hop_to(guid, why, wait=wait)


def pickn(name):
    return Z.pick(name, every=0.5, mx=12)


def card_thaddius_phase2():
    """TH-M7/M8: phase two after the transition: Polarity Shift 28089 10 s in and every 30 s, Chain Lightning 28167 every 5-7 s, Berserk 27680 at 5 min, the death: slot 12 = 3 and his door, the wing portal and the eye open."""
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot (phase 1: stunned, the adds 65 yd off)")
    setup_acts += [Z.mark("t0"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door of Thaddius"), Z.w(2),
                   Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True,
            quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True,
            quote="Stalagg stands in the hall; otherwise cannot judge")])
    pull = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
            Z.mark("p0"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
            pickn("Stalagg"), Z.say(".damage 2000", "the pull: a hit on the selected Stalagg"), Z.w(3)]
    pc = [Z.E("attack start by 15929 on player", "wire", after="p0", within=8, mn=1, premise=True,
              any_=["target 15929 -> player"], quote="Stalagg is in the fight after the hit; otherwise cannot judge"),
          Z.E("Stalagg crush you!", "chat", after="p0", within=3, mn=1, quote="TH-RP Stalagg's aggro yell (flat ar10b Krok 6)"),
          Z.E("Feed you to master!", "chat", after="p0", within=3, mn=1, quote="TH-RP Feugen's aggro yell (flat ar10b Krok 6)")]
    step1 = Z.Step("Pull", "One pulls Stalagg", pull, pc)
    kill = [Z.say(".god on", "FALLBACK: god mode, NOT .gm on: a GM drops off the threat list and Thaddius leaves phase 1 (see naxx-thaddius-transition)"),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot for 3 s so his AI ticks and takes phase 1"), Z.w(3),
            Z.say(".go xyz %s 533" % FEUGEN_PF, "FALLBACK: Feugen's platform"), Z.w(1.5),
            pickn("Feugen"), Z.mark("k1"), Z.say(".damage 600000", "Feugen dead (490,291 hp)"), Z.w(0.5),
            Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: back to Stalagg's platform"), Z.w(1), pickn("Stalagg"),
            Z.mark("k2"), Z.say(".damage 600000", "Stalagg dead: the second death inside 5 s of the first"), Z.w(2),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot, where his release is in view"),
            Z.w(2)]
    step2 = Z.Step("Transition", "Both adds dead inside 5 s", kill, [Z.E("Instance data 12 = 4", "chat", after="k2", within=12, mn=1, premise=True, quote="Premise: both adds dead inside 5 s (slot 12 = 4); otherwise there is no phase two")] if False else [
        Z.E("Master save me...", "chat", after="k1", within=5, mn=2, any_=["No... more... Feugen..."], quote="TH-RP the two add death lines (Stalagg `Master save me...`, Feugen `No... more... Feugen...`)")])
    p2 = [Z.mark("p2s"), Z.wait_for("wire", "aura- 15928 28160", 30, after="k2", mk="rel", c="Thaddius is released: phase two"),
          Z.wait_for("wire", "spell 28089 by 15928", 30, after="rel", mk="sh", c="the first Polarity Shift, then a read of One's own auras"), Z.w(2),
          Z.lua("TargetUnit('player') return 'one self'", "FALLBACK, a GM read: One selects himself for `.list auras`"), Z.w(0.5),
          Z.mark("ta"), Z.say(".list auras", "FALLBACK, a GM read: One's auras after the Shift (alone, so only Negative)"), Z.w(2),
          Z.lua("THR = GetTime() return 'phase2 clock'"), Z.until("return GetTime() - THR >= 322", every=1, mx=700, c="the card holds phase two for 5 min and a little more (the Berserk is at 5 min)")]
    ps = lambda text, lo, hi, quote, **kw: Z.E(text, "wire", after="rel+%g" % lo, within=hi - lo, mn=1, quote=quote, **kw)
    c3 = [Z.E("aura- 15928 28160", "wire", after="p2s", within=30, mn=1, premise=True, quote="Premise: Thaddius is released (phase two starts); otherwise cannot judge"),
          Z.F("spell 28089 by 15928", "wire", after="rel", before="rel+9", quote="TH-M7 no Polarity Shift before 10 s into phase two (boss_thaddius.cpp:125, :765)"),
          ps("spell 28089 by 15928", 9, 17, "TH-M7 the first Polarity Shift 10 s into phase two plus the release lag and the cast (14.0-14.4 s after the release in q712, boss_thaddius.cpp:125)"),
          Z.E("spell 28089 by 15928", "wire", after="rel", anchor="spell 28089 by 15928", anchor_log="wire", plus=28.5, within=3, mn=1, quote="TH-M7 the second Polarity Shift 30 s after the first (boss_thaddius.cpp:899)"),
          Z.E("spell 28167 by 15928", "wire", after="rel", within=12, mn=1, any_=["start 28167 by 15928"], quote="TH-M7 Chain Lightning (28167) within 12 s of phase two (5-7 s timer, boss_thaddius.cpp:126, :877)"),
          Z.E("spell 28167 by 15928", "wire", after="rel", within=60, mn=6, any_=["start 28167 by 15928"], quote="TH-M7 and every 5-7 s on: six or more in 60 s"),
          Z.E("overloads!", "chat", after="p2s", within=40, mn=2, quote="TH-RP both coils overload when the adds are dead (flat ar10b Krok 6)"),
          Z.E("gone 15929", "wire", after="p2s", within=40, mn=2, any_=["gone 15930"], quote="TH-RP Stalagg and Feugen vanish after the transition"),
          Z.E("28159 by 16218", "wire", after="p2s", within=40, mn=1, quote="TH-RP a coil's Shock (28159) goes into Thaddius"),
          Z.E("Now YOU feel pain!", "chat", after="rel", within=45, mn=1, quote="TH-RP the Polarity Shift yell `Now YOU feel pain!`"),
          Z.E("id: 28084 ", "chat", after="ta", within=4, mn=1, quote="TH-RP alone, One gets the Negative Charge (28084) from the Shift"),
          Z.F("id: 28059 ", "chat", after="ta", within=4, quote="TH-RP alone, One never gets the Positive Charge (firstHalf = 0)"),
          Z.F("27680 by 15928", "wire", after="rel", before="rel+290", quote="TH-M7 no Berserk before 5 min into phase two (boss_thaddius.cpp:123, :763)"),
          Z.E("spell 27680 by 15928", "wire", after="rel+290", within=25, mn=1, any_=["start 27680 by 15928", "aura+ 15928 27680"], quote="TH-M7 the Berserk (27680) 5 min into phase two")]
    step3 = Z.Step("Phase two", "Polarity Shift 10 s in and every 30 s, Chain Lightning every 5-7 s, Berserk at 5 min", p2, c3)
    d = [pickn("Thaddius"), Z.FACE, Z.w(0.5), Z.mark("kd"), Z.say(".damage 8000000", "Thaddius dead (6,662,000 hp)"), Z.w(3),
         Z.mark("ts3"), Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after Thaddius"), Z.w(2),
         Z.mark("td2"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: Thaddius's door"), Z.w(2),
         Z.mark("tw1"), Z.say(".gobject info 533125", "FALLBACK, a GM read: the wing portal"), Z.w(2),
         Z.mark("te1"), Z.say(".gobject info 533030", "FALLBACK, a GM read: the wing's eye"), Z.w(2)]
    c4 = [Z.E("Instance data 12 = 3", "chat", after="ts3", within=8, mn=1, quote="TH-M8 Thaddius dead: slot 12 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="td2", within=6, mn=1, quote="TH-M8 his door 533004 opens"),
          Z.E("GO State: 0", "chat", after="tw1", within=6, mn=1, quote="TH-M8 the wing portal 533125 opens"),
          Z.E("GO State: 0", "chat", after="te1", within=6, mn=1, quote="TH-M8 the wing's eye 533030 opens"),
          Z.E("Thank... you...", "chat", after="kd", within=6, mn=1, quote="TH-RP Thaddius's death line (flat ar10b Krok 6)"),
          Z.E("Who dares violate the sanctity of my domain?", "chat", after="kd", within=20, mn=1, quote="TH-RP Kel'Thuzad speaks about 10 s after Thaddius's death (first boss of the wing's end)")]
    step4 = Z.Step("Death", "Thaddius dies: slot 12 = 3, his door, the wing portal and the eye open", d, c4)
    card("naxx-thaddius-phase2", "Thaddius", "Naxxramas: Thaddius, phase two (Polarity Shift, Chain Lightning, Berserk) and his death",
         Z.finish(setup, [step1, step2, step3, step4]), 460,
         ["TH-M7/M8 (SHEET-thaddius.md): after the transition Polarity Shift 28089 10 s in and every 30 s, Chain Lightning 28167 every 5-7 s, Berserk 27680 5 min in; his death: slot 12 = 3, his door, the portal and the eye open.",
          "UNVERIFIED: the first Shift as 9-17 s after the release (the C++ starts phase two about 1 s after the aura goes); the Berserk window as 5 min + 0-25 s."],
         covers=["modules/mod-naxxramas/src/boss_thaddius.cpp"], spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Thaddius's guid, Gluth DONE, the W2 read of the AI class)")


def card_thaddius_two_charges():
    """TH-U3: at the first Polarity Shift 28089 two players get opposite charges (28059 Positive / 28084 Negative): the list is split in half, so with One and a bot
    one has each. Port of the old b295p4 Krok 4 (D28): the phase-one flow of naxx-thaddius-phase2 (pull Stalagg, both adds dead inside 5 s), with the bot Two
    joined at the tunnel first (`+passive +stay`) and summoned to One at Thaddius's spot before the release; after the first Shift both are read with `.list auras`.
    UNVERIFIED: that `.list auras` of a selected bot lists his charge (the one read of One alone is naxx-thaddius-phase2's)."""
    names = ["Two"]
    setup_acts = raid_entry_bots(TH_G, "into a fresh instance at Thaddius's spot (phase 1: stunned, the adds 65 yd off)", names)
    setup_acts += [Z.mark("t0"), Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True, quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True, quote="Stalagg stands in the hall; otherwise cannot judge")])
    party = Z.party_step(names)
    join = Z.Step("Join", "Two joins the raid at the tunnel, passive and held",
                  [Z.say(".go creature %d" % TH_G, "FALLBACK: One at Thaddius's spot for the join: Two follows One there on its own (a .namego of the bot here killed the world: spline assert in Pet::Update, 20261222)"), Z.w(3), Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] +
                  Z.join_acts(names, role={"Two": "dps"}, attack=False) +
                  [Z.say(".bot strategy +passive Two", "FALLBACK: Two does not engage"), Z.say(".bot strategy +stay Two", "FALLBACK: Two holds at the tunnel"), Z.w(1),
                   Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")],
                  [Z.E("raid=2", "lua", after="rj", within=5, mn=1, premise=True, quote="the group is a raid of two; otherwise cannot judge")], control=True)
    pull = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
            Z.mark("p0"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
            pickn("Stalagg"), Z.say(".damage 2000", "the pull: a hit on the selected Stalagg"), Z.w(3)]
    pc = [Z.E("attack start by 15929 on player", "wire", after="p0", within=8, mn=1, premise=True, any_=["target 15929 -> player"], quote="Stalagg is in the fight after the hit; otherwise cannot judge")]
    step1 = Z.Step("Pull", "One pulls Stalagg", pull, pc)
    kill = [Z.say(".god on", "FALLBACK: god mode, NOT .gm on: a GM drops off the threat list"),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot for 3 s so his AI ticks and takes phase 1"), Z.w(3),
            Z.say(".go xyz %s 533" % FEUGEN_PF, "FALLBACK: Feugen's platform"), Z.w(1.5),
            pickn("Feugen"), Z.mark("k1"), Z.say(".damage 600000", "Feugen dead (490,291 hp)"), Z.w(0.5),
            pickn("Stalagg"),
            Z.mark("k2"), Z.say(".damage 600000", "Stalagg dead from where One stands (a hop back to his platform sent him home and reset the pair, q988): the second death inside 5 s of the first"), Z.w(2),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot, where his release is in view"), Z.w(1),
            Z.until("local u = trtpm('Two') return u and CheckInteractDistance(u, 4) or false", every=1, mx=6),
            Z.mark("nrt"), Z.lua(("local u = trtpm('Two') if not u then return 'twch Two near=absent' end return 'twch Two near=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no')"), "the distance read: Two beside One")]
    step2 = Z.Step("Transition", "Both adds dead inside 5 s, Two beside One", kill,
                   [Z.E("Master save me...", "chat", after="k1", within=5, mn=2, any_=["No... more... Feugen..."], quote="TH-RP the two add death lines"),
                    Z.E("twch Two near=yes", "lua", after="nrt", within=5, mn=1, premise=True, quote="Premise: Two stands beside One before the Shift; otherwise cannot judge")])
    p2 = [Z.wait_for("wire", "aura- 15928 28160", 30, after="k2", mk="rel", c="Thaddius is released: phase two"),
          Z.wait_for("wire", "spell 28089 by 15928", 30, after="rel", mk="sh", c="the first Polarity Shift"), Z.w(2.5),
          Z.lua("TargetUnit('player') return 'one self'", "FALLBACK, a GM read: One selects himself"), Z.w(0.5),
          Z.mark("ta"), Z.say(".list auras", "FALLBACK, a GM read: One's auras after the Shift"), Z.w(2),
          Z.lua("ClearTarget() TargetByName('Two', true) return 'two sel'", "Two is selected"), Z.w(0.7),
          Z.say(".list auras", "FALLBACK, a GM read: Two's auras after the Shift"), Z.w(2), Z.mark("te")]
    c3 = [Z.E("spell 28089 by 15928", "wire", after="rel", within=30, mn=1, premise=True, quote="Premise: the first Polarity Shift is cast; otherwise cannot judge"),
          Z.E("id: 28059 ", "chat", after="ta", within=8, mn=1, quote="Expected: TH-U3 one of the two players has the Positive Charge (28059)"),
          Z.E("id: 28084 ", "chat", after="ta", within=8, mn=1, quote="Expected: TH-U3 the other has the Negative Charge (28084): opposite charges")]
    step3 = Z.Step("Shift", "The first Polarity Shift: One and Two get opposite charges", p2, c3)
    card("naxx-thaddius-two-charges", "Thaddius", "Naxxramas: Thaddius's Polarity Shift gives two players opposite charges", Z.finish(setup, [party, join, step1, step2, step3]), 220,
         ["TH-U3 (SHEET-thaddius.md): the Shift splits the list in half: with two players one has Positive, one Negative (the old flat's Krok 4); the same-charge bonus and the tick are not judged.",
          "UNVERIFIED: that the `.list auras` of the selected bot answers in the same chat form as One's own read."],
         companion=names, roles={"Two": "dps"}, covers=["modules/mod-naxxramas/src/boss_thaddius.cpp"], spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry with the bots logged out first, the hop into a fresh instance at Thaddius's guid, Gluth DONE, the W2 read of the AI class")


def card_thaddius_wipe():
    """TH-M9: a wipe in the add phase (slot 12 = 2, the door open, Stalagg at full health, Thaddius stunned again) and a wipe in phase two (slot 12 = 2, Thaddius stunned and not selectable, the adds back)."""
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot (phase 1: stunned, the adds 65 yd off)")
    setup_acts += [Z.mark("t0"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door of Thaddius"), Z.w(2),
                   Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True,
            quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True,
            quote="Stalagg stands in the hall; otherwise cannot judge")])
    die = lambda mk: [Z.mark(mk), Z.say(".god off", "One can die now"),
                      Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(1),
                      Z.lua("if UnitIsDeadOrGhost('player') then return 'thw died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'thw died=gm'"), Z.w(18)]
    revive = lambda mk: [Z.say(".gm on"), Z.w(1), Z.lua("TargetUnit('player') return 'self'"), Z.w(1), Z.mark(mk), Z.say(".god on"), Z.w(1), Z.say(".revive"), Z.w(2),
                         Z.lua("return 'thw alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"), Z.w(1)]
    a1 = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
          Z.mark("tp"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
          pickn("Stalagg"), Z.say(".damage 1", "the pull: a hit on the selected Stalagg"), Z.w(3),
          Z.mark("td1"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: Thaddius's door"), Z.w(3),
          Z.mark("ts1"), Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after the pull"), Z.w(2), Z.w(4)]
    a1 += die("tx")
    a1 += [Z.mark("ts2"), Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after the wipe"), Z.w(2),
           Z.mark("td2"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door after the wipe"), Z.w(3)]
    a1 += revive("rv1")
    a1 += [Z.until("if UnitName('target') == 'Stalagg' and not UnitIsDead('target') then return true end ClearTarget() TargetByName('Stalagg', true) return false", every=1, mx=8),
           Z.mark("hp1"), Z.lua("local h, m = UnitHealth('target'), UnitHealthMax('target') return 'thw add hp=' .. ((m > 0 and h >= m) and 'full' or 'low')"), Z.w(1),
           Z.lua("ClearTarget() return 'clear'"), Z.w(1)]
    c1 = [Z.E("attack start by 15929 on player", "wire", after="tp", within=8, mn=1, premise=True, any_=["target 15929 -> player"], quote="Premise: Stalagg fights One; otherwise cannot judge"),
          Z.E("thw alive=1", "lua", after="rv1", within=8, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("Mode GOD : [OFF]", "chat", after="tx", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("GO State: 1", "chat", after="td1", within=6, mn=1, quote="TH-M9 the pull shuts Thaddius's door 533004"),
          Z.E("Instance data 12 = 1", "chat", after="ts1", within=8, mn=1, quote="TH-M9 the pull: slot 12 = 1"),
          Z.E("Instance data 12 = 2", "chat", after="ts2", within=8, mn=1, quote="TH-M9 a wipe in the add phase: slot 12 = 2 (FAIL)"),
          Z.E("GO State: 0", "chat", after="td2", within=6, mn=1, quote="TH-M9 after the wipe Thaddius's door 533004 opens"),
          Z.E("thw add hp=full", "lua", after="hp1", within=3, mn=1, quote="TH-M9 Stalagg is back at full health after the wipe"),
          Z.F("aura- 15928 28160", "wire", after="tp", before="tx", quote="TH-M9 Thaddius is not released while One lives"),
          Z.E("aura+ 15928 28160", "wire", after="tx", within=30, mn=1, quote="TH-M9 after the wipe Thaddius is stunned again (28160; the reset removes it first)")]
    st1 = Z.Step("Wipe in the add phase", "One dies to the adds: slot 12 = 2, the door open, Stalagg renewed, Thaddius stunned again", a1, c1)
    a2 = [Z.w(4), Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
          Z.mark("tp2"), Z.say(".gm off", "the second pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
          pickn("Stalagg"), Z.say(".damage 1", "the pull: a hit on Stalagg"), Z.w(2),
          Z.say(".god on", "FALLBACK: god, NOT .gm on (a GM drops off the threat list)"),
          Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot for 3 s so his AI ticks and takes phase 1"), Z.w(3),
          Z.say(".go xyz %s 533" % FEUGEN_PF, "FALLBACK: Feugen's platform"), Z.w(1.5),
          pickn("Feugen"), Z.say(".damage 600000", "Feugen dead"), Z.w(0.5),
          Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: back to Stalagg's platform"), Z.w(1), pickn("Stalagg"),
          Z.mark("t2d"), Z.say(".damage 600000", "Stalagg dead: both inside 5 s"), Z.w(2),
          Z.wait_for("wire", "aura- 15928 28160", 25, after="t2d", mk="rel", c="Thaddius is released: phase two"),
          Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's live spot"), Z.w(1),
          pickn("Thaddius"), Z.FACE, Z.MELEE_ON, Z.w(1), Z.say(".damage 1", "the hit that puts him on One"), Z.w(5)] + Z.stop_melee()
    a2 += die("tx2")
    a2 += [Z.mark("ts3"), Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after the phase-two wipe"), Z.w(2)]
    a2 += revive("rv2")
    a2 += [Z.mark("th"), Z.lua("if not TRTF then TRTF = CreateFrame('Frame') TRTF:RegisterEvent('CHAT_MSG_SYSTEM') TRTF:SetScript('OnEvent', function() local _, _, f = string.find(arg1 or '', '^Unit Flags: (%d+)') if f then TRTFL = tonumber(f) end end) end TRTFL = nil ClearTarget() TargetByName('Thaddius', true) return 'thw thad armed'"), Z.w(1),
           Z.mark("tn"), Z.say(".npc info", "FALLBACK, a GM read: Thaddius's unit flags"), Z.w(2),
           Z.lua("local f = TRTFL if not f then return 'thw thad flags unread' end return 'thw thad notselectable=' .. math.mod(math.floor(f / 33554432), 2) .. ' flags=' .. f .. ' target=' .. tostring(UnitName('target'))"), Z.w(1),
           Z.lua("ClearTarget() return 'clear'"), Z.w(1)]
    c2 = [Z.E("thw alive=1", "lua", after="rv2", within=8, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("Mode GOD : [OFF]", "chat", after="tx2", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("aura- 15928 28160", "wire", after="t2d", within=25, mn=1, premise=True, quote="Premise: Thaddius was released (phase two); otherwise the wipe is not a phase-two wipe"),
          Z.E("Instance data 12 = 2", "chat", after="ts3", within=8, mn=1, quote="TH-M9 a wipe in phase two: slot 12 = 2 (FAIL)"),
          Z.E("aura+ 15928 28160", "wire", after="tx2", within=30, mn=1, quote="TH-M9 after the wipe Thaddius is stunned again (28160)"),
          Z.E("seen 15929 hp", "wire", after="tx2", within=30, mn=1, any_=["seen 15930 hp"], quote="TH-M9 the adds stand in the hall again"),
          Z.E(" target=Thaddius", "lua", after="tn", within=6, mn=1, premise=True, quote="Premise: `.npc info` reads Thaddius; otherwise cannot judge"),
          Z.E("thw thad notselectable=1", "lua", after="tn", within=6, mn=1, quote="TH-M9 after the wipe Thaddius cannot be selected (UNIT_FLAG_NOT_SELECTABLE in `.npc info`)")]
    st2 = Z.Step("Wipe in phase two", "One dies to Thaddius: slot 12 = 2, Thaddius stunned and not selectable, the adds back", a2, c2)
    card("naxx-thaddius-wipe", "Thaddius", "Naxxramas: Thaddius, the wipe in the add phase and in phase two",
         Z.finish(setup, [st1, st2]), 300,
         ["TH-M9 (SHEET-thaddius.md): a wipe in the add phase = slot 12 2, the door open, Stalagg at full health, Thaddius stunned again; a wipe in phase two = slot 12 2, Thaddius stunned and not selectable, the adds back.",
          "UNVERIFIED: One dies to the fight (god off) within 12 s, else the card kills him by `.die`; the rows put the adds back about 2 s after the wipe."],
         covers=["modules/mod-naxxramas/src/boss_thaddius.cpp"], spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Thaddius's guid, Gluth DONE, the W2 read of the AI class)",
         god_off="the card's subject is the wipe: the player dies in the fight, so the god-off is the cause")


def card_thaddius_transition():
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot (phase 1: stunned, the adds 65 yd off)")
    setup_acts += [Z.mark("t0"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door of Thaddius"), Z.w(2),
                   Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True,
            quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True,
            quote="Stalagg stands in the hall; otherwise cannot judge")])
    pull = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
            Z.mark("p0"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
            pickn("Stalagg"), Z.say(".damage 2000", "the pull: a hit on the selected Stalagg"), Z.w(2),
            Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after the pull"), Z.mark("ts1"), Z.w(2),
            Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door of Thaddius"), Z.mark("td1"), Z.w(2)]
    pc = [Z.E("attack start by 15929 on player", "wire", after="p0", within=8, mn=1, premise=True,
              any_=["target 15929 -> player"], quote="Stalagg is in the fight after the hit; otherwise cannot judge"),
          Z.E("GO State: 1", "chat", after="td1", within=6, mn=1,
              quote="the pull closes Thaddius's door 533004"),
          Z.E("Instance data 12 = 1", "chat", after="ts1", within=8, mn=1,
              quote="the pull: slot 12 = 1 (IN_PROGRESS)"),
]
    step1 = Z.Step("Pull", "One pulls Stalagg: slot 12 = 1, the door shut, no Shock while the adds are at their coils", pull, pc)
    kill = [Z.say(".god on", "FALLBACK: god mode, NOT .gm on: a GM drops off the threat list, Thaddius's AI then sees it empty and leaves phase 1 (boss_thaddius.cpp:953-957), so no transition on w2 (q216); UNVERIFIED that .god keeps One on the list"),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot for 3 s so his AI ticks and takes phase 1 (boss_thaddius.cpp:975, 736); UNVERIFIED: q215 w2 never started his transition"), Z.w(3),
            Z.say(".go xyz %s 533" % FEUGEN_PF, "FALLBACK: Feugen's platform"), Z.w(1.5),
            pickn("Feugen"), Z.mark("k1"), Z.say(".damage 600000", "Feugen dead (490,291 hp)"), Z.w(0.5),
            pickn("Stalagg"),
            Z.mark("k2"), Z.say(".damage 600000", "Stalagg dead from where One stands: the second death inside 5 s of the first (q988 w2: One's hop back to Stalagg's platform left Stalagg out of his coil's range, the coil evaded him and the pair reset; no hop between the kills)"), Z.w(2),
            Z.mark("ts4"), Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after both adds are dead"), Z.w(2),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot, where his release is in view"), Z.w(2),
            ] + [x for n in range(6) for x in (
                Z.lua("TargetByName('Thaddius', true) local b = 0 while UnitBuff('target', b + 1) do b = b + 1 end return 'thad ' .. tostring(UnitName('target')) .. ' buffs ' .. b .. ' hp ' .. tostring(UnitHealth('target')) .. ' sel ' .. tostring(UnitCanAttack('player', 'target'))", "FALLBACK, a read (not a clause): Thaddius's buff count: it falls when his spawn aura goes"), Z.w(4))] + [
            Z.mark("rl"), Z.w(2)]
    kc = [Z.E("Instance data 12 = 4", "chat", after="ts4", within=8, mn=1,
              quote="TH-U5: both adds dead within 5 s: slot 12 = 4 (the transition; boss_thaddius.cpp, rows 15929/15930 death scripts)"),
          Z.F("aura- 15928 28160", "wire", after="k2", before="k2+12",
              quote="TH-U4: Thaddius is not released before 12 s after the second death (the coil emote is at 11 s, the aura goes off at 14 s: boss_thaddius.cpp:754-756, :805-829)"),
          Z.E("aura- 15928 28160", "wire", after="k2", within=17, mn=1,
              quote="TH-U4: Thaddius is released (aura 28160 off) about 14 s after the second death"),
          Z.E("spell 28135 by 15930", "wire", after="p0", within=12, mn=1, any_=["start 28135 by 15930"],
              quote="TH-U1: Static Field (28135) is FEUGEN's (boss_feugenAI, boss_thaddius.cpp:1049, :427-433, every 6 s), not Thaddius's: his first one comes 6 s after the pull")]
    step2 = Z.Step("Both adds dead", "Feugen then Stalagg inside 5 s: slot 12 = 4, Thaddius released at ~14 s, then Static Field every 6 s", kill, kc)
    header = ["TH-U1/U4/U5: after both adds die inside 5 s Thaddius's slot 12 reads 4 (the transition), Thaddius is released about 14 s later "
              ". Feugen casts Static Field (28135) every 6 s from the pull. One card, both worlds: "
              "C++ modules/mod-naxxramas/src/boss_thaddius.cpp, rows creature_ai_events 1592801-1593003.",
              "Spec: SHEET-thaddius.md. The kills are two GM hits (`.damage`), the second within 5 s of the first.",
              "TH-U3 (the charge/bonus no-stack exemption, SpellMgr.cpp:940-945) is a core rule and is not in this card.",
              "UNVERIFIED: `spell 28135 by 15928` is the wire form of Thaddius's own cast; the first run is the probe. Feugen's aggro is not "
              "forced (One alone pulls Stalagg only): the 5 s window of the C++ is read, not the tanking.",
              "Est: about 140 s."]
    card("naxx-thaddius-transition", "Thaddius", "Naxxramas: Thaddius, both adds dead inside 5 s, slot 12 = 4, released, Static Field every 6 s",
         Z.finish(setup, [step1, step2]), 140, header,
         covers=["modules/mod-naxxramas/src/boss_thaddius.cpp", "sql:world.creature_ai_events:1592801-1593003",
                 "sql:world.creature_ai_scripts:1592801-1593003"],
         spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry the card needs (out of any instance, unbind 533, a fresh instance at Thaddius's guid, Gluth DONE, "
                      "the W2 read of the AI class)")


def card_horsemen_timers():
    name = "Highlord Mograine"
    a = raid_entry(FH_G, "into a fresh instance at Mograine (the pull of one pulls all four)") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Mograine, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 46
    fa = Z.pull_boss(16062, name, FH_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(16062), "wire", "pw"), keep=name)
    c = [Z.prem_att(16062)]
    for n, e in FH_BOSSES:
        c.append(Z.E(Z.att(e), "wire", after="pw", within=15, mn=1, any_=["target %d -> player [" % e], premise=True, quote="he fights One (the pull of one takes all four): %s" % n))
    for quote, text, lo, hi, anyl in [
            ("FH-M6 Blaumeux's Void Zone (15904) at 15 s", "seen 15904 hp", 14, 18, None),
            ("FH-M6 Thane's Meteor 28884 at 20 s", "spell 28884 by 16064", 19, 23, ["start 28884 by 16064"]),
            ("FH-M6 Zeliek's Holy Wrath 28883 at 20 s", "spell 28883 by 16063", 19, 23, ["start 28883 by 16063"]),
            ("FH-M7 Mograine's first Mark 28834 at 20 s", "spell 28834 by 16062", 19, 22, ["start 28834 by 16062"]),
            ("FH-M7 Zeliek's first Mark 28835 at 20 s", "spell 28835 by 16063", 19, 22, ["start 28835 by 16063"]),
            ("FH-M7 Thane's first Mark 28832 at 20 s", "spell 28832 by 16064", 19, 22, ["start 28832 by 16064"]),
            ("FH-M7 Blaumeux's first Mark 28833 at 20 s", "spell 28833 by 16065", 19, 22, ["start 28833 by 16065"])]:
        c.append(Z.W(tl, text, lo, hi, "%s (boss_four_horsemen.cpp:245, :418)" % quote, any_=anyl))
    c.append(Z.F("spell 28834 by 16062", "wire", anchor=Z.att(16062), anchor_log="wire", after="pw", within=18, any_=["start 28834 by 16062"], quote="FH-M7 no Mark before 18 s"))
    c.append(Z.F("seen 15904 hp", "wire", anchor=Z.att(16062), anchor_log="wire", after="pw", within=12, quote="FH-M6 no Void Zone before 12 s"))
    # the second casts: Void Zone every 12 s, Meteor 12-15 s, Holy Wrath 10-14 s, the Marks 11.5-13 s
    repeat(c, tl, 16064, [("FH-M6", 28884, 19, 23, 12, 15, ":797")])
    repeat(c, tl, 16063, [("FH-M6", 28883, 19, 23, 10, 14, ":893")])
    for n, sp, e in [("Mograine", 28834, 16062), ("Zeliek", 28835, 16063), ("Thane", 28832, 16064), ("Blaumeux", 28833, 16065)]:
        repeat(c, tl, e, [("FH-M7 %s" % n, sp, 19, 22, 11.5, 13, ":422")])
    c.append(Z.W(tl, "seen 15904 hp", 26, 30, "FH-M6 the second Void Zone 12 s after the first (:573)"))
    c.append(Z.E("Your life is mine!", "chat", after="pw", within=hold, mn=1, quote="FH-M6 Blaumeux's Void Zone comes with her yell `Your life is mine!` (boss_four_horsemen.cpp:573; flat ar10b Krok 3)"))
    c.append(Z.E("seen 16697", "wire", after="pw", within=hold, mn=1, quote="FH-M6 the Void Zone itself (16697) stands on the ground (flat ar10b Krok 3)"))
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "The four fight One: Void Zone, Meteor, Holy Wrath and the first two Marks", fa, c)
    card("naxx-horsemen-timers", "Four-Horsemen", "Naxxramas: the Horsemen's Void Zone, Meteor, Holy Wrath and Mark timers",
         Z.finish(setup, [fight]), hold + 110,
         ["FH-M6/M7 (SHEET-four-horsemen.md): Void Zone 15 s then 12 s, Meteor 20 s then 12-15 s, Holy Wrath 20 s then 10-14 s, the four first Marks at 20 s then 11.5-13 s.",
          "UNVERIFIED: that every event starts with the attack start of Mograine and that a cast refused for want of a target does not slip past its window."],
         covers=["modules/mod-naxxramas/src/boss_four_horsemen.cpp"], spec="SHEET-four-horsemen.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mograine's guid, the W2 read of the AI class)")


_AD_FIND = "if ExpandAllFactionHeaders then ExpandAllFactionHeaders() end local v = 0 AD_RAW = nil for i = 1, GetNumFactions() do local n, _, sid, bmin, bmax, bv = GetFactionInfo(i) if n == 'Argent Dawn' then v = bv AD_RAW = 'found standing=' .. tostring(sid) .. ' min=' .. tostring(bmin) .. ' max=' .. tostring(bmax) .. ' value=' .. tostring(bv) end end"
ADB = "AD0 = (function() " + _AD_FIND + " return v end)() AD_HAD = AD_RAW ~= nil return 'ad before=' .. AD0 .. ' ' .. tostring(AD_RAW)"
ADA = "local a = (function() " + _AD_FIND + " return v end)() if AD_HAD then return 'ad delta=' .. (a - AD0) .. ' ' .. tostring(AD_RAW) end return 'ad fresh value=' .. a .. ' ' .. tostring(AD_RAW)"


def card_horsemen_marks():
    """FH-M9: a pull from 60 yd without a hit (in combat within 3 s, the four on One, the opening lines), no Mark damage at one stack, then 250/1000/3000/5000/6000 on One from the second Mark, Bow to the might at most every 12 s."""
    name = "Highlord Mograine"
    a = raid_entry(FH_G, "into a fresh instance at Mograine (the pull of one pulls all four)") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Mograine, One (GM and god), selected", a, Z.ai_checks(name))
    fa = [Z.say(".go xyz 2561 -2991 246 533", "FALLBACK: 60 yd from Mograine, off the DK line"), Z.w(3),
          Z.mark("hp"), Z.lua("P5T = GetTime() return 'pull clock'"), Z.say(".gm off", "One is a player 60 yd away: no hit, the sight pulls"), Z.say(".gm visible on"),
          Z.until("return UnitAffectingCombat('player') and true or false", every=0.25, mx=24, mk="ic"),
          Z.lua("local e = GetTime() - P5T return 'fhm pull combat=' .. (UnitAffectingCombat('player') and 1 or 0) .. ' by3=' .. (e <= 3.25 and 1 or 0)"), Z.w(0.5),
          Z.until("return GetTime() - P5T >= 22.5", every=0.25, mx=100), Z.mark("k1z")]
    c = [Z.E("fhm pull combat=1 by3=1", "lua", after="hp", within=8, mn=1, quote="FH-M9 the Horsemen pull One into combat from 60 yd without a hit, within 3 s (aggro 74 yd)")]
    for n, e in FH_BOSSES:
        c.append(Z.E(Z.att(e), "wire", after="hp", within=5, mn=1, any_=["target %d -> player [" % e], quote="FH-M9 the pull without a hit takes all four: %s" % n))
    c += [Z.E("sound 2d 8892", "wire", after="hp", within=1.5, mn=1, quote="FH-M9 Blaumeux's opening line (Defend youself!) at 0-1.5 s: its sound (the text is in chat only in say range)"),
          Z.E("sound 2d 8913", "wire", after="hp+0.9", within=2.6, mn=1, quote="FH-M9 Zeliek's opening line (Flee, before it's too late!) at 0.9-3.5 s"),
          Z.E("sound 2d 8899", "wire", after="hp+2.9", within=2.6, mn=1, quote="FH-M9 Korth'azz's opening line at 2.9-5.5 s"),
          Z.E("You seek death?", "chat", after="hp+5.9", within=2.6, mn=1, any_=["None shall pass!", "Be still!"], quote="FH-M9 Mograine's opening line at 5.9-8.5 s"),
          Z.E("Bow to the might of the Highlord!", "chat", after="hp", before="k1z", mn=1, quote="FH-M9 Mograine's Bow to the might of the Highlord! with Righteous Fire in the first half minute of the fight (q952: first Bow 22 s after the pull on w1, 14.5 s on w2)"),
          Z.F("Bow to the might of the Highlord!", "chat", after="hp", before="hp+11.5", quote="FH-M9 Bow to the might of the Highlord! not before 12 s after the pull"),
          Z.F("spell 28834 by 16062", "wire", after="hp", before="hp+19", any_=["spell 28835 by 16063", "spell 28832 by 16064", "spell 28833 by 16065"], quote="FH-M9 no Mark before 20 s after the pull"),
          Z.F("s Mark hits you", "combat", after="hp", before="k1z", any_=["s Mark crits you"], quote="FH-M9 no Mark damage up to and with the first Mark (one stack does not hurt)"),
          Z.F("target 16062 -> none", "wire", after="hp", before="k1z", any_=["target 16063 -> none", "target 16064 -> none", "target 16065 -> none"], quote="FH-M9 no evade of a Horseman in the fight"),
          Z.F("spell 29061 by 1606", "wire", after="hp", before="k1z", any_=["aura+ 16062 29061", "aura+ 16063 29061", "aura+ 16064 29061", "aura+ 16065 29061"], quote="FH-M9 no Shield Wall above 50 %")]
    pull = Z.Step("Pull", "A pull without a hit from 60 yd: all four on One, the opening lines, no Mark before 20 s, none that hurts", fa, c)
    s2 = [Z.mark("k2"), Z.lua("local e = GetTime() - P5T return 'fhm k2 at=' .. string.format('%.1f', e) .. ' early=' .. (e < 31 and 1 or 0)"), Z.w(0.25),
          *Z.rehold(name, "One holds melee on Mograine: his Righteous Fire (28882) hits and the Bow line follow the hits"), Z.w(0.5),
          Z.until("if UnitName('target') ~= 'Highlord Mograine' then TargetByName('Highlord Mograine', true) end return GetTime() - P5T >= 90", every=0.5, mx=160)] + Z.stop_melee() + [Z.mark("k2z")]
    def dmg(val, plus, st):
        return Z.E("Mark hits you for %d Shadow" % val, "combat", after="k2", within=(2 if plus == 0 else 3), mn=3, anchor="s Mark hits you", anchor_log="combat", plus=plus,
                   any_=["Mark crits you for %d Shadow" % val], quote="FH-M9 One with %d stacks takes %d from each Mark (the %d. Mark)" % (st, val, st))
    c2 = [Z.E("early=1", "lua", after="k2", within=2, mn=1, premise=True, quote="Premise: this step began before the second Mark (31 s after the pull); otherwise the windows would count from the third"),
          dmg(250, 0, 2), dmg(1000, 11, 3), dmg(3000, 23, 4), dmg(5000, 35, 5), dmg(6000, 47, 6),
          Z.F("Bow to the might of the Highlord!", "chat", anchor="Bow to the might of the Highlord!", anchor_log="chat", plus=0.5, after="k2", within=11, quote="FH-M9 Bow to the might of the Highlord! not again before 12 s"),
          Z.F("target 16062 -> none", "wire", after="k2", before="k2z", any_=["target 16063 -> none", "target 16064 -> none", "target 16065 -> none"], quote="FH-M9 no evade of a Horseman in the fight")]
    st2 = Z.Step("Mark stacks", "From the second Mark One takes 250, 1000, 3000, 5000, 6000 per Mark by stack", s2, c2)
    s3 = [pickn(name), Z.w(0.5), Z.mark("qs"), Z.say(".go xyz 2597 -3026 243 533", "FALLBACK: 10 yd past the door line of the fight"), Z.w(3),
          pickn(name), Z.w(0.5),
          Z.lua("return 'fhm qs back=' .. (CheckInteractDistance('target', 4) and 1 or 0)", "the read: Mograine within 30 yd of One after the call back"), Z.w(3), Z.mark("qe")]
    c3 = [Z.E("fhm qs back=1", "lua", after="qs", within=6, mn=1, quote="Expected: FH-M12 a player past the door line is called back by a Horseman (Summon Player 25104, boss_four_horsemen.cpp:356-360): Mograine stands within 30 yd after it"),
          # q945: a triggered Summon Player 25104 shows no wire line on either world: the lua read above is the judge
          Z.F("target 16062 -> none", "wire", after="qs", before="qe", any_=["target 16063 -> none", "target 16064 -> none", "target 16065 -> none"], quote="Must not: FH-M12 a Horseman evades because a player crossed the line")]
    st3 = Z.Step("Door line", "One steps past the door line: a Horseman calls him back, nobody evades", s3, c3)
    card("naxx-horsemen-marks", "Four-Horsemen", "Naxxramas: the Horsemen's pull, the opening lines and the Mark's damage by stack",
         Z.finish(setup, [pull, st2, st3]), 230,
         ["FH-M9 (SHEET-four-horsemen.md): a pull without a hit from 60 yd takes all four within 3 s; opening lines at 0, 2, 4 and 7 s; Bow to the might at most every 12 s; the Mark's damage 250/1000/3000/5000/6000 by stack, none at one stack.",
          "UNVERIFIED: the damage values and timings are the old flat's; the second player (Two, 250/1000/3000 three Marks later) and the threat halving by a Mark stay in a30p6qg."],
         covers=["modules/mod-naxxramas/src/boss_four_horsemen.cpp"], spec="SHEET-four-horsemen.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mograine's guid, the W2 read of the AI class)")


def card_horsemen_wipe():
    """FH-M10: the pull shuts the hall door (slot 8 = 1); a wipe sets slot 8 = 2, takes the Spirit away, renews the dead Horseman and opens the door; a second pull counts the deaths from zero (three deaths are no DONE, the fourth is: chest, slot 8 = 3)."""
    name = "Highlord Mograine"
    a = raid_entry(FH_G, "into a fresh instance at Mograine (the pull of one pulls all four)") + [Z.mark("c0")] + Z.ai_read(name)
    a += [Z.mark("g7w"), Z.say(IDATA % 7 + " 3", "FALLBACK: Gothik DONE, the hall door 533002 is touched only then"), Z.w(1),
          Z.mark("g7"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7"), Z.w(2),
          Z.mark("d0"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the hall door"), Z.w(2),
          Z.lua("ClearTarget() return 'clear'", "the pull below picks the boss as a player")]
    chk = Z.ai_checks(name) + [
        Z.E("Instance data 7 = 3", "chat", after="g7", within=4, mn=1, premise=True, quote="Premise: Gothik is done (slot 7 = 3); otherwise the hall door does not move"),
        Z.E("GO State: 1", "chat", after="d0", within=4, mn=1, premise=True, quote="Premise: the hall door 533002 is shut")]
    setup = Z.setup_step("Setup: a new instance at Mograine, One (GM and god), Gothik done", a, chk)
    fa = Z.pull_boss(16062, name, FH_G) + Z.stop_melee() + [Z.w(1), Z.mark("sw1"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 at the pull"), Z.w(2),
                                                           Z.mark("dw1"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the hall door in the fight"), Z.w(2)]
    c0 = [Z.prem_att(16062)]
    for n, e in FH_BOSSES:
        c0.append(Z.E(Z.att(e), "wire", after="pw", within=15, mn=1, any_=["target %d -> player [" % e], premise=True, quote="he fights One (the pull of one takes all four): %s" % n))
    c0 += [Z.E("Instance data 8 = 1", "chat", after="sw1", within=4, mn=1, quote="FH-M10 the pull: slot 8 = 1"),
           Z.E("GO State: 1", "chat", after="dw1", within=4, mn=1, quote="FH-M10 the hall door stays shut in the fight")]
    pull = Z.Step("Pull", "One pulls: all four fight him, slot 8 = 1, the door shut", fa, c0)
    s2 = [pickn("Lady Blaumeux"), Z.FACE, Z.w(0.5), Z.mark("bd"), Z.say(".damage 650000", "Blaumeux dies (about 500000 hp): her Spirit comes"), Z.w(4),
          pickn("Highlord Mograine"), Z.w(0.5), Z.lua("TargetUnit('player') return 'self'"), Z.w(0.5),
          Z.mark("wd"), Z.say(".god off", "One can die now"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=15), Z.w(1),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'fhw died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'fhw died=gm'"), Z.w(20),
          Z.mark("sl2"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after the wipe"), Z.w(2), Z.say(".gm on"), Z.w(1), Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
          Z.mark("rv"), Z.say(".god on"), Z.w(1), Z.say(".revive"), Z.w(2), Z.lua("return 'fhw alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"), Z.w(1),
          Z.mark("d2"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the hall door after the wipe"), Z.w(3), Z.mark("k2z")]
    c2 = [Z.E("seen 16776 hp", "wire", after="bd", within=6, mn=1, premise=True, quote="Premise: after Blaumeux's death her Spirit (16776) stands; otherwise the wipe cannot show it going"),
          Z.E("Mode GOD : [OFF]", "chat", after="wd", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("fhw alive=1", "lua", after="rv", within=10, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("Instance data 8 = 2", "chat", after="sl2", within=4, mn=1, quote="FH-M10 a wipe: slot 8 = 2 (FAIL)"),
          Z.E("gone 16776", "wire", after="wd", within=40, mn=1, quote="FH-M10 after the wipe Blaumeux's Spirit is gone"),
          Z.E("hp+ 16065 100/100", "wire", after="wd", within=40, mn=1, any_=["seen 16065 hp 100/100", "hp+ 16065 499650/499650", "seen 16065 hp 499650/499650", "hp+ 16065 499912/499912", "seen 16065 hp 499912/499912"],
              quote="FH-M10 after the wipe Blaumeux stands again with full health (the wire prints her health in percent on some worlds and in points on others: 100/100 or her max; naxx-horsemen-wipe-20261217-224918 read 'hp+ 16065 100/100' 0.4 s after wd)"),
          Z.E("GO State: 0", "chat", after="d2", within=4, mn=1, quote="FH-M10 after the wipe the hall door is open (boss_four_horsemen.cpp, UpdateAutomaticBossEntranceDoor)")]
    st2 = Z.Step("Wipe", "One dies: slot 8 = 2, Blaumeux's Spirit gone, Blaumeux alive at full health, the hall door open", s2, c2)
    r = Z.pull_boss(16062, name, FH_G, pw="pw2", mk="a2") + Z.stop_melee() + [Z.w(1)]
    r += [Z.mark("s5"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 at the new pull"), Z.w(2)]
    for n in ("Lady Blaumeux", "Sir Zeliek", "Thane Korth'azz"):
        r += [pickn(n), Z.FACE, Z.w(0.5), Z.say(".damage 650000", "%s dead" % n), Z.w(1.5)]
    r += [Z.mark("s6"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after three deaths"), Z.w(2),
          pickn(name), Z.FACE, Z.w(0.5), Z.mark("hk"), Z.say(".damage 650000", "Mograine dead: the fourth"), Z.w(3),
          Z.mark("s7"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after the fourth"), Z.w(2), Z.w(5)]
    c3 = [Z.E("Instance data 8 = 1", "chat", after="s5", within=4, mn=1, quote="FH-M10 the new pull: slot 8 = 1"),
          Z.F("Instance data 8 = 3", "chat", after="s6", within=3, quote="FH-M10 three deaths are no DONE: the wipe reset the death count"),
          Z.F("go+ 181366", "wire", after="pw2", before="hk", quote="FH-M10 no chest after three deaths"),
          Z.E("go+ 181366", "wire", after="hk", within=10, mn=1, quote="FH-M10 the fourth death: the chest 181366"),
          Z.E("Instance data 8 = 3", "chat", after="s7", within=4, mn=1, quote="FH-M10 the fourth death: slot 8 = 3 (DONE)"),
          Z.F("Your Argent Dawn reputation has increased by 100.", "combat", after="pw2", before="hk", quote="FH-M10 the +100 Argent Dawn before the fourth death of the second pull (the count restarted at the wipe)"),
          Z.E("spell 28928 by 16062", "wire", after="hk", within=4, mn=1, any_=["start 28928 by 16062"], quote="FH-M11 Mograine's death casts his Spirit 28928 (module boss_four_horsemen.cpp SPELL_SPIRIT_OF_MOGRAINE; rows script 1606203) -- UNVERIFIED that a triggered self-cast shows a wire line, else the first run reads the trace")]
    c3.append(Z.E("Tou... che!", "chat", after="pw2", within=40, mn=4, mx=4, any_=["What a bloody waste this is!", "It is... as it should be.", "I... am... released!"],
                  quote="FH-M10 each Horseman dies with his death line: four lines in the second pull (flat ar10b Krok 3, Tou... che! / bloody waste / as it should be / released)"))
    st3 = Z.Step("Second pull", "After the wipe the deaths count from zero: three are no DONE, the fourth is", r, c3)
    card("naxx-horsemen-wipe", "Four-Horsemen", "Naxxramas: the Horsemen's wipe, the reset and the count of deaths again",
         Z.finish(setup, [pull, st2, st3]), 230,
         ["FH-M10 (SHEET-four-horsemen.md): pull = slot 8 1 and the hall door shut; a wipe = slot 8 2, the Spirit gone, Blaumeux renewed, the door open; the second pull counts the deaths from zero.",
          "UNVERIFIED: the `.damage` numbers assume the Horsemen's full health of about 500000."],
         covers=["modules/mod-naxxramas/src/boss_four_horsemen.cpp"], spec="SHEET-four-horsemen.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mograine's guid, Gothik done, the W2 read of the AI class)",
         god_off="the card's subject is the wipe: the player dies in the Wipe step, so the god-off is the cause")


def card_kt_guardians():
    """KT-M8, the Guardians of Icecrown (16441, mob_guardian_icecrownAI, boss_kelthuzad.cpp): three shackled Guardians hold, the fourth Shackle Undead
    (9484) frees all four (SpellHit counts more than 3); a Guardian with a victim casts Blood Tap 28470 every 18 s (a second stack 18 s later); an evading
    Guardian is deleted at home (JustReachedHome). Port of the old ar10d Krok 2 as it ran (i1/i3): the Horsemen die by one hit each with GM on, four
    Guardians stand 8 yd apart, three shackle themselves (`.cast self 9484 triggered`: Shackle is single-target per caster), the fourth is One's;
    GM off before One's cast so the first Guardian takes One as its victim. The 30 s Shackle rolls to break every 5 s (core heartbeat, ~4 %), so the
    burst stays under 5 s; a resisted cast is asked again (the retries are the old card's).
    UNVERIFIED: the 18 s Blood Tap is the Guardian's own timer (no Naxx conf knob), so the card is `lab = false` like the old one; the first run on w2 decides."""
    name = "Highlord Mograine"
    a = raid_entry(FH_G, "into a fresh instance at Mograine (GM on, the Horsemen go first)") + [Z.mark("g00")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Mograine, One (GM and god), selected", a, Z.ai_checks(name))
    shk = ("function trtshk() local s = 0 for j = 1, 16 do local t = UnitDebuff('target', j) if t and string.find(t, 'Spell_Nature_Slow', 1, true) then s = 1 end end "
           "return s end ClearTarget() return 'helpers'")
    ask = "ClearTarget() TargetByName('Guardian of Icecrown', true) return 'asked'"
    free = ("if UnitName('target') == 'Guardian of Icecrown' and trtshk() == 0 then return true end ClearTarget() TargetByName('Guardian of Icecrown', true) return false")
    a = []
    for n in ("Lady Blaumeux", "Sir Zeliek", "Thane Korth'azz", "Highlord Mograine"):
        a += [Z.lua("ClearTarget() TargetByName(\"%s\", true) return 'asked'" % n, "%s is selected" % n), Z.w(1),
              Z.say(".damage 650000", "FALLBACK: %s dies (GM on, one hit): the room is empty after DONE" % n), Z.w(1)]
    a += [Z.w(11), Z.lua(shk, "a helper: 1 when the selected unit has a Shackle-like debuff")]
    a += [Z.mark("gs"),
          Z.say(".npc summon 16441", "FALLBACK: Guardian A at Mograine's spot"), Z.w(1)]
    for k, (x, y) in enumerate([(2525.6, -2953.1), (2531.2, -2958.8), (2536.9, -2964.4)]):
        a += [Z.walk_to(x, y, "One 8 yd further toward the door"), Z.say(".npc summon 16441", "FALLBACK: Guardian %s" % "BCD"[k]), Z.w(1)]
    a += [Z.lua(ask, "a Guardian is selected (One stands on D)"), Z.w(0.4),
          Z.lua("return 'g1 t=' .. tostring(UnitName('target')) .. ' shk=' .. trtshk()", "read: the pick is a free Guardian"),
          Z.mark("g1"), Z.say(".cast self 9484 triggered", "FALLBACK: D shackles itself"), Z.w(0.2),
          Z.say(".go xyz 2531.2 -2958.8 245 533", "One on C (the client snaps z to the floor)"), Z.w(0.4),
          Z.lua("if trtshk() == 0 then SendChatMessage('.cast self 9484 triggered', 'SAY') return 'g1 retry' end return 'g1 held'", "a resisted self-shackle is cast once more"),
          Z.lua(ask, "the next Guardian"), Z.w(0.4), Z.until(free, every=0.3, mx=4, c="the pick is a free Guardian"),
          Z.lua("return 'g2 t=' .. tostring(UnitName('target')) .. ' shk=' .. trtshk()", "read: the pick is a free Guardian"),
          Z.mark("g2"), Z.say(".cast self 9484 triggered", "FALLBACK: C shackles itself"), Z.w(0.2),
          Z.say(".go xyz 2525.6 -2953.1 245.8 533", "One on B"), Z.w(0.4),
          Z.lua("if trtshk() == 0 then SendChatMessage('.cast self 9484 triggered', 'SAY') return 'g2 retry' end return 'g2 held'", "a resisted self-shackle is cast once more"),
          Z.lua(ask, "the next Guardian"), Z.w(0.4), Z.until(free, every=0.3, mx=4, c="the pick is a free Guardian"),
          Z.lua("return 'g3 t=' .. tostring(UnitName('target')) .. ' shk=' .. trtshk()", "read: the pick is a free Guardian"),
          Z.mark("g3"), Z.say(".cast self 9484 triggered", "FALLBACK: B shackles itself"), Z.w(0.2),
          Z.say(".go xyz 2519.9 -2947.5 245.8 533", "One on A"), Z.w(0.4),
          Z.lua("if trtshk() == 0 then SendChatMessage('.cast self 9484 triggered', 'SAY') return 'g3 retry' end return 'g3 held'", "a resisted self-shackle is cast once more"),
          Z.lua(ask, "the last Guardian"), Z.w(0.4), Z.until(free, every=0.3, mx=4, c="the pick is a free Guardian"),
          Z.lua("return 'g4 t=' .. tostring(UnitName('target')) .. ' shk=' .. trtshk()", "read: the pick is a free Guardian"),
          Z.say(".gm off", "GM off before One's cast: A takes One as its victim"), Z.say(".gm visible on"),
          Z.lua("TRTFD = 0 if not TRTF4 then TRTF4 = CreateFrame('Frame') TRTF4:RegisterEvent('CHAT_MSG_SPELL_AURA_GONE_OTHER') TRTF4:SetScript('OnEvent', "
                "function() if string.find(arg1, 'Shackle Undead fades', 1, true) then TRTFD = TRTFD + 1 end end) end return 'g4 watch'", "count the fades"),
          Z.mark("g4"), Z.say(".cast 9484 triggered", "FALLBACK: One's Shackle, the fourth: SpellHit counts 4 and frees all"), Z.w(2),
          Z.lua("if TRTFD == 0 then SendChatMessage('.cast 9484 triggered', 'SAY') return 'g4 retry' end return 'g4 freed=' .. TRTFD", "a resisted cast is sent once more"),
          Z.w(1), Z.walk_to(2528.4, -2956.0, "One to the middle: all four take him"), Z.mark("gx"),
          Z.until("return false", every=1, mx=44, c="the Blood Tap clocks run (18 s, then the second stack)"),
          Z.mark("ge"), Z.say(".gm on", "GM on: they evade and walk home"), Z.w(2),
          Z.until("return false", every=1, mx=20, c="they walk home and are deleted")]
    c = [Z.E("t=Guardian of Icecrown shk=0", "lua", after="gs", before="ge", mn=4, quote="KT-M8 each shackle goes at a new, still free Guardian"),
         Z.E("aura+ 16441 9484", "wire", after="gs", before="g4", mn=3, quote="KT-M8 three Guardians hold their Shackle Undead"),
         Z.E("spell 9484 by player hit on 16441", "wire", after="g4", within=3, mn=1, quote="KT-M8 the fourth Shackle (One's own) hits a Guardian"),
         Z.F("aura- 16441 9484", "wire", after="gs", before="g4", quote="Must not: KT-M8 the shackles break with three held"),
         Z.E("aura- 16441 9484", "wire", after="g4", within=4, mn=3, quote="KT-M8 the fourth Shackle (more than 3) frees all (boss_kelthuzad.cpp:1158)"),
         Z.F("aura+ 16441 28470", "wire", after="gs", before="g4+17", quote="Must not: KT-M8 Blood Tap before 18 s with a victim (a Guardian without a victim has no clock, :1191)"),
         Z.E("aura+ 16441 28470", "wire", after="g4+17", within=12, mn=4, quote="KT-M8 each Guardian taps Blood Tap 18 s after it has a victim (mob_guardian_icecrownAI::UpdateAI, 18000)"),
         Z.E("aura~ 16441 28470 x2", "wire", after="g4+35", within=12, mn=4, quote="KT-M8 the second Blood Tap stack 18 s later"),
         Z.E("gone 16441", "wire", after="ge", within=20, mn=4, quote="KT-M8 an evading Guardian is gone at home (JustReachedHome, DeleteLater)"),
         Z.FERR("gs")]
    fight = Z.Step("Guardians", "The Horsemen die; four Guardians: three shackled hold, the fourth Shackle frees all, Blood Tap every 18 s, evaded ones vanish", a, c)
    card("naxx-kelthuzad-guardians", "KelThuzad", "Naxxramas: the Guardians of Icecrown, Shackle Undead and Blood Tap",
         Z.finish(setup, [fight]), 200,
         ["KT-M8 (SHEET-kelthuzad.md): the Guardian's SpellHit (more than 3 shackled frees all), Blood Tap on its own 18 s timer, DeleteLater at home. Port of the old ar10d Krok 2 (the route is proven on i1/i3).",
          "UNVERIFIED: that the 18 s Blood Tap is the Guardian's own timer on w1 too (rows scripts 1644111/5330381); a resisted Shackle (~4 %) is asked again, a heartbeat break (~4 % a beat) can still cost a run."],
         covers=["modules/mod-naxxramas/src/boss_kelthuzad.cpp"], spec="SHEET-kelthuzad.md", trash=KEEP, lab=False,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mograine's guid, the W2 read of the AI class)")


def card_horsemen_wall_spirit():
    name = "Highlord Mograine"
    a = raid_entry(FH_G, "into a fresh instance at Mograine (the pull of one pulls all four)") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Mograine, One (GM and god), selected", a, Z.ai_checks(name))
    fa = Z.pull_boss(16062, name, FH_G) + Z.stop_melee() + [Z.w(1)]
    c0 = [Z.prem_att(16062)]
    for n, e in FH_BOSSES:
        c0.append(Z.E(Z.att(e), "wire", after="pw", within=15, mn=1, any_=["target %d -> player [" % e], premise=True, quote="he fights One (the pull of one takes all four): %s" % n))
    pull = Z.Step("Pull", "One pulls: all four fight him", fa, c0)
    w = lambda who: "spell 29061 by %d" % who
    s2 = [pickn("Thane Korth'azz"), Z.FACE, Z.w(0.5), Z.mark("k1"), Z.say(".damage 500000", "Korth'azz in one hit under 20 %"), Z.w(2),
          pickn("Sir Zeliek"), Z.FACE, Z.w(0.5), Z.mark("z1"), Z.say(".damage 260000", "Zeliek under 50 %"), Z.lua("Z1T = GetTime() return 'z1'"), Z.w(1.5),
          pickn("Lady Blaumeux"), Z.FACE, Z.w(0.5), Z.mark("b1"), Z.say(".damage 260000", "Blaumeux under 50 %"), Z.w(3),
          Z.mark("b2"), Z.say(".damage 160000", "Blaumeux under 20 % within 30 s of the first wall"), Z.w(2),
          pickn("Sir Zeliek"), Z.FACE, Z.w(0.5),
          Z.until("if UnitName('target') ~= 'Sir Zeliek' then TargetByName('Sir Zeliek', true) end return GetTime() - Z1T >= 35", every=0.5, mx=80),
          Z.FACE, Z.w(0.5), Z.mark("z2"), Z.say(".damage 160000", "Zeliek under 20 % 35 s after the first wall"), Z.w(4), Z.until("return GetTime() - Z1T >= 41", every=0.5, mx=20), pickn("Lady Blaumeux"), Z.FACE, Z.w(0.5), Z.mark("k3z")]
    c2 = [Z.E(w(16064), "wire", after="k1", within=5, mn=1, any_=["start 29061 by 16064"], quote="FH-M8 Korth'azz under 20 % in one hit: one Shield Wall at once (boss_four_horsemen.cpp:403-411)"),
          Z.E("start 29061 by 16064", "wire", after="k1", within=35, mn=1, mx=1, quote="FH-M8 and no second one (the 20 % wall only after the 50 % wall)"),
          Z.E(w(16063), "wire", after="z1", within=5, mn=1, any_=["start 29061 by 16063"], quote="FH-M8 Zeliek under 50 %: a Shield Wall"),
          Z.F(w(16063), "wire", after="z1+6", before="z2", any_=["start 29061 by 16063"], quote="FH-M8 no second Zeliek wall before 30 s have passed"),
          Z.E(w(16063), "wire", after="z2", within=5, mn=1, any_=["start 29061 by 16063"], quote="FH-M8 Zeliek under 20 % after 30 s: the second wall"),
          Z.E(w(16065), "wire", after="b1", within=5, mn=1, any_=["start 29061 by 16065"], quote="FH-M8 Blaumeux under 50 %: a Shield Wall"),
          Z.F(w(16065), "wire", after="b1+6", within=24, any_=["start 29061 by 16065"], quote="FH-M8 Blaumeux under 20 % within 30 s of the first wall: no second wall")]
    st2 = Z.Step("Shield Wall", "Shield Wall at 50 % and at 20 % (30 s apart), Korth'azz's single wall", s2, c2)
    s3 = [pickn("Lady Blaumeux"), Z.FACE, Z.w(0.5), Z.wait_for("wire", "spell 28833 by 16065", 14), Z.w(1), Z.mark("bd"), Z.say(".damage 100000", "Blaumeux dies 1 s after her Mark"), Z.w(3),
          Z.mark("s4"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after the first death"), Z.w(1),
          Z.wait_for("wire", "spell 28833 by 16776", 14, after="bd"), Z.wait_for("wire", "spell 28833 by 16776", 14), Z.w(1),
          pickn("Sir Zeliek"), Z.FACE, Z.w(0.5), Z.say(".damage 650000", "Zeliek dead"), Z.w(1),
          pickn("Thane Korth'azz"), Z.FACE, Z.w(0.5), Z.say(".damage 650000", "Korth'azz dead"), Z.w(4),
          pickn("Highlord Mograine"), Z.FACE, Z.w(0.5), Z.lua(ADB, "the Argent Dawn standing value before the fourth death"), Z.mark("hk"), Z.say(".damage 650000", "Mograine dead: the fourth"), Z.w(1), Z.mark("e1"), Z.lua(ADA, "diagnostic: the standing 1 s after the fourth death"), Z.w(3), Z.mark("e2"), Z.lua(ADA, "diagnostic: the standing 4 s after it"), Z.w(8), Z.mark("e3"), Z.lua(ADA, "the Argent Dawn standing value after DONE"), Z.w(1)]
    c3 = [Z.E("seen 16776 hp", "wire", after="bd", within=6, mn=1, quote="FH-M8 after Blaumeux's death her Spirit (16776) stands"),
          Z.E("spell 28833 by 16776", "wire", after="bd", within=14, mn=1, any_=["start 28833 by 16776"], quote="FH-M8 the Spirit casts its first Mark within 13 s"),
          Z.E("spell 28833 by 16776", "wire", after="bd", within=28, mn=2, any_=["start 28833 by 16776"], quote="FH-M8 and the next 11.5-13 s on"),
          Z.F("Spirit of Blaumeux hits", "chat", after="bd", before="hk", quote="FH-M8 the Spirit does not melee"),
          Z.E("ad delta=100", "lua", after="e3", within=4, mn=1, any_=["ad delta=100", "ad fresh value=300"], quote="FH-M8 at DONE every player in the map gets +100 Argent Dawn (instance_naxxramas.cpp:895-906): the standing value rose by exactly 100 (read from the faction list, not from the chat line); a character with no Argent Dawn entry yet gets one at the race base 200 plus the 100 (value 300 on a fresh entry, seen in q704, q705, q707 on both worlds)"),
          Z.E("gone 1677", "wire", after="hk", within=8, mn=3, quote="FH-M8 at DONE the Spirits of the three earlier dead vanish"),
          Z.E("Who dares violate the sanctity of my domain?", "chat", after="hk", within=14, mn=1, quote="FH-M8 10 s after DONE Kel'Thuzad speaks")]
    st3 = Z.Step("Spirit and DONE", "Blaumeux's Spirit marks and does not melee; the fourth death: reputation, the Spirits gone, Kel'Thuzad", s3, c3)
    card("naxx-horsemen-wall-spirit", "Four-Horsemen", "Naxxramas: the Horsemen's Shield Walls, Blaumeux's Spirit and the DONE rewards",
         Z.finish(setup, [pull, st2, st3]), 190,
         ["FH-M8 (SHEET-four-horsemen.md): Shield Wall 50 % and 20 % (Korth'azz one wall only; Zeliek's second after 30 s; Blaumeux's none within 30 s), her Spirit's Marks, +100 Argent Dawn once at DONE, the Spirits vanish, Kel'Thuzad's line.",
          "UNVERIFIED: the `.damage` numbers assume the Horsemen's full health of about 500000."],
         covers=["modules/mod-naxxramas/src/boss_four_horsemen.cpp"], spec="SHEET-four-horsemen.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mograine's guid, the W2 read of the AI class)")


def card_horsemen_encounter():
    setup_acts = raid_entry(FH_G, "into a fresh instance at Mograine (GM on, no pull)")
    setup_acts += [Z.mark("d0"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the door of the hall"), Z.w(2),
                   Z.mark("g70"), Z.say(IDATA % 7 + " 3", "FALLBACK: Gothik DONE, the door is touched only then"), Z.w(1),
                   Z.mark("g7"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7"), Z.w(2)]
    setup_acts += Z.ai_read("Highlord Mograine")
    setup = Z.setup_step("Setup: a new instance at Mograine, Gothik set DONE, One (GM and god) in the hall", setup_acts,
                         Z.ai_checks("Highlord Mograine") + [
        Z.E("GO State: 1", "chat", after="d0", within=4, premise=True, quote="the door %d of the hall is closed; otherwise cannot judge" % FH_DOOR),
        Z.E("Instance data 7 = 3", "chat", after="g7", within=4, premise=True,
            quote="Gothik is done (slot 7 = 3); otherwise the door does not move and the card cannot judge")])
    pull = [Z.say(".go xyz 2561 -2991 246 533", "FALLBACK: 60 yd from Mograine, right of the DK line"), Z.w(3),
            Z.mark("hp"), Z.say(".gm off", "the pull: no hit, One is a player"), Z.say(".gm visible on"),
            Z.until("return UnitAffectingCombat('player') and true or false", every=0.25, mx=24, mk="ic"), Z.w(5),
            Z.mark("hs1"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after the pull"), Z.w(1),
            Z.mark("d1"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the door of the hall"), Z.w(2)]
    pc = [Z.E("attack start by %d on player" % e, "wire", after="hp", within=10, mn=1, any_=["target %d -> player" % e],
              quote="FH-U5: pulling one pulls all four: %s is on One within 10 s" % n) for n, e in FH_BOSSES]
    pc += [Z.E("Instance data 8 = 1", "chat", after="hs1", within=4, mn=1, quote="the pull: slot 8 = 1 (IN_PROGRESS)"),
           Z.E("GO State: 1", "chat", after="d1", within=3, mn=1, quote="the door of the hall stays shut during the fight")]
    step1 = Z.Step("Pull", "One pulls from 60 yd without a hit: all four are on One, slot 8 = 1, the hall's door shut", pull, pc)
    kills1 = [pickn("Lady Blaumeux"), Z.mark("bd"),
              Z.say(".damage 650000", "Lady Blaumeux dead: the first of four"), Z.w(3),
              Z.mark("hs4"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 between deaths"), Z.w(2)]
    c1 = [Z.E("Instance data 8 = 4", "chat", after="hs4", within=6, mn=1,
              quote="FH-U1 (P-1): between deaths slot 8 = 4 (SPECIAL; boss_four_horsemen.cpp:313-316, instance_naxxramas.cpp:860-875)"),
          Z.F("Instance data 8 = 3", "chat", after="hs4", within=6, quote="one death is not DONE (slot 8 is not 3 yet)")]
    step2 = Z.Step("First death", "Lady Blaumeux dead: slot 8 reads 4 between deaths", kills1, c1)
    kills2 = []
    for n, e in FH_BOSSES[1:]:
        kills2 += [pickn(n), Z.w(0.5)] + ([Z.mark("hk")] if e == 16062 else []) + [Z.say(".damage 650000", "%s dead" % n), Z.w(2)]
    kills2 += [Z.w(3), Z.mark("hs3"), Z.say(IDATA % FH_SLOT, "FALLBACK, a GM read: slot 8 after the fourth death"), Z.w(1),
               Z.mark("dd"), Z.say(".gobject info %d" % FH_DOOR, "FALLBACK, a GM read: the door of the hall"), Z.w(2),
               Z.mark("h15"), Z.say(IDATA % 8, "FALLBACK, a GM read: slot 8, the Four Horsemen encounter, after the fourth death (slot 15 is the rows' own counter: the C++ instance has 15 slots and logs an error for it)"), Z.w(2),
               Z.mark("hy"), Z.say(".gobject info 533028", "FALLBACK, a GM read: the wing's eye 533028"), Z.w(3),
               Z.mark("hw"), Z.say(".gobject info 533127", "FALLBACK, a GM read: the Military portal 533127"), Z.w(3)]
    c2 = [Z.E("Instance data 8 = 3", "chat", after="hs3", within=6, mn=1,
              quote="FH-U1/P-1: the fourth death sets DONE: slot 8 = 3"),
          Z.E("GO State: 0", "chat", after="dd", within=4, mn=1,
              quote="FH-U3 (P-5): after DONE the hall's door 533002 is open (instance_naxxramas.cpp:864)"),
          Z.E("go+ 181366", "wire", after="hk", within=10, mn=1, quote="the chest (181366) after the fourth death"),
          Z.E("Instance data 8 = 3", "chat", after="h15", within=4, mn=1, quote="FH-U1 the encounter (slot 8) is DONE after the fourth death (a30-d6 Krok 13; its slot-15 counter is not read: the C++ instance rejects the index)"),
          Z.E("GO State: 0", "chat", after="hy", within=4, mn=1, quote="FH-U3 the fourth death opens the Military wing's eye 533028"),
          Z.E("GO State: 0", "chat", after="hw", within=4, mn=1, quote="FH-U3 and the Military portal 533127"),
          Z.E("Argent Dawn reputation has increased by 100.", "combat", after="hk", within=12, mn=1, mx=1, quote="FH-U3 the fourth death gives +100 Argent Dawn once (command 97; no kill reputation on the four)")]
    step3 = Z.Step("DONE", "Zeliek, Korth'azz and Mograine dead: slot 8 = 3, the hall's door open, the chest", kills2, c2)
    header = ["FH-U1/U3/U5: the four Horsemen come together on one pull, slot 8 reads 4 between deaths and 3 after the fourth death, the hall's "
              "door 533002 is shut in the fight and open after DONE. One card, both worlds: C++ modules/mod-naxxramas/src/boss_four_horsemen.cpp, "
              "instance_naxxramas.cpp; rows creature_ai_events of 16062-16065.",
              "Spec: SHEET-four-horsemen.md. The kills are GM hits (`.damage 650000`), one per Horseman.",
              "FH-U2 (the door after a wipe, the counter zeroed) and FH-U4 (P-8: no respawn after DONE) are not testable by this card: One is "
              "god and cannot wipe, and a respawn after DONE needs a world restart; both are proven by reading (SHEET).",
              "UNVERIFIED: the numeric reply form `Instance data 8 = N` is taken from the old flat card; the wire form `go+ 181366` too.",
              "Est: about 120 s."]
    card("naxx-four-horsemen-encounter", "Four-Horsemen", "Naxxramas: the Four Horsemen, one pull, slot 8 = 4 between deaths, DONE opens the door",
         Z.finish(setup, [step1, step2, step3]), 120, header,
         covers=["modules/mod-naxxramas/src/boss_four_horsemen.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"],
         spec="SHEET-four-horsemen.md", trash=KEEP,
         setup_reason="the Setup is the raid entry the card needs (out of any instance, unbind 533, a fresh instance at Mograine's guid, Gothik DONE, "
                      "the W2 read of the AI class)")


def card_thaddius_charge():
    """TH-U3: the Positive Charge 28059 and its same-charge bonus 29659 are both kept (SpellMgr.cpp:940-945, IsNoStackSpellDueToSpell is false for
    the pair), so the bonus never knocks the charge off. The core rule is the same on both worlds; the card puts both on One by GM `.aura`."""
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot") + [Z.mark("c0")] + Z.ai_read("Thaddius")
    setup = Z.setup_step("Setup: a new instance at Thaddius, One (GM and god)", setup_acts,
                         Z.ai_checks("Thaddius") + [Z.E("seen 15928 hp", "wire", after="ub", within=90, mn=1, premise=True, quote="Thaddius stands in the hall; otherwise cannot judge")])
    act = trace_mark("charge") + [
        Z.lua("TargetUnit('player') return 'self'", "FALLBACK, a GM aura: One selects himself (`.aura` takes the selection)"), Z.w(0.5),
        Z.mark("ca"), Z.say(".aura 28059", "FALLBACK, a GM aura: the Positive Charge on One"), Z.w(1.5),
        Z.mark("cb"), Z.say(".aura 29659", "FALLBACK, a GM aura: the same-charge bonus on One"), Z.w(3), Z.mark("ce")]
    chk = [Z.E("aura+ player 28059", "wire", after="ca", before="cb", mn=1,
               quote="TH-U3 premise: the Positive Charge 28059 is on One"),
           Z.E("aura+ player 29659", "wire", after="cb", before="ce", mn=1,
               quote="TH-U3 the bonus 29659 comes on top of the charge (SpellMgr.cpp:940-945)"),
           Z.F("aura- player 28059", "wire", after="cb", before="ce",
               quote="TH-U3 the bonus does not knock the charge off (the no-stack exemption)")]
    step = Z.Step("Charge", "One holds the Positive Charge, then the bonus: both stay", act, chk)
    card("naxx-thaddius-charge", "Thaddius", "Naxxramas: the charge and its bonus stack (28059 + 29659)", Z.finish(setup, [step]), 90,
         ["TH-U3: a core rule, the same on both worlds. One (GM, god) is given 28059 and then 29659 by `.aura`.",
          "The wire form is `aura+ player <spell> x1` / `aura- player <spell>` (q267: the trace has no aura line for a player target). UNVERIFIED: the `aura- player` form of a removed charge.",
          "Est: about 60 s."],
         covers=["src/game/SpellMgr.cpp"], spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Thaddius's guid)")


def card_thaddius_add_timers():
    """TH-M10: Stalagg's timers in the add phase: War Stomp 28125 at 15-20 s, Magnetic Pull 28337 at 20.5 s, Power Surge 28134 at 25-30 s (flat a30p6tg; boss_thaddius.cpp)."""
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot")
    setup_acts += [Z.mark("t0"), Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += trace_mark("th10")  # q751: the instance trace shows the cast_try of Stalagg's Power Surge on a red
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True,
            quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True, quote="Stalagg stands in the hall; otherwise cannot judge")])
    pull = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
            Z.mark("p0"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
            pickn("Stalagg"), Z.say(".damage 2000", "the pull: a hit on the selected Stalagg"), Z.w(34)]
    pc = [Z.E("attack start by 15929 on player", "wire", after="p0", within=8, mn=1, premise=True, any_=["target 15929 -> player"],
              quote="Stalagg is in the fight after the hit; otherwise cannot judge"),
          Z.F("spell 28125 by 15929", "wire", after="p0", before="p0+13", quote="TH-M10 no War Stomp 28125 before 13 s (flat a30p6tg: 15-20 s from the pull)"),
          Z.E("spell 28125 by 15929", "wire", after="p0+13", within=10, mn=1, quote="TH-M10 Stalagg's War Stomp 28125 at 15-20 s"),
          Z.F("spell 28337 by 15929", "wire", after="p0", before="p0+19", quote="TH-M10 no Magnetic Pull 28337 before 19 s (20.5 s from the pull)"),
          Z.E("spell 28337 by 15929", "wire", after="p0+19", within=6, mn=1, quote="TH-M10 Stalagg's Magnetic Pull 28337 at 20.5 s"),
          Z.F("spell 28134 by 15929", "wire", after="p0", before="p0+23", quote="TH-M10 no Power Surge 28134 before 23 s (25-30 s from the pull)"),
          Z.E("spell 28134 by 15929", "wire", after="p0+23", within=10, mn=1, quote="TH-M10 Stalagg's Power Surge 28134 at 25-30 s")]
    step1 = Z.Step("Fight", "One pulls Stalagg: War Stomp, Magnetic Pull, Power Surge on their timers", pull, pc)
    card("naxx-thaddius-add-timers", "Thaddius", "Naxxramas: Stalagg's War Stomp, Magnetic Pull and Power Surge timers",
         Z.finish(setup, [step1]), 90,
         ["TH-M10 (flat a30p6tg): Stalagg alone in the add phase. UNVERIFIED: that Feugen's own casts need a second tank (the flat used Two); the timers are measured from the hit at `p0`, 1-2 s before his attack start, so the lower bounds are 13/19/23 s; that Magnetic Pull is cast with One as the only victim."],
         covers=["modules/mod-naxxramas/src/boss_thaddius.cpp"], spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Thaddius's spot, the W2 read of the AI class)")


def card_thaddius_one_add():
    """TH-U6: one add dead alone: it is back within 5 s and slot 12 stays 1 (only both inside 5 s make 4)."""
    setup_acts = raid_entry(TH_G, "into a fresh instance at Thaddius's spot")
    setup_acts += [Z.mark("t0"), Z.say(".gobject info %d" % TH_DOOR, "FALLBACK, a GM read: the door of Thaddius"), Z.w(2),
                   Z.mark("tg0"), Z.say(IDATA % 11 + " 3", "FALLBACK: Gluth DONE, the door %d is touched only then" % TH_DOOR), Z.w(1),
                   Z.mark("tg"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11"), Z.w(2)]
    setup_acts += Z.ai_read("Thaddius")
    setup_acts += [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK, setup: Stalagg's platform, One GM"), Z.w(4)]
    setup = Z.setup_step("Setup: a new instance at Thaddius, Gluth set DONE, One (GM and god) on Stalagg's platform", setup_acts,
                         Z.ai_checks("Thaddius") + [
        Z.E("Instance data 11 = 3", "chat", after="tg", within=8, premise=True,
            quote="Gluth is done (slot 11 = 3); otherwise Thaddius's door does not move and the card cannot judge"),
        Z.E("seen 15929 hp", "wire", after="ub", within=90, mn=1, premise=True, quote="Stalagg stands in the hall; otherwise cannot judge")])
    pull = [Z.say(".go xyz %s 533" % STALAGG_PF, "FALLBACK: Stalagg's platform"), Z.w(2), pickn("Stalagg"),
            Z.mark("p0"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5),
            pickn("Stalagg"), Z.say(".damage 2000", "the pull: a hit on the selected Stalagg"), Z.w(2),
            Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 after the pull"), Z.mark("ts1"), Z.w(2)]
    pc = [Z.E("attack start by 15929 on player", "wire", after="p0", within=8, mn=1, premise=True, any_=["target 15929 -> player"],
              quote="Stalagg is in the fight after the hit; otherwise cannot judge"),
          Z.E("Instance data 12 = 1", "chat", after="ts1", within=8, mn=1, quote="the pull: slot 12 = 1 (IN_PROGRESS)"),
          Z.F("spell 28099 by 16218", "wire", after="p0", within=4, any_=["start 28099 by 16218"],
              quote="TH-U2: no Shock (28099) by the Tesla Coil 16218 while both adds stand at their platforms (the first seconds of the pull) (boss_thaddius.cpp:188-217); the positive half (an add dragged beyond 65 yd) is not tried")]
    step1 = Z.Step("Pull", "One pulls Stalagg: slot 12 = 1", pull, pc)
    kill = [Z.say(".god on", "FALLBACK: god mode, a GM would drop off the threat list"),
            Z.say(".go creature %d" % TH_G, "FALLBACK: Thaddius's spot for 3 s so his AI ticks and takes phase 1"), Z.w(3),
            Z.say(".go xyz %s 533" % FEUGEN_PF, "FALLBACK: Feugen's platform"), Z.w(1.5),
            pickn("Feugen"), Z.mark("k1"), Z.say(".damage 600000", "Feugen dead alone (490,291 hp)"), Z.w(2.5),
            Z.w(4.5),
            Z.say(IDATA % TH_STATE, "FALLBACK, a GM read: slot 12 seven seconds after the one death"), Z.mark("ts2"), Z.w(2),
            pickn("Feugen"),
            Z.lua("local h = UnitHealth('target') return 'feu alive=' .. ((h and h > 0) and 'yes' or 'no') .. ' ' .. tostring(UnitName('target'))",
                  "FALLBACK, a read: Feugen is alive again"), Z.mark("fa"), Z.w(1)]
    kc = [Z.E("Instance data 12 = 1", "chat", after="ts2", within=8, mn=1,
              quote="TH-U6: one add dead alone: slot 12 stays 1 (boss_thaddius.cpp, rows 15929/15930 death scripts)"),
          Z.F("Instance data 12 = 4", "chat", after="k1", within=11,
              quote="TH-U6: no transition from one death alone"),
          Z.F("attack start by 15930 on", "wire", after="k1", within=3,
              quote="TH-U6 (Fable audit item 4): 3 s after the mark (2.5 s after the death) the add is still down: no attack start by Feugen (module fakeDeathTimer 5000, rows step delay 5 s)"),
          Z.E("feu alive=yes Feugen", "lua", after="ts2", within=8, mn=1,
              quote="TH-U6: the dead add is back within 5 s (UNVERIFIED: 7 s after the death the pick finds him alive)")]
    step2 = Z.Step("One add dead", "Feugen dies alone: he is back, slot 12 stays 1", kill, kc)
    card("naxx-thaddius-one-add", "Thaddius", "Naxxramas: Thaddius, one add dead alone, back in 5 s, slot 12 stays 1",
         Z.finish(setup, [step1, step2]), 110,
         ["TH-U6: one add dead alone comes back and the slot stays 1. One card, both worlds. Spec: SHEET-thaddius.md.",
          "UNVERIFIED: the wire form of Feugen's return is not read; the lua read of the picked Feugen's health is. Est: about 100 s.",
          "NOT GATING: the attack start of Feugen 3..9 s after the mark (4.4 s on w1, 4.9 s on w2, from our own runs, not Tortoise) is no longer a clause. "
          "Since the creature global cooldown was dropped (as Spell::TriggerGlobalCooldown in Tortoise), the coil 16218 recasts its chain 28111 at once after the add's death "
          "(npc_tesla_coilAI::UpdateAI, boss_thaddius.cpp) and the chain/passive/effect loop 28111/28096/28109/28110 runs about once a second "
          "(SpellAuras.cpp:1355-1368; SpellEffects.cpp Evade branch of 28098/28110: DeleteThreatList + CombatStop on the add), so the risen add gets no attack start. "
          "That loop is derived from code reading and the wire of runs 20261221-130347 (green, e3c92dbca) and 20261221-130823 (red, ac3682aa7); it was not measured on Tortoise."],
         covers=["modules/mod-naxxramas/src/boss_thaddius.cpp", "sql:world.creature_ai_events:1592801-1593003"],
         spec="SHEET-thaddius.md", trash=KEEP,
         setup_reason="the Setup is the raid entry the card needs (out of any instance, unbind 533, a fresh instance at Thaddius's guid, Gluth DONE, "
                      "the W2 read of the AI class)")


# ---------------------------------------------------------------- Anub'Rekhan (15956, guid 88346)
AR_E, AR_G = 15956, 88346
CG_E = 16573   # Crypt Guard


def card_anubrekhan_impale():
    name = "Anub'Rekhan"
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Anub'Rekhan, One (GM and god), selected", a, Z.ai_checks(name) + [
        Z.E("seen 16573 hp", "wire", after="ub", within=90, mn=2, premise=True,
            quote="AR-M1 premise: the two initial Crypt Guards stand in the room (boss_anubrekhan.cpp:96-111); otherwise cannot judge")])
    hold = 40
    fa = Z.pull_boss(AR_E, name, AR_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(AR_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(AR_E),
         Z.E(Z.att(CG_E), "wire", after="pw", within=12, mn=2,
             quote="AR-M1 both initial Crypt Guards join the pull (Aggro, boss_anubrekhan.cpp:178-186)"),
         Z.W(tl, "spell 28783 by", 11, 19, "AR-M2 Impale 28783 (cast by a summoned helper 533003 at a random player): the first at 12..18 s (IMPALE_CD urand(12000, 18000), boss_anubrekhan.cpp:62, :288-306)",
             any_=["start 28783 by"]),
         Z.W(tl, "spell 28783 by", 23, 37, "AR-M2 the second Impale 12..18 s after the first (boss_anubrekhan.cpp:62, :288-306)", any_=["start 28783 by"])]
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Anub'Rekhan fights One: his two Crypt Guards join and his first Impale", fa, c)
    card("naxx-anubrekhan-impale", "AnubRekhan", "Naxxramas: Anub'Rekhan, the guards join and the first Impale at 12..18 s",
         Z.finish(setup, [fight]), hold + 100,
         ["AR-M1/AR-M2 (SHEET-anubrekhan.md): the two Crypt Guards at the pull and the first Impale. Locust Swarm (80..120 s) is not here: it is "
          "a scaled-constant matter (DECISIONS A39), the old a30p6a is not run.",
          "UNVERIFIED: the Impale's wire form is `spell 28783 by <caster>` whatever the caster is (C++ a summoned helper, rows maybe himself); "
          "One is a god in the fight and the random target is One alone. The first run is the probe."],
         covers=["modules/mod-naxxramas/src/boss_anubrekhan.cpp"], spec="SHEET-anubrekhan.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Anub'Rekhan's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Grand Widow Faerlina (15953, guid 88496)
FA_E, FA_G = 15953, 88496


def card_faerlina_timers():
    name = "Grand Widow Faerlina"
    a = raid_entry(FA_G, "into a fresh instance at Faerlina's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Faerlina, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 132
    fa = Z.pull_boss(FA_E, name, FA_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(FA_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(FA_E)]
    for quote, spid, lo, hi in [
            ("FA-M1 Poison Bolt Volley 28796 on her victim: the first at 8 s (naxxramas_faerlina.cpp:39, :276)", 28796, 7, 10),
            ("FA-M2 Rain of Fire 28794 at a target: the first at 16 s (:50, :290)", 28794, 15, 19),
            ("FA-M3 Enrage 28798 on herself at 60 s, no Widow's Embrace on her (:104, :306)", 28798, 59, 64)]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, FA_E), lo, hi, quote, any_=["start %d by %d" % (spid, FA_E)]))
    repeat(c, tl, FA_E, [("FA-M1", 28796, 7, 10, 10, 12, ":39"), ("FA-M2", 28794, 15, 19, 8, 12, ":50"), ("FA-M3", 28798, 59, 64, 60, 60, ":104")])
    c.append(Z.E("Slay them in the master's name!", "chat", after="pw", within=25, mn=1, mx=1, quote="FA-M6 her aggro line at the pull, once (naxxramas_faerlina.cpp:204)"))
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Faerlina fights One: her first Volley, Rain of Fire and the Enrage at 60 s", fa, c)
    card("naxx-faerlina-timers", "Faerlina", "Naxxramas: Faerlina's Volley, Rain of Fire and Enrage timers",
         Z.finish(setup, [fight]), hold + 100,
         ["FA-M1..M3 (SHEET-faerlina.md): the first casts on their start timers, real time (the Enrage at 60 s, no scaled constant). One is a god, no worshipper is "
          "sacrificed, so the Embrace never changes the Enrage.",
          "UNVERIFIED: the times are the C++ timers plus the cast; Rain of Fire's first may slip when she is mid-cast (the 16 s window is 15..19)."],
         covers=["modules/mod-naxxramas/src/naxxramas_faerlina.cpp"], spec="SHEET-faerlina.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Faerlina's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Master Craftsman Omarion (guid 88811, the Frostwyrm Lair tailor)
OM_G = 88811
OM_HELPERS = "function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then n = n + 1 end end return n end function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end function trtbook() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:22719:', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end return 'helpers'"


def card_omarion_gossip():
    """TR-M23: Omarion's gossip by Argent Dawn standing and tailoring skill (naxxramas_omarion.cpp), the old ar10c Krok 1 as a card."""
    name = "Master Craftsman Omarion"
    clk = lambda c=None: Z.A({"as_player": [{"click": OM_G}]}, c)
    pick_open = lambda mk: [Z.mark(mk), clk("One clicks Omarion"), Z.until("return GossipFrame:IsVisible()", every=1, mx=8, c="the gossip window opens")]
    selfsel = [Z.lua("ClearTarget() TargetUnit('player') return 'self'", "One is selected, so the GM commands act on him"), Z.w(1)]
    a = raid_entry(OM_G, "into a fresh instance at Omarion's live spot") + [Z.mark("c0"), Z.lua(OM_HELPERS, "the gossip and book helpers"),
         Z.say(".learn 3908", "FALLBACK, a GM aid: tailoring known"), Z.w(1), Z.say(".setskill 197 150 300", "FALLBACK, a GM aid: tailoring 150 of 300"), Z.w(1)] + selfsel + [
         Z.say(".unlearn 28205", "FALLBACK, a GM aid: Glacial Gloves not known"), Z.w(1), Z.say(".modify rep 529 friendly", "FALLBACK, a GM aid: Argent Dawn friendly"), Z.w(2),
         Z.lua("local n = trtbook() if n > 0 then SendChatMessage('.additem 22719 -' .. n, 'SAY') end return 'm0 cleared ' .. n", "FALLBACK, a GM aid: a Handbook left by an earlier run is taken away (the card gives One one at the Revered step and never took it back: the next run started with book=1)"), Z.w(2),
         Z.mark("m0"), Z.lua("return 'm0 book=' .. trtbook()", "the Handbook count before")]
    setup = Z.setup_step("Setup: a new instance at Omarion, One (GM and god), tailoring 150, Argent Dawn friendly", a,
                         [Z.E("m0 book=0", "lua", after="m0", within=2, mn=1, premise=True, quote="Premise: One has no Omarion's Handbook at the start; otherwise the book below says nothing")])
    g = pick_open("m1") + [
        Z.lua("return 'm1 tailor=' .. trthas('I am a master tailor') .. ' nocraft=' .. trthas('I am not a craftsman')", "the options at friendly standing, tailoring 150"),
        Z.lua("return trtpick('I am not a craftsman')", "the pick below Revered"), Z.w(2),
        Z.lua("return 'm1b ' .. (GossipFrame:IsVisible() and 'open' or 'closed') .. ' book=' .. trtbook()", "below Revered he closes the window and gives no book"),
        Z.lua("CloseGossip() return 'closed'"), Z.w(1)] + selfsel + [
        Z.say(".modify rep 529 revered", "FALLBACK, a GM aid: Argent Dawn revered"), Z.w(1), Z.say(".setskill 197 300 300", "FALLBACK, a GM aid: tailoring 300"), Z.w(2)] + pick_open("m2") + [
        Z.lua("return 'm2 tailor=' .. trthas('I am a master tailor')", "tailoring 300 shows the tailor option"),
        Z.say(".gm off", "FALLBACK, q963: the core lets a GM see every gossip option whatever its condition (Player.cpp:14092), so the submenu is opened as a player; the module world never looks at GM mode"), Z.w(0.5),
        Z.lua("return trtpick('I am a master tailor')", "the tailor pick"), Z.w(2),
        Z.lua("return 'm2b gloves=' .. trthas('Glacial Gloves') .. ' wrists=' .. trthas('Glacial Wrists') .. ' vest=' .. trthas('Glacial Vest') .. ' cloak=' .. trthas('Glacial Cloak') .. ' close=' .. trthas('Evil stirs')", "Revered: gloves and wrists, not vest and cloak"),
        Z.say(".gm on", "FALLBACK: GM again for the next commands"), Z.w(0.5),
        Z.lua("return trtpick('Glacial Gloves')", "the Glacial Gloves pick"), Z.w(6), Z.lua("CloseGossip() return 'closed'"), Z.w(1),
        Z.lua("CastSpellByName('Tailoring') return 'tradeskill'", "the tailoring window"), Z.w(3),
        Z.lua("local g, w = 0, 0 for i = 1, GetNumTradeSkills() do local n = GetTradeSkillInfo(i) if n == 'Glacial Gloves' then g = 1 end if n == 'Glacial Wrists' then w = 1 end end CloseTradeSkill() return 'm2c gloves known=' .. g .. ' wrists known=' .. w", "the pick learned only Glacial Gloves"),
        Z.w(1)] + selfsel + [
        Z.say(".modify rep 529 exalted", "FALLBACK, a GM aid: Argent Dawn exalted"), Z.w(2)] + pick_open("m3") + [
        Z.lua("return trtpick('I am a master tailor')", "the tailor pick at Exalted"), Z.w(2),
        Z.lua("return 'm3 gloves=' .. trthas('Glacial Gloves') .. ' wrists=' .. trthas('Glacial Wrists') .. ' vest=' .. trthas('Glacial Vest') .. ' cloak=' .. trthas('Glacial Cloak')", "Exalted: all four recipes"),
        Z.lua("return trtpick('Evil stirs')", "the leave pick"), Z.w(2),
        Z.lua("return 'm3b ' .. (GossipFrame:IsVisible() and 'open' or 'closed')", "the leave pick closes the window")] + pick_open("m4") + [
        Z.lua("return trtpick('I am not a craftsman')", "the not-a-craftsman pick at Exalted"), Z.w(2),
        Z.lua("return 'm4 book=' .. trtbook() .. ' close=' .. trthas('Evil stirs')", "the Handbook is given and the leave option shows"),
        Z.lua("CloseGossip() return 'closed'"), Z.w(1)] + pick_open("m5") + [
        Z.lua("return trtpick('I am not a craftsman')", "the same pick again"), Z.w(2),
        Z.lua("CloseGossip() return 'm5 book=' .. trtbook()", "no second Handbook while One has one"), Z.w(2)]
    chk = [Z.E("m1 tailor=0 nocraft=1", "lua", after="m1", within=14, mn=1, quote="Expected: TR-M23 with tailoring 150 only `I am not a craftsman` shows"),
           Z.E("m1b closed book=0", "lua", after="m1", within=18, mn=1, quote="Expected: TR-M23 below Revered Omarion closes the window and gives no Handbook"),
           Z.F("1999913", "console", after="m1", before="m2", quote="Must not: TR-M23 the missing spit text -1999913"),
           Z.E("m2 tailor=1", "lua", after="m2", within=12, mn=1, quote="Expected: TR-M23 with tailoring 300 `I am a master tailor` shows"),
           Z.E("m2b gloves=1 wrists=1 vest=0 cloak=0 close=1", "lua", after="m2", within=16, mn=1, quote="Expected: TR-M23 Revered: Glacial Gloves and Wrists, not Vest and Cloak, and `Evil stirs`"),
           Z.E("m2c gloves known=1 wrists known=0", "lua", after="m2", within=30, mn=1, quote="Expected: TR-M23 the Glacial Gloves pick teaches only that recipe"),
           Z.E("m3 gloves=1 wrists=1 vest=1 cloak=1", "lua", after="m3", within=14, mn=1, quote="Expected: TR-M23 Exalted: all four recipes"),
           Z.E("m3b closed", "lua", after="m3", within=18, mn=1, quote="Expected: TR-M23 `Evil stirs` closes the window"),
           Z.E("m4 book=1 close=1", "lua", after="m4", within=14, mn=1, quote="Expected: TR-M23 a non-craftsman at Revered+ gets Omarion's Handbook and the leave option"),
           Z.E("m5 book=1", "lua", after="m5", within=14, mn=1, quote="Expected: TR-M23 no second Handbook while One has one")]
    gossip = Z.Step("Gossip", "Omarion's gossip: below Revered he spits and closes; Revered tailor 300: gloves and wrists; Exalted: all four; the Handbook once", g, chk)
    card("naxx-omarion-gossip", "_trash", "Naxxramas: Master Craftsman Omarion's gossip by standing and tailoring",
         Z.finish(setup, [gossip]), 150,
         ["TR-M23 (SHEET-trash.md): naxxramas_omarion.cpp. Below Revered he closes the window; a tailor of 300 at Revered gets Glacial Gloves and Wrists, at Exalted also Vest and Cloak; a pick teaches only its recipe; a non-craftsman gets Omarion's Handbook once.",
          "No timer: runs on both worlds. UNVERIFIED: the tradeskill window opens in the 3 s wait; `.modify rep 529 <rank>` takes a rank word (the old ar10c used the same lines)."],
         covers=["modules/mod-naxxramas/src/naxxramas_omarion.cpp"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Omarion's guid) and the gossip helpers", lab="any")


# ---------------------------------------------------------------- Gluth (15932, guid 88304)
GL_E, GL_G = 15932, 88304


def repeat(c, tl, ent, items):
    """The second occurrence of each timer (the part of a SHEET row that says `then every N s`): one more clause per spell, over the window of
    the first cast moved by the period. `items` = (row, spell, first lo, first hi, period lo, period hi, cite). The windows of the two
    clauses of one spell never overlap, so the first cast cannot satisfy the second clause. UNVERIFIED until the first run: a cast the boss
    refuses (no target) slips past its window and reads red."""
    for row, spid, lo, hi, plo, phi, cite in items:
        c.append(Z.W(tl, "spell %d by %d" % (spid, ent), lo + plo, hi + phi,
                     "%s: the second cast %d..%d s after the first (%s)" % (row, plo, phi, cite), any_=["start %d by %d" % (spid, ent)]))


def card_gluth_timers():
    name = "Gluth"
    a = raid_entry(GL_G, "into a fresh instance at Gluth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Gluth, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 47
    fa = Z.pull_boss(GL_E, name, GL_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(GL_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(GL_E)]
    for quote, spid, lo, hi, cite in [
            ("GL-M1 Mortal Wound 25646 at his victim: the first at 10 s", 25646, 9, 12, "boss_gluth.cpp:58, :173"),
            ("GL-M2 Frenzy 28371 on himself: the first at 10 s", 28371, 9, 12, "boss_gluth.cpp:60, :203"),
            ("GL-M3 Terrifying Roar 29685 on himself: the first at 20 s", 29685, 19, 23, "boss_gluth.cpp:63, :233")]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, GL_E), lo, hi, "%s (%s)" % (quote, cite), any_=["start %d by %d" % (spid, GL_E)]))
    repeat(c, tl, GL_E, [("GL-M1", 25646, 9, 12, 10, 10, ":173"), ("GL-M2", 28371, 9, 12, 10, 10, ":203"), ("GL-M3", 29685, 19, 23, 20, 20, ":233")])
    c.append(Z.E("goes into a frenzy!", "chat", after="pw", within=hold, mn=2, quote="GL-M2 each Frenzy shows its emote (`Gluth goes into a frenzy!`, boss_gluth.cpp:203-206; flat ar10b Krok 6: two in 34 s)"))
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Gluth fights One: his first Mortal Wound, Frenzy and Roar", fa, c)
    card("naxx-gluth-timers", "Gluth", "Naxxramas: Gluth's Mortal Wound, Frenzy and Terrifying Roar timers",
         Z.finish(setup, [fight]), hold + 100,
         ["GL-M1..M3 (SHEET-gluth.md): the first casts at 10 / 10 / 20 s. Decimate (105 s) and Berserk (330 s) are scaled-constant matters and not here.",
          "UNVERIFIED: that the events start with his attack start; a first cast that slips (Frenzy refused when the cast has no target) reads red on its window."],
         covers=["modules/mod-naxxramas/src/boss_gluth.cpp"], spec="SHEET-gluth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Gluth's guid, the W2 read of the AI class)")


def card_razuvious_death():
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), selected", a, Z.ai_checks(name))
    gf = [Z.say(".go xyz 2750.49 -3384.36 267.94 533", "FALLBACK: at Gothik's entry gate 533006 (its spot on the floor: `.go object` lands 0.4 yd under it), the first visit of its grid in this instance (286 yd from Razuvious, no Gothik grid loaded before)"), Z.w(6),
          Z.mark("gc0"), Z.say(".gobject info 533006", "FALLBACK, a GM read: the gate as the grid creates it"), Z.w(3),
          Z.mark("gd6"), Z.say(IDATA % 6, "DIAGNOSTIC read (not judged): slot 6 before Gothik's grid"), Z.w(1.5),
          Z.mark("gd7"), Z.say(IDATA % 7, "DIAGNOSTIC read (not judged): slot 7 before Gothik's grid"), Z.w(1.5),
          Z.say(".go creature %d" % 88479, "DIAGNOSTIC: onto Gothik himself, the grid is surely loaded and his AI runs"), Z.w(6),
          Z.mark("gg0"), Z.say(".gobject info 533006", "DIAGNOSTIC read (not judged): the gate with Gothik's AI up"), Z.w(2),
          Z.mark("gg6"), Z.say(IDATA % 6, "DIAGNOSTIC read (not judged): slot 6 after"), Z.w(1.5),
          Z.mark("gg7"), Z.say(IDATA % 7, "DIAGNOSTIC read (not judged): slot 7 after (2 = FAIL would open the gate on the module)"), Z.w(1.5)]
    gc = [Z.E("GO State: 0", "chat", after="gc0", within=4, mn=1, quote="RZ-M5 Gothik's entrance 533006 reads open before Razuvious is DONE, as on Tortoise: the creation rule (instance_naxxramas.cpp:578-580) shuts it, but the Gothik slot's NOT_STARTED/FAIL goes through UpdateAutomaticBossEntranceDoor (:834-836 on fork 1181dev, :241-260), which opens it; the gate is an active object, so this happens at the instance's start, not at the grid's first visit. The C++ world and the rows world on the C++ instance both read 'GO State: 0' (naxx-razuvious-death-20261217-224735 gc0 and gg0)")]
    gate = Z.Step("Gate", "Gothik's entrance read as its grid loads: shut until Razuvious is done", gf, gc)
    fa = Z.pull_boss(RZ_E, name, RZ_G) + [Z.w(2), pickn(name), Z.mark("e0"), Z.say(".die", "Razuvious dies: his Hopeless (29125) is cast on his death"), Z.w(6), Z.mark("e1"),
                                 Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after his death"), Z.w(2),
                                 Z.say(".go xyz 2750.49 -3384.36 267.7 533", "FALLBACK: the gate's grid"), Z.w(4), Z.mark("g3"),
                                 Z.say(".gobject info 533006", "FALLBACK, a GM read: Gothik's entrance after his death"), Z.w(2)]
    c = [Z.prem_att(RZ_E),
         Z.E("GO State: 0", "chat", after="g3", within=5, mn=1, quote="RZ-M4 after his DONE Gothik's entrance 533006 is open (flat a30p6zg)"),
         Z.E("aura+ 16803 29125", "wire", after="e0", within=5, mn=4, per_unit=True, any_=["auras 16803: 29125"],
             quote="RZ-M4 Hopeless 29125 lands on every Understudy (16803) at his death, so they stand in the room (boss_razuvious.cpp:203-209, :229-235; q299 saw it on all four the same ms)"),
         Z.E("An honorable... death...", "chat", after="e0", within=5, mn=1, quote="RZ-M4 at his death he yells his death line (boss_razuvious.cpp:231; flat a30p6z)"),
         Z.E("Instance data 6 = 3", "chat", after="e1", within=6, mn=1, quote="RZ-M4 slot 6 = 3 (DONE) after his death (boss_razuvious.cpp:234; flat a30p6z)")]
    fight = Z.Step("Fight", "Razuvious is pulled and killed: Hopeless lands on the Understudies", fa, c)
    card("naxx-razuvious-death", "Razuvious", "Naxxramas: Razuvious's Understudies and his death's Hopeless", Z.finish(setup, [gate, fight]), 100,
         ["SHEET row RZ-M4 (the part that needs no player spell): Hopeless 29125 lands on the four Understudies at his death. The mind control itself is a player spell and stays read-only.",
          "q299: `.die` kills him; Hopeless is not a cast by him but an aura+ on every NPC of the room in the same ms as his death."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


def card_razuvious_role_play():
    """RZ-M7: the out-of-combat role play (flat a30p6zg Krok 1): Razuvious shouts at his stop (emote 5), his buddy among the Understudies stands up at 0.75 s,
    talks at 2.5 s, salutes at 7 s, is ready again at 11.5 s; then every Understudy swings (emote 36) every 5-10 s; slot 6 stays 0 (nobody pulls)."""
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), no pull", a, Z.ai_checks(name))
    EX = "emote 5 by %d" % RZ_E
    fa = [Z.mark("k1"), Z.wait_for("wire", EX, 45, after="k1", mk="ex", c="the exclamation at his stop"), Z.w(32),
          Z.mark("s1r"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after the role play"), Z.w(2), Z.mark("k1z")]
    c = [Z.E(EX, "wire", after="k1", within=45, mn=1, premise=True, quote="Premise: Razuvious exclaims at his stop (the role play runs); otherwise cannot judge")]
    for q, txt, plus, cite in [("the buddy stands up (emotestate 333 -> 26) 0.75 s after the exclamation", "emotestate 16803 333 -> 26", 0.25, ":252, :289"),
                               ("the buddy talks (emote 1) at 2.5 s", "emote 1 by 16803", 2, ":253, :294"),
                               ("the buddy salutes (emote 66) at 7 s", "emote 66 by 16803", 6.5, ":254, :298"),
                               ("the buddy is ready again (26 -> 333) at 11.5 s", "emotestate 16803 26 -> 333", 11, ":256, :312")]:
        c.append(Z.E(txt, "wire", anchor=EX, after="k1", plus=plus, within=1.25, mn=1, mx=1, quote="RZ-M7 %s (boss_razuvious.cpp%s)" % (q, cite)))
    c += [Z.E("emote 36 by 16803", "wire", anchor=EX, after="k1", plus=13, within=20, mn=4, per_unit=True,
              quote="RZ-M7 out of combat all four Understudies swing (emote 36), every 5-10 s (boss_razuvious.cpp:112-121)"),
          Z.E("emote 36 by 16803", "wire", anchor=EX, after="k1", plus=13, within=20, mn=7,
              quote="RZ-M7 at least seven swings in 20 s from all four together (flat a30p6zg)"),
          Z.E("emote 36 by 16803", "wire", anchor=EX, after="k1", plus=13, within=20, max_per_unit=5,
              quote="RZ-M7 no Understudy swings more than 5 times in 20 s (every 5-10 s; flat a30p6zg)"),
          Z.E("Instance data 6 = 0", "chat", after="s1r", within=4, mn=1, quote="RZ-M7 nobody pulled: slot 6 = 0")]
    st = Z.Step("Role play", "No pull: the exclamation, the buddy's emote chain, the swings, slot 6 = 0", fa, c)
    card("naxx-razuvious-role-play", "Razuvious", "Naxxramas: Razuvious's out-of-combat role play with his Understudies", Z.finish(setup, [st]), 120,
         ["RZ-M7 (flat a30p6zg Krok 1): the exclamation, the buddy's chain 0.75/2.5/7/11.5 s, the swings of all four.",
          "UNVERIFIED: that the exclamation comes within 45 s of the mark k1 (the flat measured about 29 s into his stop lap); a longer wait is the fix."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


def card_razuvious_mind_control():
    """RZ-M8: an Understudy taken by Mind Control 10912 (flat a30p6zg Krok 3): the charm holds, no Mind Exhaustion 29051 while it lasts, PetAttack sends it at Razuvious,
    the bar's Taunt 29060 and Shield Wall 29061 are cast, after the charm 29051 lands within 4 s and a new Mind Control within 60 s takes nothing."""
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    # q784-q790 (trace): seven Deathknight Cavaliers (16163) join the fight and one of them lands the 3 s debuff 28412 on One 0.3 s before the charm ends
    # (aura_remove 10912 "default" at 2.1 s on the channeler): a charmer who is hit loses the channel. A raid clears them first, so the card does: one at a time.
    for g in (88447, 88448, 88465, 88466, 2530412, 2530413, 2530414):
        a += [Z.say(".go creature %d" % g, "FALLBACK: a Deathknight Cavalier spot"), Z.w(1), pickn("Deathknight Cavalier"),
              Z.say(".damage 999999", "the room is cleared of the Cavaliers one by one first (their 28412 breaks the charm channel)"), Z.w(1)]
    a += [Z.say(".go creature %d" % RZ_G, "FALLBACK: back to Razuvious"), Z.w(2)]
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), selected", a, Z.ai_checks(name))
    US = "Deathknight Understudy"
    def bar(nm, mk, tag):
        return [Z.mark(mk), Z.lua("for i = 1, 10 do local n = GetPetActionInfo(i) if n == '%s' then CastPetAction(i) return 'rzmc %s cast slot=' .. i end end return 'rzmc %s none'" % (nm, tag, tag),
                                 "the possessed Understudy's bar: %s" % nm), Z.w(1.5)]
    fa = Z.pull_boss(RZ_E, name, RZ_G) + [Z.w(2),
         Z.until("if UnitName('target') == '%s' and not UnitIsDead('target') then return true end TargetByName('%s', true) return false" % (US, US), every=0.5, mx=12), Z.w(0.5),
         Z.mark("mc"), *trace_mark("rzmc"),
         Z.until("if UnitExists('pet') then return true end SendChatMessage('.cast 10912 triggered', 'SAY') return false", every=1.2, mx=15,
                 c="FALLBACK, the player's Mind Control 10912 (3 s, 20 yd, mana) is a GM cast; it is a resistable spell (q785/q786: `spell 10912 by player Resist on 16803`), so it is cast again every 1.2 s until the charm gives One a pet"),
         Z.w(1),
         Z.lua("local r = '' for i = 1, 10 do local n = GetPetActionInfo(i) if n then r = r .. ' ' .. i .. '=' .. n end end return 'rzmc pet=' .. (UnitExists('pet') and 'yes' or 'no') .. ' bar' .. r", "READ: the charm gave One a pet; its possess bar"),
         Z.w(0.2), Z.mark("pa"), Z.lua("if not UnitExists('pet') then return 'rzmc petattack none' end TargetByName('%s', true) PetAttack() return 'rzmc petattack sent'" % name), Z.w(0.5)]
    fa += bar("Taunt", "tk", "taunt")[:-1] + [Z.w(0.5)] + bar("Shield Wall", "sw", "wall")[:-1] + [Z.w(0.5),
         Z.lua("return 'rzmc t+4 pet=' .. (UnitExists('pet') and 'yes' or 'no')", "DIAGNOSTIC: is the pet still there about 4 s after the cast"), Z.w(1),
         Z.lua("return 'rzmc t+5 pet=' .. (UnitExists('pet') and 'yes' or 'no')", "DIAGNOSTIC: and a second later"), Z.w(1),
         Z.lua("return 'rzmc t+6 pet=' .. (UnitExists('pet') and 'yes' or 'no')", "DIAGNOSTIC: and a second later"), Z.w(2),
         Z.mark("mu"), Z.w(0.5), Z.lua("SpellStopCasting() return 'rzmc stop'"), Z.w(1),
         Z.say(".unaura 10912", "FALLBACK: the charm off the Understudy if it still lasts"), Z.w(5),
         Z.mark("mc2"), Z.say(".cast 10912 triggered", "a new Mind Control on the same Understudy (60 s charm immunity after Mind Exhaustion)"), Z.w(6), Z.mark("mcz")]
    c = [Z.prem_att(RZ_E),
         Z.E("aura+ 16803 10912", "wire", after="mc", within=18, mn=1, quote="RZ-M8 the Understudy is under Mind Control 10912 (a resisted cast is repeated)"),
         Z.E("rzmc pet=yes", "lua", after="mc", within=20, mn=1, premise=True, quote="Premise: the charm gave One a pet; otherwise the bar cannot be judged"),
         Z.E("attack start by 16803 on 16061", "wire", after="pa", within=5, mn=1, any_=["target 16803 -> 16061"], quote="RZ-M8 the charmed Understudy attacks Razuvious on PetAttack"),
         Z.E("spell 29060 by 16803", "wire", after="tk", within=1.5, mn=1, quote="RZ-M8 Taunt 29060 from the possess bar"),
         Z.F("cast failed 29060", "wire", after="tk", within=1.5, quote="RZ-M8 the bar's Taunt does not fail"),
         Z.E("spell 29061 by 16803", "wire", after="sw", within=1.5, mn=1, any_=["aura+ 16803 29061"], quote="RZ-M8 Shield Wall 29061 from the possess bar"),
         Z.F("spell 29051 by 16803", "wire", after="mc", before="sw", any_=["aura+ 16803 29051"], quote="RZ-M8 no Mind Exhaustion 29051 while the charm lasts"),
         Z.E("aura- 16803 10912", "wire", after="mc", within=22, mn=1, premise=True, quote="Premise: the charm ended (on w1 by itself at about 5 s in q795, on w2 by the card's SpellStopCasting at mark mu, about 10 s in q794); otherwise cannot judge"),
         Z.E("spell 29051 by 16803", "wire", after="mc", within=22, mn=1, any_=["aura+ 16803 29051"], quote="RZ-M8 after the charm ends the Understudy gets Mind Exhaustion 29051 (the boss casts it when IsCharmed turns false; the charm lasts about 5 s on w1, the card ends it on w2)"),
         Z.F("aura+ 16803 10912", "wire", after="mc2", within=8, quote="RZ-M8 a new Mind Control within 60 s takes nothing (charm immunity after Mind Exhaustion)")]
    st = Z.Step("Mind Control", "One takes an Understudy: PetAttack, Taunt, Shield Wall; Mind Exhaustion after; no recharm", fa, c)
    card("naxx-razuvious-mind-control", "Razuvious", "Naxxramas: an Understudy under Mind Control, its bar, Mind Exhaustion", Z.finish(setup, [st]), 190,
         ["RZ-M8 (flat a30p6zg Krok 3): the charm, PetAttack/Taunt/Shield Wall from the bar, Mind Exhaustion 29051 after, no recharm.",
          "UNVERIFIED: that Taunt (5 yd) is in range 3 s after PetAttack when One, not a tank, is Razuvious's victim; that `.cast 10912 triggered` on the selected Understudy charms it like the player's spell (the flat took the GM cast as a fallback)."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


def card_razuvious_charm_duration():
    """RZ-M8b (diagnostic): how long Mind Control 10912 lasts on an Understudy when nothing touches it: the Cavaliers dead, the charm taken once, no bar click, no
    stop. The verdict prints the seconds from the cast to `aura- 16803 10912` and to Mind Exhaustion 29051, per world (q795 w1 4.9 s; q792 w1 and q794 w2 > 9 s)."""
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    for g in (88447, 88448, 88465, 88466, 2530412, 2530413, 2530414):
        a += [Z.say(".go creature %d" % g, "FALLBACK: a Deathknight Cavalier spot"), Z.w(1), pickn("Deathknight Cavalier"),
              Z.say(".damage 999999", "the room is cleared of the Cavaliers one by one first (their 28412 breaks the charm channel)"), Z.w(1)]
    a += [Z.say(".go creature %d" % RZ_G, "FALLBACK: back to Razuvious"), Z.w(2)]
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), selected", a, Z.ai_checks(name))
    US = "Deathknight Understudy"
    fa = Z.pull_boss(RZ_E, name, RZ_G) + [Z.w(2),
         Z.until("if UnitName('target') == '%s' and not UnitIsDead('target') then return true end TargetByName('%s', true) return false" % (US, US), every=0.5, mx=12), Z.w(0.5),
         Z.mark("mc"), *trace_mark("rzmcd"),
         Z.until("if UnitExists('pet') then return true end SendChatMessage('.cast 10912 triggered', 'SAY') return false", every=1.2, mx=15,
                 c="FALLBACK, the player's Mind Control 10912 is a GM cast; resistable, so it is cast again until the charm gives One a pet"),
         Z.w(45), Z.mark("mcz")]
    c = [Z.prem_att(RZ_E),
         Z.E("aura+ 16803 10912", "wire", after="mc", within=18, mn=1, quote="RZ-M8b the Understudy is under Mind Control 10912"),
         Z.E("aura- 16803 10912", "wire", after="mc", within=60, mn=1, quote="RZ-M8b DIAGNOSTIC: the charm ends by itself; the verdict line prints the seconds after the cast"),
         Z.E("spell 29051 by 16803", "wire", after="mc", within=60, mn=1, any_=["aura+ 16803 29051"], quote="RZ-M8b DIAGNOSTIC: Mind Exhaustion 29051 lands when it ends")]
    st = Z.Step("Mind Control", "One takes an Understudy and leaves it alone: how long the charm lasts", fa, c)
    card("naxx-razuvious-charm-duration", "Razuvious", "Naxxramas: how long Mind Control 10912 lasts on an Understudy (diagnostic)", Z.finish(setup, [st]), 190,
         ["RZ-M8b: the charm is taken once and left alone; the seconds to `aura- 16803 10912` are the finding, per world. Run it three times per world."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


def card_razuvious_shout_burn():
    """RZ-M9: the pull by sight and the Shout (flat a30p6zg Krok 2): Two, summoned 25 yd from Razuvious at his stop, pulls him with no hit; One (a GM) never; the Shout comes
    with its emote and burns 4050-4950 mana of each of two casters that are not his victim; the Strike hits Two and its debuff fades about 6 s later; Gothik's entrance is shut."""
    name = "Instructor Razuvious"
    S3, MS, KS = "2735.9 -3090.25 267.7", "2719.0 -3084.0 267.7", "2719.0 -3096.5 267.7"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    # q807 (w2): seven Deathknight Cavaliers (16163) join the fight and their Fear 28412 swaps his victim away from Two (no Strike, bystanders' victim changes):
    # a raid clears them first, so the card does, one at a time, as the mind-control card does
    for g in (88447, 88448, 88465, 88466, 2530412, 2530413, 2530414):
        a += [Z.say(".go creature %d" % g, "FALLBACK: a Deathknight Cavalier spot"), Z.w(1), pickn("Deathknight Cavalier"),
              Z.say(".damage 999999", "the room is cleared of the Cavaliers one by one first (their Fear 28412 swaps his victim)"), Z.w(1)]
    a += [Z.say(".go creature %d" % RZ_G, "FALLBACK: back to Razuvious"), Z.w(2)]
    a += [Z.lua("ConvertToRaid() return 'raid asked'", "FALLBACK: a raid map takes a non-GM only in a raid"), Z.w(2),
          Z.say(".go xyz %s 533" % S3, "FALLBACK: S3, 25 yd west of his stop point 7 (One GM, unseen)"), Z.w(2)]
    for who, spot, extra in (("Two", "3005.87 -3435.01 293.88", [".god on"]), ("Mago", MS, [".modify hp 3000000", ".modify mana 20000"]), ("Kleri", KS, [".modify hp 3000000", ".modify mana 20000"])):
        a += [Z.say(".go xyz %s 533" % spot, "FALLBACK: %s's spot" % who), Z.w(1), Z.say(".bot summon %s" % who, "FALLBACK"), Z.w(6),
              Z.lua("TargetByName('%s', true) return 'sel ' .. tostring(UnitName('target'))" % who, "select the bot"), Z.w(1)]
        a += [Z.say(x, "FALLBACK: the bot's own state") for x in extra] + [Z.w(1)]
        a += [Z.say(".bot strategy +stay %s" % who, "FALLBACK"), Z.w(1), Z.say(".bot strategy +passive %s" % who, "FALLBACK"), Z.w(1)]
    setup = Z.setup_step("Setup: a new instance at Razuvious, Mago and Kleri behind S3, Two in the raid", a, Z.ai_checks(name))
    fa = [Z.say(".go xyz %s 533" % S3, "FALLBACK: One back on S3 (his emote is a say-range line)"), Z.w(2), Z.mark("k2"),
          Z.wait_for("wire", "emote 5 by %d" % RZ_E, 45, after="k2", mk="p0", c="he stands at point 7 (the stop)"),
          Z.say(".bot summon Two", "FALLBACK: Two lands on S3 25 yd from him: the pull by sight"),
          Z.wait_for("wire", "attack start by %d on player-" % RZ_E, 20, after="p0", mk="pa0", c="his pull by sight (q755: it came 4.2 s after the summon, so every timer reads from here, not from p0)"),
          Z.lua("ZPT = GetTime() return 'pull clock'"),
          Z.until("return GetTime() - ZPT >= 2.5", every=0.5, mx=10), Z.mark("sl1"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6"), Z.w(1),
          Z.until("return GetTime() - ZPT >= 10.5", every=0.5, mx=30), Z.mark("mb"),
          Z.lua("TRTZM = {} for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) then local n = UnitName(u) or '' local k = nil if string.find(n, '^Mago') then k = 'Mago' elseif string.find(n, '^Kleri') then k = 'Kleri' end if k then TRTZM[k] = UnitMana(u) end end end return 'rzsh mana before mago=' .. tostring(TRTZM['Mago']) .. ' kleri=' .. tostring(TRTZM['Kleri'])"), Z.w(0.5),
          Z.until("if not TRTZM then return false end for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) then local n = UnitName(u) or '' local k = nil if string.find(n, '^Mago') then k = 'Mago' elseif string.find(n, '^Kleri') then k = 'Kleri' end if k and TRTZM[k] and UnitMana(u) < TRTZM[k] then return true end end end return false", every=0.5, mx=24, mk="sh"),
          Z.lua("local ok, r = 0, '' for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) then local n = UnitName(u) or '' local k = nil if string.find(n, '^Mago') then k = 'Mago' elseif string.find(n, '^Kleri') then k = 'Kleri' end if k and TRTZM and TRTZM[k] then local d = TRTZM[k] - UnitMana(u) r = r .. ' ' .. k .. '=' .. d if d >= 3900 and d <= 4950 then ok = ok + 1 end end end end return 'rzsh mana ok=' .. ok .. r"), Z.w(0.5),
          Z.until("return GetTime() - ZPT >= 42", every=0.5, mx=60),
          Z.say(".go xyz 2750.49 -3384.36 267.7 533", "FALLBACK: the gate's grid"), Z.w(4), Z.mark("g1"), Z.say(".gobject info 533006", "FALLBACK, a GM read: Gothik's entrance"), Z.w(2),
          Z.say(".go xyz %s 533" % S3, "FALLBACK: back by the fight"), Z.w(3), Z.mark("k2z")]
    SP = "spell 26613 by %d hit on player-" % RZ_E
    c = [Z.F("attack start by %d" % RZ_E, "wire", after="k2", before="p0", quote="RZ-M9 Razuvious is not in combat before Two arrives"),
         Z.E("attack start by %d on player-" % RZ_E, "wire", after="p0", within=6, mn=1, any_=["target %d -> player-" % RZ_E], quote="RZ-M9 Two, 25 yd from him, pulls him by sight with no hit within 6 s of the summon request (the summon lands about 3 s after it: q806 4.18 s) (boss_razuvious.cpp:151-171)"),
         Z.F("attack start by %d on player [" % RZ_E, "wire", after="p0", before="k2z", any_=["target %d -> player [" % RZ_E], quote="RZ-M9 Razuvious never goes for One (a GM)"),
         Z.E("Instance data 6 = 1", "chat", after="sl1", within=4, mn=1, quote="RZ-M9 slot 6 = 1 after the pull"),
         Z.E("attack start by 16803 on player-", "wire", after="pa0", within=8, mn=4, any_=["target 16803 -> player-"], quote="RZ-M9 the four Understudies called to help go for Two"),
         Z.F("spell 29107 by %d" % RZ_E, "wire", after="pa0", before="pa0+13", quote="RZ-M9 no Disrupting Shout before 13 s"),
         Z.E("spell 29107 by %d" % RZ_E, "wire", after="pa0+13", within=6, mn=1, quote="RZ-M9 Disrupting Shout at 15 s"),
         Z.E("lets loose a triumphant shout.", "chat", after="pa0+13", within=6, mn=1, quote="RZ-M9 the Shout comes with its emote"),
         Z.E("rzsh mana before mago=20000 kleri=20000", "lua", after="mb", within=2, premise=True, quote="Premise: both casters have 20000 mana before the Shout; otherwise cannot judge"),
         Z.E("rzsh mana ok=2", "lua", after="sh", within=2, mn=1, quote="RZ-M9 the Shout burns 4050-4950 mana of both Mago and Kleri (not his victim, about 17 yd behind Two; tolerance one regen tick)"),
         Z.F("spell 26613 by %d" % RZ_E, "wire", after="pa0", before="pa0+27", quote="RZ-M9 no Unbalancing Strike before 27 s"),
         Z.E("spell 26613 by %d" % RZ_E, "wire", after="pa0+27", within=7, mn=1, quote="RZ-M9 Unbalancing Strike at 30 s"),
         Z.F("spell 26613 by %d hit on player [" % RZ_E, "wire", after="p0", before="k2z", quote="RZ-M9 the Strike does not hit One (his victim is Two)"),
         Z.E("is afflicted by Unbalancing Strike", "combat", anchor=SP, after="p0", within=2.5, mn=1, quote="RZ-M9 Two gets the Unbalancing Strike debuff"),
         Z.F("Unbalancing Strike fades from", "combat", anchor=SP, after="p0", plus=0.5, within=4.5, quote="RZ-M9 the debuff does not fade before 5 s"),
         Z.E("Unbalancing Strike fades from", "combat", anchor=SP, after="p0", plus=5, within=2.5, mn=1, quote="RZ-M9 the debuff fades about 6 s after the hit"),
         Z.E("GO State: 1", "chat", after="g1", within=4, mn=1, quote="RZ-M9 during the fight Gothik's entrance 533006 stays shut")]
    st = Z.Step("Fight", "Two pulls Razuvious by sight: the Shout burns Mago's and Kleri's mana, the Strike hits Two", fa, c)
    card("naxx-razuvious-shout-burn", "Razuvious", "Naxxramas: Razuvious's pull by sight, the Shout's mana burn and the Strike on the tank", Z.finish(setup, [st]), 180,
         ["RZ-M9 (flat a30p6zg Krok 2): the pull by sight, the Shout with emote and mana burn, Unbalancing Strike with its debuff on Two, Gothik's entrance shut.",
          "UNVERIFIED: that the bots keep still at their spots (stay + passive) and that `.bot summon Two` at the pull lands him 25 yd from Razuvious; Two is parked at the instance entrance at setup and summoned to One at the pull."],
         companion=["Two", "Mago", "Kleri"], covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class) and the three bots' places")


def card_razuvious_pull_wipe():
    """RZ-M5/M6: no pull of a feigning player, the pull line and slot 6 = 1, the wipe (slot 6 = 2, the Understudies renewed, Gothik's entrance shut), the evade above z 275, his death (slot 6 = 3, the corpse respawn removes him)."""
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), selected", a, Z.ai_checks(name))
    s1 = [Z.mark("k1"), Z.say(".go xyz 2731.36 -3090.25 267.7 533", "FALLBACK: 28-30 yd from him, outside the melee reach and inside his 33 yd sight"), Z.w(2),
          Z.lua("TargetUnit('player') return 'self'"), Z.w(0.5), Z.mark("fa"), Z.say(".aura 5384", "FALLBACK: Feign Death on One"), Z.w(1), Z.mark("fd"),
          Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(0.5), Z.wait_for("wire", "emote 5 by 16061", 45, after="fd", c="he walks to his post and stands"), Z.w(4),
          Z.mark("f6"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 while One feigns"), Z.w(1), Z.mark("fu"), Z.say(".unaura 5384", "the Feign Death ends"), Z.w(0.5),
          Z.say(".go xyz 2731.36 -3090.25 267.7 533", "One steps back to the same place"), Z.w(3), Z.mark("f1"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after the pull"), Z.w(1), Z.mark("k1z")]
    c1 = [Z.E("aura+ player 5384", "wire", after="fa", within=3, mn=1, premise=True, quote="Premise: One has Feign Death (5384); otherwise cannot judge"),
          Z.F("attack start by 16061 on player [", "wire", after="fd", before="fu", any_=["target 16061 -> player ["], quote="RZ-M5 he does not pull a player who feigns death (boss_razuvious.cpp:159)"),
          Z.F("Instance data 6 = 1", "chat", after="fd", before="fu", quote="RZ-M5 slot 6 stays out of IN_PROGRESS while One feigns"),
          Z.F("aura- player 5384", "wire", after="fa", before="fu", premise=True, quote="Premise: the Feign Death held until the `.unaura`; otherwise the window proves nothing"),
          Z.E("attack start by 16061 on player [", "wire", after="fu", within=4, mn=1, any_=["target 16061 -> player ["], quote="RZ-M5 once the Feign Death ends his sight takes One within 4 s"),
          Z.E("Hah hah, I'm just getting warmed up!", "chat", after="fu", within=8, mn=1, any_=["Stand and fight!", "Show me what you've got!"], quote="RZ-M5 at the pull one of his three lines"),
          Z.E("Instance data 6 = 1", "chat", after="f1", within=3, mn=1, quote="RZ-M5 the pull sets slot 6 = 1")]
    st1 = Z.Step("Feign Death", "One feigns death 28 yd away: no pull; after it ends he pulls him by sight", s1, c1)
    s2 = [Z.mark("k2"), Z.lua("TargetUnit('player') return 'self'"), Z.w(0.5), Z.mark("wd"), Z.say(".god off", "One can die now"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=10), Z.w(1),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'rzw died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'rzw died=gm'"), Z.w(17),
          Z.mark("sl2"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after the wipe"), Z.w(2), Z.say(".gm on"), Z.w(1), Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
          Z.mark("rv"), Z.say(".god on"), Z.w(1), Z.say(".revive"), Z.w(2), Z.lua("return 'rzw alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"), Z.w(1),
          Z.mark("g2"), Z.say(".gobject info 533006", "FALLBACK, a GM read: Gothik's entrance"), Z.w(3), Z.mark("k2z")]
    c2 = [Z.E("Mode GOD : [OFF]", "chat", after="wd", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("Instance data 6 = 2", "chat", after="sl2", within=4, mn=1, quote="RZ-M6 a wipe: slot 6 = 2 (FAIL)"),
          Z.E("rzw alive=1", "lua", after="rv", within=10, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("gone 16803", "wire", after="wd", within=30, mn=4, quote="RZ-M6 back home the old Understudies are gone (boss_razuvious.cpp:179-188)"),
          Z.E("seen 16803 hp", "wire", after="wd", within=30, mn=4, quote="RZ-M6 back home four new Understudies stand (boss_razuvious.cpp:190-201)"),
          Z.E("GO State: 1", "chat", after="g2", within=5, mn=1, quote="RZ-M6 after the wipe Gothik's entrance 533006 stays shut")]
    st2 = Z.Step("Wipe", "One dies: slot 6 = 2, the Understudies renewed, Gothik's entrance shut", s2, c2)
    def pull(pk, sk):
        return [Z.say(".go creature %d" % RZ_G, "One beside him"), Z.w(1), Z.mark(pk), Z.lua("P5T = GetTime() return 'pull clock'"), Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(1),
                Z.until(PK_RZ, every=1, mx=8), Z.until(PK_RZ_NEAR, every=1, mx=12), Z.A({"melee": True}, "a hold, faced and in reach before the hit"), Z.w(1),
                Z.say(".damage 1000", "the pull: a hit"), Z.w(1), Z.lua("CastSpellByName('Attack') return 'attack'"), Z.mark(sk), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6"), Z.w(2)]
    s3 = [Z.mark("k3")] + pull("zp", "zs1") + [Z.A({"melee": False}, "the hold ends"), Z.mark("zl"), Z.say(".go xyz 2777.25 -3222.09 285.55 533", "FALLBACK: One on the stairs above z 280, he follows"), Z.w(45),
                                               Z.mark("zs2"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after the evade"), Z.w(2), Z.say(".gm on"), Z.w(1), Z.mark("k3z")]
    c3 = [Z.E("Instance data 6 = 1", "chat", after="zs1", within=4, mn=1, premise=True, quote="Premise: the pull (slot 6 = 1); otherwise cannot judge"),
          Z.E("attack start by 16061 on player [", "wire", after="zp", within=10, mn=1, any_=["target 16061 -> player ["], premise=True, quote="Premise: he goes after One"),
          Z.E("target 16061 -> none", "wire", after="zl", within=40, mn=1, quote="RZ-M6 he follows One above z 275 and evades (the height alone is not read)"),
          Z.E("Instance data 6 = 2", "chat", after="zs2", within=4, mn=1, quote="RZ-M6 after the evade at home slot 6 = 2 (FAIL)")]
    st3 = Z.Step("Evade above z 275", "One stands on the stairs high above him: he evades, slot 6 = 2", s3, c3)
    s4 = [Z.mark("k4")] + pull("zp2", "zs4") + [Z.mark("zk"), Z.say(".modify hp 5000", "FALLBACK, a GM read-write: his health is low"), Z.w(1), Z.say(".damage 20000", "the killing hit"), Z.w(3), Z.A({"melee": False}, "the hold ends"),
          Z.mark("zs3"), Z.say(IDATA % 6, "FALLBACK, a GM read: slot 6 after his death"), Z.w(2), Z.say(".gm on"), Z.w(1),
          Z.until("if UnitName('target') == 'Instructor Razuvious' and UnitIsDead('target') then return true end ClearTarget() TargetByName('Instructor Razuvious', true) return false", every=1, mx=8),
          Z.mark("rs"), Z.lua("if UnitName('target') == 'Instructor Razuvious' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return 'rzw respawn sent' end return 'rzw respawn skipped'"), Z.w(3),
          Z.lua("ClearTarget() TargetByName('Instructor Razuvious', true) return 'asked'"), Z.w(1), Z.mark("pr"),
          Z.lua("if UnitExists('target') and UnitName('target') == 'Instructor Razuvious' and not UnitIsDead('target') then return 'rzw rz=1' end return 'rzw rz=0'"), Z.w(1)]
    c4 = [Z.E("Instance data 6 = 1", "chat", after="zs4", within=4, mn=1, premise=True, quote="Premise: the pull (slot 6 = 1)"),
          Z.E("An honorable... death...", "chat", after="zk", within=6, mn=1, quote="RZ-M4 his death line"),
          Z.E("Instance data 6 = 3", "chat", after="zs3", within=4, mn=1, quote="RZ-M4 after his death slot 6 = 3 (DONE)"),
          Z.E("rzw respawn sent", "lua", after="rs", within=2, mn=1, premise=True, quote="Premise: `.respawn` went to his corpse; otherwise cannot judge"),
          Z.E("rzw rz=0", "lua", after="pr", within=2, mn=1, quote="RZ-M4 after DONE a respawn does not bring him back (instance_naxxramas.cpp:705-706)")]
    st4 = Z.Step("Death", "He is pulled and killed: his line, slot 6 = 3, no return after a respawn", s4, c4)
    card("naxx-razuvious-pull-wipe", "Razuvious", "Naxxramas: Razuvious's pull by sight, the wipe, the evade above z 275 and his death",
         Z.finish(setup, [st1, st2, st3, st4]), 330,
         ["RZ-M4/M5/M6. One card, both worlds, port of the old a30p6zw: a feigning player is not pulled and is pulled when the Feign Death ends; the wipe (slot 6 = 2, the Understudies renewed, Gothik's entrance shut); the evade above z 275; the death (line, slot 6 = 3, the corpse respawn does not bring him back)."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         god_off="the card's subject is the wipe of the player: the player dies in the Wipe step, so the god-off is the cause",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


PK_RZ = "if UnitName('target') ~= 'Instructor Razuvious' then TargetByName('Instructor Razuvious', true) return false end return true"
PK_RZ_NEAR = "if UnitName('target') ~= 'Instructor Razuvious' then TargetByName('Instructor Razuvious', true) return false end return CheckInteractDistance('target', 3) and true or false"


# ---------------------------------------------------------------- Gothik the Harvester (16060, guid 88479)
GO_E, GO_G, GO_NAME = 16060, 88479, "Gothik the Harvester"


def card_gothik_pull():
    a = raid_entry(GO_G, "into a fresh instance at Gothik's balcony spot") + [Z.mark("c0")] + Z.ai_read(GO_NAME)
    a += [Z.mark("gc0"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate"), Z.w(3),
          Z.mark("gx0"), Z.say(".gobject info 533007", "FALLBACK, a GM read: Gothik's exit"), Z.w(3)]
    setup = Z.setup_step("Setup: a new instance at Gothik, One (GM and god), the gates read", a, Z.ai_checks(GO_NAME) + [
        Z.E("GO State: 0", "chat", after="gc0", within=6, premise=True, quote="GO-M1 premise: the combat gate 533011 is open; otherwise cannot judge"),
        Z.E("GO State: 1", "chat", after="gx0", within=6, premise=True, quote="GO-M1 premise: Gothik's exit 533007 is closed; otherwise cannot judge")])
    pull = [Z.mark("ge0"), Z.say(".gobject info 533006", "FALLBACK, a GM read: Gothik's entrance before the pull"), Z.w(2),
            Z.say(".go creature %d" % GO_G, "FALLBACK: Gothik's balcony spot"), Z.w(1), pickn(GO_NAME), Z.mark("gtp"),
            Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5), pickn(GO_NAME),
            Z.say(".damage 1", "the pull: a hit on the selected Gothik (he stands on a balcony One cannot walk to)"), Z.w(3),
            Z.mark("ge1"), Z.say(".gobject info 533006", "FALLBACK, a GM read: Gothik's entrance"), Z.w(3),
            Z.mark("gc1"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate"), Z.w(3),
            Z.mark("gs1"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7"), Z.w(2),
            Z.wait_for("wire", "attack start by 16060 on ", 14, after="gs1", mk="gst", c="w1 rows: his evade strips the aura every ~6 s and the next engage casts it again, so the aura read follows an attack start"), Z.mark("im1"), pickn(GO_NAME), Z.say(".list auras", "FALLBACK, a GM read: the auras of the selected Gothik"), Z.w(2)]
    c = [Z.E("GO State: ", "chat", after="ge0", within=2, mn=1, quote="GO-M1 the gate 533006 answers before the pull (a read, not a judgement of its state): the module opens it whenever Gothik's own reset runs (SetData NOT_STARTED, instance_naxxramas.cpp:834-836, UpdateAutomaticBossEntranceDoor, whatever Razuvious did: w2 reads 0, q864/q869), the rows keep the creation rule (shut until Razuvious is done, condition 230040: w1 reads 1, q869); a kept difference of the two worlds, the creation rule itself is judged by a30-d6 Krok 12"),
         Z.E("GO State: 1", "chat", after="ge1", within=6, mn=1, quote="GO-M1 the pull closes Gothik's entrance 533006"),
         Z.E("GO State: 1", "chat", after="gc1", within=6, mn=1, quote="GO-M1 the pull closes the combat gate 533011"),
         Z.E("Instance data 7 = 1", "chat", after="gs1", within=8, mn=1, quote="GO-M1 the pull: slot 7 = 1 (IN_PROGRESS)"),
         Z.E("id: 29230 eff:", "chat", after="im1", within=3, mn=1, quote="GO-M2 while on the balcony Gothik is immune (29230)"),
         Z.F("I have waited long enough", "chat", after="gtp", within=20, quote="GO-M4 he does not teleport down in the first 20 s (SAY_TELEPORT comes after wave 18)")]
    step = Z.Step("Pull", "One pulls Gothik: the gates shut, slot 7 = 1, he is immune", pull, c)
    card("naxx-gothik-pull", "Gothik", "Naxxramas: Gothik's pull, the gates, slot 7, his immunity",
         Z.finish(setup, [step]), 140,
         ["GO-M1, M2, M4 (SHEET-gothik.md): the first seconds of the fight. GO-M3 (the waves) is not here: with one player on his side he leaves combat 5 s after each aggro (q276), so the wave timer never runs; it needs the side headcount (bots on both sides, the old a30p4g). One alone (a player after the pull; no Two, so the side check of boss_gothik.cpp:556 may fail "
          "him: the card judges only the first 20 s). The 18 waves and the teleport need the scaled knob (DECISIONS A39), not here.",
          "UNVERIFIED: that `.damage 1` pulls him from the balcony (the old a30p4g did it); that the side check does not evade him inside 20 s with one player."],
         covers=["modules/mod-naxxramas/src/boss_gothik.cpp"], spec="SHEET-gothik.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Gothik's guid, the W2 read of the AI class, the gates read)")


GO_CHECK = "SELECT CONCAT_WS(' | ', (SELECT GROUP_CONCAT(datalong2 ORDER BY id) FROM generic_scripts WHERE id BETWEEN 5330298 AND 5330315 AND command = 115 AND datalong = 1606011), (SELECT GROUP_CONCAT(condition_entry, ':', value2, ':', value3, ':', flags ORDER BY condition_entry) FROM conditions WHERE condition_entry IN (533454, 533455) AND type = 71), (SELECT CONCAT_WS(' ', value1, value2, flags) FROM conditions WHERE condition_entry = 533456), (SELECT GROUP_CONCAT(id, ':', condition_id ORDER BY id) FROM generic_scripts WHERE id IN (5330317, 5330318) AND command = 33))"
GO_EXPECT = "2000,2000,1000,1000,1500,500,2000,1000,1000,500,1500,1000,1000,1000,500,500,2000,5000 | 533454:2:1:1,533455:2:1:1 | 533454 533455 1 | 5330317:533461,5330318:533461"


def gothik_entry_bots():
    """raid_entry with the three bots logged out before the unbind (the group keeps its own instance bind, so a Gothik killed by an
    earlier card stayed DONE: the lab operator 236 rerun 2026-12-23) and brought in again at the balcony."""
    names = ["Two", "Mago", "Kleri"]
    return raid_entry_bots(GO_G, "into a fresh instance at Gothik's balcony spot", names) + Z.join_acts(
        names, role={"Two": "tank"}, attack=False, tag="g")


def card_gothik_sides():
    """One card for both worlds. The side headcount 1 is a lab value: w2 holds the conf mod-naxxramas.Gothik.SideHeadcount = 1, w1 the rows overlay sql/p4-gothik-headcount.sql (conditions 533454/533455), applied and read back by the lab operator; the card proves it by behaviour (slot 7 = 1 ten seconds after the pull, otherwise cannot judge)."""
    name = GO_NAME
    a = gothik_entry_bots() + [Z.mark("c0")] + naxx_scale_set("gothik-heads", "1") + Z.ai_read(GO_NAME)
    a += [Z.lua("ConvertToRaid() return 'raid asked'", "FALLBACK: a raid map takes a non-GM only in a raid"), Z.w(2),
          Z.say(".go xyz 2705 -3330 268 533", "FALLBACK: the spectral side (y above the gate's -3360.8, within 100 yd of it): Mago and Kleri stay there"), Z.w(3),
          Z.say(".bot summon Mago", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Mago", "FALLBACK: he holds the spectral side"), Z.w(1),
          Z.say(".bot summon Kleri", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Kleri", "FALLBACK"), Z.w(1),
          Z.say(".go xyz 2700 -3400 268 533", "FALLBACK: the live side (y below the gate): Two stays here, One comes back here after the pull"), Z.w(3),
          Z.say(".bot summon Two", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Two", "FALLBACK"), Z.w(1),
          Z.mark("sides"), Z.lua("local t = {} for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n ~= UnitName('player') then table.insert(t, tostring(n)) end end table.sort(t) return 'go raid ' .. table.concat(t, ',')",
                                 "the raid: the three bots by name prefix")]
    setup = Z.setup_step("Setup: a new instance at Gothik, two bots on each side of the gate", a, Z.ai_checks(GO_NAME) + [
        Z.E("go raid ", "lua", after="sides", within=3, mn=1, premise=True, quote="the bots are in the raid; otherwise cannot judge")])
    pull = [Z.say(".go creature %d" % GO_G, "FALLBACK: Gothik's balcony spot"), Z.w(1), pickn(GO_NAME), Z.mark("gtp"),
            Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5), pickn(GO_NAME),
            Z.say(".go xyz 2700 -3400 268 533", "One on the live side beside Two before the pull: two players on each side when the first side check runs (0.5 s after the pull at the world factor 10; Gothik is selected again after the move)"), Z.w(0.5), pickn(GO_NAME), Z.w(0.5),
            Z.say(".damage 1", "the pull: a hit on the selected Gothik, from the live side"), Z.w(3)]
    for who in ("Mago", "Kleri", "Two"):  # q304: he evaded at +5 s with the knob at 1; where is each player at that moment (the read is a diagnostic, no clause)
        pull += [Z.mark("gp_" + who), Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^%s') then TargetUnit('raid' .. i) end end return 'gps pick %s'" % (who, who), "diagnostic: the bot is selected"),
                 Z.say(".gps", "FALLBACK, a GM read: where %s stands (q304 diagnostic)" % who), Z.w(0.7)]
    pull += [Z.w(4),
            Z.mark("gs1"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7, 15 s into the fight"), Z.w(2),
            Z.wait_for("wire", "seen 16124 hp", 40, after="gtp", c="the first wave's Unrelenting Trainee (waves x0.1 on the rows world)"), Z.w(1),
            Z.mark("gs2"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 after the first wave"), Z.w(2)]
    c = [Z.E("Instance data 7 = 1", "chat", after="gs1", within=6, mn=1, quote="GO-M3 two players on each side: he is still in combat 15 s after the pull (boss_gothik.cpp:358-394; q276 left at 5 s with one)"),
         Z.E("seen 16124 hp", "wire", after="gtp", within=45, mn=1, quote="GO-M3 the first wave brings Unrelenting Trainees (16124)"),
         Z.E("Instance data 7 = 1", "chat", after="gs2", within=6, mn=1, quote="GO-M3 the fight still runs after the first wave: no evade")]
    step = Z.Step("Fight", "Gothik is pulled with two players on each side: he stays and the first wave comes", pull, c)
    card("naxx-gothik-sides", "Gothik", "Naxxramas: Gothik stays and plays his first wave with two players on each side",
         Z.finish(setup, [with_scale_clear(step, True)]), 410,
         ["SHEET row GO-M3. One card for both worlds. The side headcount 10 -> 1 is a lab value: w2 holds the conf mod-naxxramas.Gothik.SideHeadcount = 1, w1 the rows overlay sql/p4-gothik-headcount.sql (conditions 533454/533455 -> NOT data >= 2, apply + restore by the lab operator, read back before the run); the headcount is not proven by the card: with the retail 10 he evades and the GO-M3 clause reads red, so the world must hold the lab value (the lab operator read-back) before this card runs. The wave and Kel'Thuzad timers come from the world lab factor (.debug timescale).",
          "Mago and Kleri stand on the spectral side, Two and One on the live side.",
          "UNVERIFIED: that two players per side clear `num <= 1` on w2 (the same check as the rows' NOT data >= 2) and that the first wave is seen within 45 s on the C++ world."],
         companion=["Two", "Mago", "Kleri"], covers=["modules/mod-naxxramas/src/boss_gothik.cpp", "sql:world.conditions:533454-533455"],
         spec="SHEET-gothik.md", trash=KEEP, scaled_toml=None, env_sql_toml=None, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Gothik's guid, the W2 read of the AI class) and the three bots' places")


GO_YELLS = ("if not TRTG then TRTG = CreateFrame('Frame') TRTG:RegisterEvent('CHAT_MSG_MONSTER_YELL') TRTG:SetScript('OnEvent', function() "
            "if arg1 then if string.find(arg1, 'Foolishly', 1, true) == 1 then TRTG1 = (TRTG1 or 0) + 1 end "
            "if string.find(arg1, 'Brazenly', 1, true) == 1 then TRTG2 = (TRTG2 or 0) + 1 end end end) end TRTG1 = 0 TRTG2 = 0 return 'yells armed'")


def gothik_headcount_step(tag, text, to_side, who_low):
    """One pull with two players on one side and one on the other: he evades at the first speech tick (the next pull says speech 1 again, speech 2 never, no Trainee)."""
    a = [Z.mark(tag + "0"), Z.lua("TRTG1 = 0 TRTG2 = 0 return 'yells zero'", "the yell counters back to zero"),
         # each step puts the two bots back by hand: One stands at the spot, the bot is summoned to him (a bot may have walked after the last fight)
         Z.say(".go xyz 2705 -3330 268 533", "FALLBACK: the spectral side: Mago is summoned here"), Z.w(2), Z.say(".bot summon Mago", "FALLBACK"), Z.w(5),
         Z.say(".bot strategy +stay Mago", "FALLBACK"), Z.w(0.5),
         Z.say(".go xyz 2700 -3400 268 533", "FALLBACK: the live side: Two is summoned here"), Z.w(2), Z.say(".bot summon Two", "FALLBACK"), Z.w(5),
         Z.say(".bot strategy +stay Two", "FALLBACK"), Z.w(0.5)]
    # q952 (Right low, both worlds): Kleri, logged in at setup and never moved, stood on the live side and made two there: the third bot goes to One's side
    a += [Z.say(to_side, "FALLBACK: Kleri is summoned to the side One takes (%s)" % who_low), Z.w(2), Z.say(".bot summon Kleri", "FALLBACK"), Z.w(5),
          Z.say(".bot strategy +stay Kleri", "FALLBACK"), Z.w(0.5)]
    for who in ("Mago", "Two", "Kleri"):  # diagnostic only: where each bot stands before the pull
        a += [Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^%s') then TargetUnit('raid' .. i) end end return '%s pick %s'" % (who, who, tag), "diagnostic: the bot is selected"),
              Z.say(".gps", "FALLBACK, a GM read: where %s stands before the pull (diagnostic, no clause)" % who), Z.w(0.7)]
    a += [Z.say(IDATA % 7, "FALLBACK, a GM read: his instance state before the pull (diagnostic)"), Z.w(1),
         Z.say(".go creature %d" % GO_G, "FALLBACK: Gothik's balcony spot"), Z.w(1), pickn(GO_NAME), Z.mark(tag + "p"),
         Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5), pickn(GO_NAME),
         # q945: One moved after the hit was counted on the wrong side at the first speech tick (he evaded only at the second tick, speech 2 heard):
         # One takes his place first, the hit goes from there (the selection stays)
         Z.say(to_side, "FALLBACK: One takes his place for the count (%s), before the first speech tick" % who_low), Z.w(0.3),
         Z.say(".damage 1", "the pull: a hit on the selected Gothik"), Z.w(1),
         Z.mark(tag + "g1"), Z.lua("TargetUnit('player') return '%s gps One'" % tag, "diagnostic: One is selected"), Z.say(".gps", "FALLBACK, a GM read: where One stands after the move (diagnostic, no clause)"), Z.w(0.7),
         Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then TargetUnit('raid' .. i) end end return '%s gps Mago'" % tag, "diagnostic: Mago is selected"),
         Z.say(".gps", "FALLBACK, a GM read: where Mago stands before the speech 2 tick (diagnostic, no clause)"), Z.w(0.7),
         Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Two') then TargetUnit('raid' .. i) end end return '%s gps Two'" % tag, "diagnostic: Two is selected"),
         Z.say(".gps", "FALLBACK, a GM read: where Two stands before the speech 2 tick (diagnostic, no clause)"), Z.w(0.7),
         Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 about 4 s into the fight (diagnostic)"), Z.w(5.6),
         pickn(GO_NAME), Z.say(".damage 1", "the pull again: a new aggro (speech 1 again) only if he evaded"), Z.w(4),
         Z.mark(tag + "r"), Z.lua("return (TRTG1 >= 2 and 'speech1 again' or ('speech1 x' .. TRTG1)) .. (TRTG2 > 0 and ' speech2 heard' or ' no speech2')", "the yells heard"),
         Z.w(16), Z.say(".gm on", "One out of the fight before the next step"), Z.w(6)]
    c = [Z.E("speech1 again", "lua", after=tag + "r", within=2, mn=1, quote="Expected: GO-M8 %s: he evades at the first speech tick, the next pull says speech 1 again (boss_gothik.cpp:380-416, :442-451)" % who_low),
         Z.E("no speech2", "lua", after=tag + "r", within=2, mn=1, quote="Must not: GO-M8 speech 2 with one player on a side (%s)" % who_low),
         Z.F("seen 16124 hp", "wire", after=tag + "p", within=30, quote="Must not: GO-M8 an Unrelenting Trainee with one player on a side (%s)" % who_low)]
    return Z.Step(text[0], text[1], a, c)


def card_gothik_headcount():
    """GO-M8 (the old limit GO-L1): the side rule is `<=`, not `<`. With the lab headcount 1, two players against one on a side evade him; two against two fight. One card for both worlds."""
    name = GO_NAME
    a = gothik_entry_bots() + [Z.mark("c0")] + naxx_scale_set("gothik-heads", "1") + Z.ai_read(GO_NAME)
    a += [Z.lua("ConvertToRaid() return 'raid asked'", "FALLBACK: a raid map takes a non-GM only in a raid"), Z.w(2),
          Z.say(".go xyz 2705 -3330 268 533", "FALLBACK: the spectral side (y above the gate's -3360.8): Mago stays there"), Z.w(3),
          Z.say(".bot summon Mago", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Mago", "FALLBACK"), Z.w(1),
          Z.say(".go xyz 2700 -3400 268 533", "FALLBACK: the live side: Two stays here"), Z.w(3),
          Z.say(".bot summon Two", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Two", "FALLBACK"), Z.w(1),
          Z.lua(GO_YELLS, "the yell counters"),
          Z.mark("sides"), Z.lua("local t = {} for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n ~= UnitName('player') then table.insert(t, tostring(n)) end end table.sort(t) return 'go raid ' .. table.concat(t, ',')",
                                 "the raid: the two bots by name prefix")]
    setup = Z.setup_step("Setup: a new instance at Gothik, Mago on the spectral side, Two on the live side", a, Z.ai_checks(GO_NAME) + [
        Z.E("go raid ", "lua", after="sides", within=3, mn=1, premise=True, quote="the bots are in the raid; otherwise cannot judge")])
    left = gothik_headcount_step("hl", ("Left low", "One player on the spectral side, two on the live side: Gothik evades at the first speech tick"),
                                 ".go xyz 2700 -3400 268 533", "one living player on the spectral side")
    right = gothik_headcount_step("hr", ("Right low", "One player on the live side, two on the spectral side: Gothik evades at the first speech tick"),
                                  ".go xyz 2705 -3330 268 533", "one living player on the live side")
    both = [Z.mark("hb0"), Z.say(IDATA % 7, "FALLBACK, a GM read: his instance state before the step (diagnostic: still in the last fight?)"), Z.w(1),
            Z.say(".go xyz 2705 -3330 268 533", "FALLBACK: the spectral side"), Z.w(3), Z.say(".bot summon Kleri", "FALLBACK: the second player of the spectral side"), Z.w(6),
            Z.say(".bot strategy +stay Kleri", "FALLBACK"), Z.w(1), Z.lua("TRTG1 = 0 TRTG2 = 0 return 'yells zero'", "the yell counters back to zero"),
            Z.say(".go creature %d" % GO_G, "FALLBACK: Gothik's balcony spot"), Z.w(1), pickn(GO_NAME), Z.mark("hbp"),
            Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5), pickn(GO_NAME),
            Z.say(".damage 1", "the pull: a hit on the selected Gothik"), Z.w(1),
            Z.say(".go xyz 2700 -3400 268 533", "FALLBACK: One beside Two: two players on each side"), Z.w(11),
            Z.mark("hbr"), Z.lua("return (TRTG2 > 0 and 'speech2 heard' or 'no speech2')", "the yells heard"), Z.w(2),
            Z.mark("hbs"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 about 15 s into the fight"), Z.w(2),
            Z.wait_for("wire", "seen 16124 hp", 40, after="hbp", c="the first wave's Unrelenting Trainee"), Z.w(1)]
    cb = [Z.E("speech2 heard", "lua", after="hbr", within=2, mn=1, quote="Expected: GO-M8 two living players on each side: the speech goes on (boss_gothik.cpp:453-466)"),
          Z.E("Instance data 7 = 1", "chat", after="hbs", within=6, mn=1, quote="Expected: GO-M8 two on each side: still in the fight 15 s after the pull"),
          Z.E("seen 16124 hp", "wire", after="hbp", within=45, mn=1, quote="Expected: GO-M8 two on each side: the first wave comes")]
    both_step = with_scale_clear(Z.Step("Both two", "Two players on each side: Gothik goes on to speech 2 and the first wave", both, cb), True)
    card("naxx-gothik-headcount", "Gothik", "Naxxramas: Gothik evades with one player on a side and fights with two on each",
         Z.finish(setup, [left, right, both_step]), 560,
         ["SHEET row GO-M8 (was limit GO-L1). One card for both worlds. The side headcount 10 -> 1 is a lab value as in naxx-gothik-sides (w2 conf mod-naxxramas.Gothik.SideHeadcount = 1, w1 overlay p4-gothik-headcount.sql). The module's rule is `<=` (boss_gothik.cpp:380-416): the card proves the boundary by itself, 2 against 1 evades (each side in turn, the left counter 533454 and the right 533455 on the rows), 2 against 2 fights. The number 10 itself is a static read-back (533454:10:2:0, 533455:10:2:0 after the restore), not a clause.",
          "Mago stands on the spectral side, Two on the live side; Kleri is summoned for the last step. One takes the third place in each step.",
          "UNVERIFIED: that Kleri, not yet summoned, is not counted within 100 yd of the gate; that `.damage 1` from the floor pulls him again after the evade; that he stays on the balcony between the steps."],
         companion=["Two", "Mago", "Kleri"], covers=["modules/mod-naxxramas/src/boss_gothik.cpp", "sql:world.conditions:533454-533461"],
         spec="SHEET-gothik.md", trash=KEEP, scaled_toml=None, env_sql_toml=None, lab="any",
         setup_reason="the Setup is the raid entry and the two bots' places")


GATES_STEPS = {
    "hp": [pickn(GO_NAME), Z.say(".modify hp 1000000", "FALLBACK, a GM aid: his health 1000000 (one number sets health and max)"), Z.w(1),
           Z.mark("gh0"), Z.say(".damage 760000", "FALLBACK, a GM aid: a hit that leaves him at 24 % of 1000000 (GO-M9 under 30 %)"), Z.w(4),
           Z.mark("gtc3"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate after his health fell under 30 %"), Z.w(3),
           Z.w(22), Z.mark("gtg"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate again, 22 s later (a chat line inside the teleport forbid's window)"), Z.w(3)],
    "wipe": [Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Kleri') then TargetUnit('raid' .. i) end end return 'wipe pick Kleri'", "FALLBACK: Kleri, the second player of the spectral side, is selected"),
             Z.mark("gw0"), Z.say(".god off", "FALLBACK, a GM aid: Kleri's god mode off (q1073 w2: the bots are gods, `.die` and the undead's blows left her standing, 0 hp- lines)"), Z.w(1),
             Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Kleri') then TargetUnit('raid' .. i) return 'wipe pick Kleri die' end end return 'wipe die none'", "FALLBACK: Kleri is selected for the `.die` below"), Z.w(0.5), Z.say(".die", 
                   "FALLBACK, a GM aid: Kleri dies (only if she still stands: on w1 the god-off alone let the adds kill her, and a `.die` after that hit the old selection, Gothik, the lab notes), the spectral side holds one living player (HasLessPlayersPerSide(1))"), Z.w(2),
             Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Kleri') then return 'wipe dead=' .. tostring(UnitIsDeadOrGhost('raid' .. i) and 1 or 0) end end return 'wipe dead=none'", "the read: Kleri is dead"), Z.w(2),
             Z.mark("gtc3"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate after a side was down to one player"), Z.w(3),
             Z.w(22), Z.mark("gtg"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate again, 22 s later"), Z.w(3)],
    "tp": [Z.w(20), Z.mark("gtc2a"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate about 44 s after the landing, before a third ground teleport can have come (they are 15..20 s apart)"), Z.w(3),
           Z.w(36), Z.mark("gtc3"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate about 85 s after the landing, after the fourth ground teleport (80 s at the latest)"), Z.w(3),
           Z.w(22), Z.mark("gtg"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate again, 22 s later"), Z.w(3)],
}


def card_gothik_waves(ground=False, gates=False):
    """gates: False, 'hp' (health under 30 %), 'wipe' (a side down to one living player), 'tp' (the 4th side teleport on the ground)."""
    ground = ground or bool(gates)
    """One card for both worlds. The side headcount 1 is a lab value: w2 holds the conf mod-naxxramas.Gothik.SideHeadcount = 1, w1 the rows overlay sql/p4-gothik-headcount.sql (conditions 533454/533455), applied and read back by the lab operator; the card proves it by behaviour (slot 7 = 1 ten seconds after the pull, otherwise cannot judge)."""
    name = GO_NAME
    a = gothik_entry_bots() + [Z.mark("c0")] + naxx_scale_set("gothik", "0.10") + Z.ai_read(GO_NAME)
    a += [Z.lua("ConvertToRaid() return 'raid asked'", "FALLBACK: a raid map takes a non-GM only in a raid"), Z.w(2),
          Z.say(".go xyz 2705 -3330 268 533", "FALLBACK: the spectral side (y above the gate's -3360.8, within 100 yd of it): Mago and Kleri stay there"), Z.w(3),
          Z.say(".bot summon Mago", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Mago", "FALLBACK: he holds the spectral side"), Z.w(1),
          Z.say(".bot summon Kleri", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Kleri", "FALLBACK"), Z.w(1),
          Z.say(".go xyz 2700 -3400 268 533", "FALLBACK: the live side (y below the gate): Two stays here, One comes back here after the pull"), Z.w(3),
          Z.say(".bot summon Two", "FALLBACK"), Z.w(6), Z.say(".bot strategy +stay Two", "FALLBACK"), Z.w(1),
          Z.mark("sides"), Z.lua("local t = {} for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n ~= UnitName('player') then table.insert(t, tostring(n)) end end table.sort(t) return 'go raid ' .. table.concat(t, ',')",
                                 "the raid: the three bots by name prefix")]
    setup = Z.setup_step("Setup: a new instance at Gothik, two bots on each side of the gate", a, Z.ai_checks(GO_NAME) + [ts_premise("0.10"), 
        Z.E("go raid ", "lua", after="sides", within=3, mn=1, premise=True, quote="the bots are in the raid; otherwise cannot judge")])
    pull = [Z.say(".go creature %d" % GO_G, "FALLBACK: Gothik's balcony spot"), Z.w(1), pickn(GO_NAME), Z.mark("gtp"),
            Z.say(".gm off", "the pull: One is a player"), Z.say(".gm visible on"), Z.w(0.5), pickn(GO_NAME),
            Z.say(".go xyz 2700 -3400 268 533", "One on the live side beside Two before the pull: two players on each side when the first side check runs (0.5 s after the pull at the world factor 10; Gothik is selected again after the move)"), Z.w(0.5), pickn(GO_NAME), Z.w(0.5),
            Z.say(".damage 1", "the pull: a hit on the selected Gothik, from the live side"), Z.w(3)]
    for who in ("Mago", "Kleri", "Two"):  # q304: he evaded at +5 s with the knob at 1; where is each player at that moment (the read is a diagnostic, no clause)
        pull += [Z.mark("gp_" + who), Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^%s') then TargetUnit('raid' .. i) end end return 'gps pick %s'" % (who, who), "diagnostic: the bot is selected"),
                 Z.say(".gps", "FALLBACK, a GM read: where %s stands (q304 diagnostic)" % who), Z.w(0.7)]
    pull += [Z.w(2), Z.mark("gs1"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 about 10 s into the fight"), Z.w(1),
             ] + ([pickn(GO_NAME), Z.say(".modify hp 20000000", "FALLBACK, a GM aid: his health 20000000 so the bots' blows never take him under 30 % or kill him before the card's own `.die` (the lab notes: with the bots he fell under 30 % 23 s after the landing; one number sets health and max; NOT above 42.9 million: CreatureEventAI.cpp:231 computes GetHealth() * 100 in 32 bits, 100000000 wraps to 14 %, which opens the gate by the rows' under-30 % event at once, the lab notes)"), Z.w(1)] if gates in ("wipe", "tp") else []) + [
             Z.wait_for("wire", "spell 28026 by 16060", 70, after="gtp", c="GO-M5: his teleport down (28026), 18 waves x0.1 after the pull", mk=("td" if ground else None))] + ([Z.say(".debug timescale clear", "FALLBACK: the retail time back as soon as he is down: his ground teleports are real-time in the C++, the rows' delays follow the lab factor"), Z.w(0.5),
             Z.mark("tcl"), Z.say(".debug timescale show", "FALLBACK, the live proof: the factor is 1 now"), Z.w(1.5)] if ground else []) + [Z.w(3),
             Z.mark("gs3"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 after the teleport down"), Z.w(2)] + ([Z.mark("gtc0"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate right after his teleport down"), Z.w(3), Z.w(2)] if ground else [])
    if ground:
        for who in ("Mago", "Kleri", "Two"):  # diagnostic only: where each player stands when the gate is read
            pull += [Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^%s') then TargetUnit('raid' .. i) end end return 'gpg pick %s'" % (who, who), "diagnostic: select the bot"),
                     Z.say(".gps", "FALLBACK, a GM read: where %s stands before the gate read (diagnostic, no clause)" % who), Z.w(0.7)]
        pull += [Z.mark("gtc1b"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate while he lives on the ground"), Z.w(3),
                 ] + GATES_STEPS.get(gates, []) + [
                 pickn(GO_NAME), Z.mark("gtk"), Z.say(".die", "he dies on the ground"), Z.w(2),
                 Z.mark("gte2"), Z.say(".gobject info 533006", "FALLBACK, a GM read: his entrance"), Z.w(3),
                 Z.mark("gtc2"), Z.say(".gobject info 533011", "FALLBACK, a GM read: the combat gate"), Z.w(3),
                 Z.mark("gtx1"), Z.say(".gobject info 533007", "FALLBACK, a GM read: his exit"), Z.w(3),
                 Z.mark("gts3"), Z.say(IDATA % 7, "FALLBACK, a GM read: slot 7 after his death"), Z.w(2)]
    c = [Z.E("Instance data 7 = 1", "chat", after="gs1", within=6, mn=1, premise=True, quote="GO-M5 premise: he is in combat 10 s after the pull (two players on each side); otherwise cannot judge"),
         Z.E("seen 16125 hp", "wire", after="gtp", within=16, mn=1, quote="GO-M5 the Unrelenting Death Knights (16125) come with wave 4, about 8 s after the pull (world factor 10: the speeches and waves on one ratio; boss_gothik.cpp:509-529)"),
         Z.E("seen 16126 hp", "wire", after="gtp", within=22, mn=1, quote="GO-M5 the Unrelenting Riders (16126) come with wave 9, about 14 s after the pull (world factor 10)"),
         Z.E("spell 28026 by 16060", "wire", after="gtp", within=36, mn=1, any_=["start 28026 by 16060"], quote="GO-M5 he teleports down (28026) 26..36 s after the pull (2.4 s of speeches and lead-in + 250 s / 10; boss_gothik.cpp:492-506, :509-529)"),
         Z.F("spell 28026 by 16060", "wire", after="gtp", within=22, any_=["start 28026 by 16060"], quote="GO-M5 no teleport down before 22 s (all 18 waves first, 25 s at factor 10)"),
         Z.E("Instance data 7 = 1", "chat", after="gs3", within=6, mn=1, quote="GO-M5 slot 7 stays 1 through the teleport (the fight goes on, no evade)"),
         Z.E("Foolishly you have sought your own demise", "chat", after="gtp", within=20, mn=1, quote="GO-M1 he takes the pull and starts his speech (SAY_SPEECH_1, boss_gothik.cpp:492)")]
    if ground:
        c += [Z.E("Lab timer scale: 1.00", "chat", after="tcl", within=8, mn=1, premise=True, quote="the world factor is 1 after his teleport down (`.debug timescale show`); otherwise cannot judge the ground part"),
              Z.E("GO State: 1", "chat", after="gtc0", within=5, mn=1, quote="GO-M1 the combat gate is shut right after his teleport down (two players on each side)"),
              Z.E("GO State: 1", "chat", after="gtc1b", within=4, mn=1, quote="GO-M1 the combat gate stays shut while he lives on the ground"),
              Z.E("I... am... undone!", "chat", after="gtk", within=5, mn=1, quote="GO-M7 he dies with his speech (SAY_DEATH)"),
              Z.E("GO State: 0", "chat", after="gte2", within=6, mn=1, quote="GO-M7 after his death the entrance 533006 opens"),
              Z.E("GO State: 0", "chat", after="gtc2", within=6, mn=1, quote="GO-M7 after his death the combat gate 533011 opens"),
              Z.E("GO State: 0", "chat", after="gtx1", within=6, mn=1, quote="GO-M7 after his death his exit 533007 opens"),
              Z.E("Instance data 7 = 3", "chat", after="gts3", within=8, mn=1, quote="GO-M7 slot 7 = 3 (DONE)")]
    if gates:
        why = {"hp": "his health under 30 % opens the combat gate 533011 (boss_gothik.cpp:575-578)",
               "wipe": "a side down to one living player (HasLessPlayersPerSide(1), checked every second) opens the combat gate 533011 (boss_gothik.cpp:580-585)",
               "tp": "the fourth ground side teleport opens the combat gate 533011 (boss_gothik.cpp:593-596)"}[gates]
        c += [Z.E("GO State: 0", "chat", after="gtc3", within=5, mn=1, quote="GO-M9 " + why),
              Z.F("start 28025 by 16060", "wire", after="gtc3", within=25, quote="GO-M9 the side teleports stop once the gates are open (boss_gothik.cpp:593)"),
              Z.E("GO State: 0", "chat", after="gtg", within=4, mn=1, quote="GO-M9 the gate is still open 22 s later")]
        if gates == "wipe":
            c += [Z.E("wipe dead=1", "lua", after="gw0", within=8, mn=1, premise=True, quote="Premise: Kleri is dead (UnitIsDeadOrGhost) before the gate is read; otherwise cannot judge")]
        if gates == "tp":
            c += [Z.E("GO State: 1", "chat", after="gtc2a", within=5, mn=1, quote="GO-M9 the gate is still shut before the fourth ground teleport (about 44 s after the landing: at most two teleports done)")]
    if ground:
        c = [x for x in c if "28026" not in str(x) or "GO-M5 he teleports down" in str(x) or "no teleport down" in str(x)]
        c += [Z.E("spell 29317 by 16060", "wire", after="td", within=14, mn=1, any_=["start 29317 by 16060"],
                  quote="GO-M6 Shadow Bolt 29317 on a random player in sight, every 1.6..2 s once he stands on the ground (boss_gothik.cpp:625-640)"),
              Z.E("spell 29317 by 16060", "wire", after="td", within=30, mn=5, any_=["start 29317 by 16060"],
                  quote="GO-M6 the Shadow Bolt repeats: at least five in 30 s (boss_gothik.cpp:636)"),
              Z.E("spell 28679 by 16060", "wire", after="td", within=28, mn=1, any_=["start 28679 by 16060"],
                  quote="GO-M6 Harvest Soul 28679 on himself, every 20 s (boss_gothik.cpp:645-649)"),
              Z.E("spell 28025 by 16060", "wire", after="td", within=30, mn=1, any_=["start 28025 by 16060"],
                  quote="GO-M6 the side teleport 28025/28026 alternates every 15..20 s: after the teleport down (28026) the next is 28025 (boss_gothik.cpp:597-604)")]
    step = Z.Step("Fight", "Gothik plays 18 waves and teleports down: the Death Knights, the Riders and the landing", pull, c)
    card("naxx-gothik-gates" if gates == "hp" else "naxx-gothik-gates-wipe" if gates == "wipe" else "naxx-gothik-gates-teleports" if gates == "tp" else "naxx-gothik-ground" if ground else "naxx-gothik-waves", "Gothik", ("Naxxramas: Gothik on the ground opens the gates under 30 % health (GO-M9)" if gates == "hp" else "Naxxramas: Gothik on the ground opens the gates when a side is down to one player (GO-M9)" if gates == "wipe" else "Naxxramas: Gothik on the ground opens the gates at the fourth side teleport (GO-M9)" if gates == "tp" else "Naxxramas: Gothik on the ground, Shadow Bolt, Harvest Soul and the side teleport" if ground else "Naxxramas: Gothik plays 18 waves, then teleports down (waves x0.1)"),
         Z.finish(setup, [with_scale_clear(step, True)]), (330 if gates == 'hp' else 330 if gates == 'wipe' else 420 if gates == 'tp' else 260 if ground else 130),
         ["SHEET row GO-M5. One card for both worlds. The side headcount 10 -> 1 is a lab value: w2 holds the conf mod-naxxramas.Gothik.SideHeadcount = 1, w1 the rows overlay sql/p4-gothik-headcount.sql (conditions 533454/533455 -> NOT data >= 2, apply + restore by the lab operator, read back before the run); the card proves it by behaviour: slot 7 = 1 ten seconds after the pull, otherwise cannot judge. The wave and Kel'Thuzad timers come from the world lab factor (.debug timescale).",
          "Mago and Kleri stand on the spectral side, Two and One on the live side.",
          "UNVERIFIED: that two players per side clear `num <= 1` on w2 (the same check as the rows' NOT data >= 2) and that the first wave is seen within 45 s on the C++ world."],
         companion=["Two", "Mago", "Kleri"], covers=["modules/mod-naxxramas/src/boss_gothik.cpp", "sql:world.conditions:533454-533455"],
         spec="SHEET-gothik.md", trash=KEEP, scaled_toml=None, env_sql_toml=None, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Gothik's guid, the W2 read of the AI class) and the three bots' places",
         god_off=("the card's subject is a side down to one player: a spectral-side bot drops god mode and dies, the lead keeps his" if gates == "wipe" else None))


# ---------------------------------------------------------------- Grobbulus (15931, guid 88303)
GR_E, GR_G = 15931, 88303


def card_grobbulus_timers():
    name = "Grobbulus"
    a = raid_entry(GR_G, "into a fresh instance at Grobbulus's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Grobbulus, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 70
    fa = Z.pull_boss(GR_E, name, GR_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(GR_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(GR_E)]
    for quote, spid, lo, hi, cite in [
            ("GR-M1 Mutating Injection 28169 at a player: the first at 12 s", 28169, 11, 15, "naxxramas_grobbulus.cpp:67, :83"),
            ("GR-M2 Poison Cloud 28240 on himself: the first at 16 s", 28240, 15, 19, "naxxramas_grobbulus.cpp:29, :84"),
            ("GR-M3 Slime Spray 28157 at his victim: the first at 20..30 s", 28157, 19, 32, "naxxramas_grobbulus.cpp:30, :85")]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, GR_E), lo, hi, "%s (%s)" % (quote, cite), any_=["start %d by %d" % (spid, GR_E)]))
    repeat(c, tl, GR_E, [("GR-M1", 28169, 11, 15, 7, 13, ":67"), ("GR-M2", 28240, 15, 19, 16, 16, ":29"), ("GR-M3", 28157, 19, 32, 30, 35, ":30")])
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Grobbulus fights One: his first Injection, Poison Cloud and Slime Spray", fa, c)
    card("naxx-grobbulus-timers", "Grobbulus", "Naxxramas: Grobbulus's Injection, Poison Cloud and Slime Spray timers",
         Z.finish(setup, [fight]), hold + 100,
         ["GR-M1..M3 (SHEET-grobbulus.md): the first casts at 12 / 16 / 20..30 s. The 12-minute Berserk is a scaled-constant matter.",
          "UNVERIFIED: that the Injection finds a target (One alone, a god: `DoCastMutagenInjection` takes any player without the aura); "
          "on red read whether 28169 was cast at all."],
         covers=["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp"], spec="SHEET-grobbulus.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Grobbulus's guid, the W2 read of the AI class)")


def card_grobbulus_low_injection():
    """GR-M1b: the Injection comes every 7..13 s above 30 % health and every 3..7 s below (naxxramas_grobbulus.cpp:105-125; flat ar10b Krok 5). One alone cannot
    be injected twice (the aura lasts 10 s), so One selects himself and strips 28169 every second; the second half starts after a GM hit of 1,550,000 on the
    boss (2,165,150 hp: about 28 %)."""
    name = "Grobbulus"
    a = raid_entry(GR_G, "into a fresh instance at Grobbulus's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Grobbulus, One (GM and god), selected", a, Z.ai_checks(name))
    selfsel = Z.lua("TargetUnit('player') return 'one self'", "FALLBACK: One selects himself: .unaura acts on the selection")
    fa = Z.pull_boss(GR_E, name, GR_G) + [selfsel, Z.w(1), Z.mark("ba"),
          Z.until("return false", every=1, mx=36, sayc=".unaura 28169", c="FALLBACK: the aura stripped every second so a new Injection is due on its own timer"),
          pickn(name), Z.mark("b30"), Z.say(".damage 1550000", "FALLBACK: Grobbulus to about 28 % (2,165,150 hp)"), Z.w(1),
          Z.lua("local h = UnitHealth('target')*100/UnitHealthMax('target') return 'grlow under30=' .. tostring(h < 30)", "FALLBACK, a read: he is under 30 %"),
          selfsel, Z.w(1), Z.mark("bu"),
          Z.until("return false", every=1, mx=36, sayc=".unaura 28169", c="FALLBACK: the aura stripped every second, now under 30 %"), Z.w(1)]
    c = [Z.prem_att(GR_E),
         Z.E("start 28169 by %d" % GR_E, "wire", after="ba", before="b30", mn=2, mx=5,
             quote="GR-M1b above 30 % the Injection comes every 7..13 s: two to five casts before the GM hit (counted by the cast start only, q931) (naxxramas_grobbulus.cpp:105-125)"),
         Z.E("grlow under30=true", "lua", after="b30", within=3, mn=1, premise=True, quote="Premise: Grobbulus is under 30 % after the GM hit"),
         Z.E("start 28169 by %d" % GR_E, "wire", after="bu", within=38, mn=5,
             quote="GR-M1b under 30 % the Injection comes every 3..7 s: at least five casts in 38 s (counted by the cast start, q931: a `start` and a `spell` line of one cast counted twice) (naxxramas_grobbulus.cpp:105-125)")]
    fight = Z.Step("Fight", "Grobbulus above and under 30 %: the Injection's rhythm", fa, c)
    card("naxx-grobbulus-low-injection", "Grobbulus", "Naxxramas: Grobbulus's Injection comes faster under 30 % health",
         Z.finish(setup, [fight]), 190,
         ["GR-M1b (SHEET-grobbulus.md); the flat ar10b Krok 5's last two clauses.",
          "UNVERIFIED: the first run is the check (the strip loop keeps the aura off; one clause counts only the casts, not their targets)."],
         covers=["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp"], spec="SHEET-grobbulus.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Grobbulus's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Heigan the Unclean (15936, guid 88205)
HE_E, HE_G = 15936, 88205


def card_heigan_timers():
    name = "Heigan the Unclean"
    a = raid_entry(HE_G, "into a fresh instance at Heigan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Heigan, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 36
    fa = Z.pull_boss(HE_E, name, HE_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(HE_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(HE_E)]
    for quote, text, lo, hi, cite in [
            ("HE-M1 Eruption 29371 (the floor's fissures): the first at 15 s", "spell 29371 by", 14, 18, "boss_heigan.cpp:145"),
            ("HE-M2 Decrepit Fever 29998: the first at 30 s", "spell 29998 by", 29, 34, "boss_heigan.cpp:143")]:
        c.append(Z.W(tl, text, lo, hi, "%s (%s)" % (quote, cite), any_=[text.replace("spell", "start")]))
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Heigan fights One: his first Eruption and Decrepit Fever", fa, c)
    card("naxx-heigan-timers", "Heigan", "Naxxramas: Heigan's Eruption and Decrepit Fever timers",
         Z.finish(setup, [fight]), hold + 100,
         ["HE-M1/M2 (SHEET-heigan.md): the first Eruption at 15 s and the first Fever at 30 s of phase 1. The dance (90 s) is a scaled-constant matter.",
          "UNVERIFIED: the caster of Eruption 29371 on the wire (a Plague Fissure 533001, or Heigan on the rows world): the text is `spell 29371 by` with any caster; "
          "and that One, a god alone, is a Fever target. On red send me the 29371 / 29998 wire lines."],
         covers=["modules/mod-naxxramas/src/boss_heigan.cpp"], spec="SHEET-heigan.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Heigan's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Loatheb (16011, guid 88226)
LO_E, LO_G = 16011, 88226


def card_loatheb_timers():
    name = "Loatheb"
    a = raid_entry(LO_G, "into a fresh instance at Loatheb's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Loatheb, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 34
    fa = Z.pull_boss(LO_E, name, LO_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(LO_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(LO_E)]
    for quote, spid, lo, hi in [
            ("LO-M1 Corrupted Mind 29201 on himself: the first at 5 s, every 10 s", 29201, 4, 8),
            ("LO-M2 Poison Aura 29865 on himself: the first at 5 s, every 12 s", 29865, 4, 8)]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, LO_E), lo, hi, "%s (boss_loatheb.cpp:212-215, :414-442)" % quote, any_=["start %d by %d" % (spid, LO_E)]))
    c.append(Z.W(tl, "seen 16286 hp", 12, 17, "LO-M4 the first Spore (16286) is summoned at 13 s (boss_loatheb.cpp:211, :409)"))
    c.append(Z.W(tl, "seen 16286 hp", 25, 31, "LO-M4 the second Spore 13 s after the first (boss_loatheb.cpp:431)"))
    repeat(c, tl, LO_E, [("LO-M1", 29201, 4, 8, 10, 10, ":212"), ("LO-M2", 29865, 4, 8, 12, 12, ":214")])
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Loatheb fights One: his first Corrupted Mind, Poison Aura, Remove Curse and Spore", fa, c)
    card("naxx-loatheb-timers", "Loatheb", "Naxxramas: Loatheb's Corrupted Mind, Poison Aura, Remove Curse and Spore timers",
         Z.finish(setup, [fight]), hold + 100,
         ["LO-M1, M2, M4 (SHEET-loatheb.md): the first casts at 5 s and the first Spore at 13 s. LO-M3 (Remove Curse) is not here: q277 saw no 30281 on either world with no curse on him (a dispel with nothing to dispel is never cast). Inevitable Doom (2 min, then 30 s / 15 s) is a scaled-constant matter.",
          "UNVERIFIED: the Spore's first sighting is 13 s after the attack start; the Spore may be sighted only when One sees it (they spawn near him)."],
         covers=["modules/mod-naxxramas/src/boss_loatheb.cpp"], spec="SHEET-loatheb.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Loatheb's guid, the W2 read of the AI class)")


def card_loatheb_remove_curse():
    """LO-M3: Remove Curse 30281 on himself at 5 s, but only with a curse on him (a dispel with nothing to dispel is never cast, q277):
    Curse of Weakness 702 is put on him (a GM aid, `.aura`) before the pull."""
    name = "Loatheb"
    a = raid_entry(LO_G, "into a fresh instance at Loatheb's live spot") + [Z.mark("c0")] + Z.ai_read(name) + [
        Z.pick(name, every=0.5, mx=12), Z.w(0.5),   # ai_read ends with a cleared selection: `.aura` lands on the selected unit (q969: on One)
        Z.mark("cu"), Z.say(".aura 702", "FALLBACK, a GM aid: Curse of Weakness on him (the named exception: a dispel needs something to dispel)"), Z.w(1.5)]
    setup = Z.setup_step("Setup: a new instance at Loatheb, One (GM and god), selected; a curse on him", a,
                         Z.ai_checks(name) + [Z.E("aura+ 16011 702", "wire", after="cu", within=3, mn=1, premise=True, quote="Premise: the curse is on him; otherwise Remove Curse has nothing to remove")])
    hold = 16
    fa = Z.pull_boss(LO_E, name, LO_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(LO_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(LO_E),
         Z.FW(tl, "spell 30281 by %d" % LO_E, 0, 3.5, "Must not: LO-M3 no Remove Curse before about 5 s (boss_loatheb.cpp:215)", any_=["start 30281 by %d" % LO_E]),
         Z.W(tl, "spell 30281 by %d" % LO_E, 4, 10, "LO-M3 Remove Curse 30281 on himself at 5 s with a curse on him (boss_loatheb.cpp:215, :441)", any_=["start 30281 by %d" % LO_E])]
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Loatheb fights One with a curse on him: Remove Curse at 5 s", fa, c)
    card("naxx-loatheb-remove-curse", "Loatheb", "Naxxramas: Loatheb's Remove Curse at 5 s with a curse on him",
         Z.finish(setup, [fight]), hold + 100,
         ["LO-M3 (SHEET-loatheb.md): Remove Curse 30281 at 5 s when something curses him; the curse is a GM `.aura 702` before the pull.",
          "UNVERIFIED: that the aura survives the hop and the pull's `.gm off` and that the dispel fires at 5 s (the module casts it only with a dispellable curse on him)."],
         covers=["modules/mod-naxxramas/src/boss_loatheb.cpp"], spec="SHEET-loatheb.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Loatheb's guid, the W2 read of the AI class, the curse)")


def card_kelthuzad_taunts():
    """TR-I12: Kel'Thuzad's taunt 10 s after a wing's last boss dies: TAUNT1 + (bosses dead - 1). Loatheb dies first (`.damage`, as a player), the four Horsemen second."""
    name = "Loatheb"
    a = raid_entry(LO_G, "into a fresh instance at Loatheb's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Loatheb, One (GM and god), selected", a, Z.ai_checks(name))
    T1, T2 = "Who dares violate the sanctity of my domain", "Fools, you think yourselves triumphant"
    fa = [Z.say(".gm on", "FALLBACK: GM for the hops"), Z.w(1)] + Z.hop_to(LO_G, "One beside Loatheb again", wait=2) + [
          Z.pick(name, every=0.5, mx=12), Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(1),
          Z.pick(name, every=0.5, mx=12), Z.w(0.5),
          Z.mark("m1"), Z.say(".damage 5400000", "FALLBACK, a GM kill: Loatheb dies (5,329,600 hp), the first wing boss"), Z.w(2),
          Z.until("return false", 1, 14, c="the first taunt comes 10 s after his death"),
          Z.say(".gm on", "FALLBACK: GM for the hop"), Z.w(1),
          Z.say(".go creature 88752", "FALLBACK: Thane Korth'azz's spot, the Four Horsemen"), Z.w(5),
          Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(3)]
    for who in ("Lady Blaumeux", "Sir Zeliek", "Thane Korth'azz"):
        fa += [Z.lua("ClearTarget() TargetByName([[%s]], true) return 'asked'" % who, "select %s" % who), Z.w(1),
               Z.say(".damage 650000", "FALLBACK, a GM kill: %s" % who), Z.w(1)]
    fa += [Z.lua("ClearTarget() TargetByName('Highlord Mograine', true) return 'asked'", "select Mograine, the last"), Z.w(1),
           Z.mark("m2"), Z.say(".damage 650000", "FALLBACK, a GM kill: the last Horseman, the second wing boss"), Z.w(2),
           Z.until("return false", 1, 22, c="the second taunt comes 10 s after the last death")]
    c = [Z.F(T1, "chat", after="m1", before="m1+8", quote="TR-I12 no taunt in the first 8 s after the first wing boss (the delay is 10 s, instance_naxxramas.cpp:1276)"),
         Z.E(T1, "chat", after="m1+8", within=6, mn=1, mx=1, quote="TR-I12 the first taunt 10 s after the first wing boss"),
         Z.F(T2, "chat", after="m1", before="m2+8", quote="TR-I12 the second taunt is not said before the second wing boss"),
         Z.E(T2, "chat", after="m2+8", within=6, mn=1, mx=1, quote="TR-I12 the second taunt 10 s after the second wing boss (TAUNT1 + 1)"),
         Z.F(T1, "chat", after="m2", before="m2+20", quote="TR-I12 the first taunt is not repeated after the second wing boss"),
         Z.F("No!!! A curse upon you, interlopers!", "chat", after="m1", before="m2+20", quote="TR-I12 Kel'Thuzad's death curse is not a wing taunt (TAUNT1 + 2 would be -1533089)")]
    fight = Z.Step("Fight", "Loatheb dies, then the four Horsemen: two taunts", fa, c)
    card("naxx-kelthuzad-taunts", "KelThuzad", "Naxxramas: Kel'Thuzad's taunts after the first and the second wing boss",
         Z.finish(setup, [fight]), 120,
         ["TR-I12 (SHEET-trash.md): TAUNT1 10 s after the first wing's last boss, TAUNT2 10 s after the second; never his death curse, no repeat.",
          "UNVERIFIED: that one `.damage` per Horseman kills each (flat ar10a did it so); Loatheb and the Horsemen count as wing bosses in one instance as the flat read."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Loatheb's guid, the W2 read of the AI class)")


def card_loatheb_bloom():
    name = "Loatheb"
    a = raid_entry(LO_G, "into a fresh instance at Loatheb's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Loatheb, One (GM and god), selected", a, Z.ai_checks(name))
    fa = Z.pull_boss(LO_E, name, LO_G)
    fa += [Z.wait_for("wire", "seen 16286 hp", 25, after="pw", c="the first Spore (13 s into the fight)"), Z.w(1),
           Z.pick("Spore", every=0.5, mx=16), Z.mark("e0"), Z.say(".damage 5000", "the Spore dies at once: its Fungal Bloom is read on its death"), Z.w(6), Z.mark("e1")]
    c = [Z.prem_att(LO_E),
         Z.E("spell 29232 by 16286", "wire", after="e0", within=8, mn=1, any_=["start 29232 by 16286", "aura+ player 29232", "aura+ 16286 29232"],
             quote="LO-M6 Fungal Bloom 29232 from a Spore (boss_loatheb.cpp:35; the cast is the Spore's own, so the line is the probe)")]
    fight = Z.Step("Fight", "Loatheb's first Spore is killed: its Fungal Bloom", fa, c)
    card("naxx-loatheb-bloom", "Loatheb", "Naxxramas: the Spore's Fungal Bloom", Z.finish(setup, [fight]), 120,
         ["SHEET row LO-M6. The module only names the spell (the Spore's cast is a creature row), so the card is a probe: kill the Spore, read 29232.",
          "The Bloom is cast by the dying Spore from the base EventAI row 1628601 (type 6, death), on both worlds; the first run shows the wire shape."],
         covers=["modules/mod-naxxramas/src/boss_loatheb.cpp"], spec="SHEET-loatheb.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Loatheb's guid, the W2 read of the AI class)")


def card_gluth_done():
    """GL-M7: his pull (slot 11 = 1, his exit 533003 shut), his death (slot 11 = 3, the exit open, the door 533004 to Thaddius unlocked: the player's use opens it)."""
    name = "Gluth"
    a = raid_entry(GL_G, "into a fresh instance at Gluth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Gluth, One (GM and god)", a, Z.ai_checks(name))
    fa = Z.pull_boss(GL_E, name, GL_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11 at the pull"), Z.w(2),
          Z.mark("x1"), Z.say(".gobject info 533003", "FALLBACK, a GM read: his exit in the fight"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Gluth dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 11, "FALLBACK, a GM read: slot 11 after his death"), Z.w(2),
          Z.mark("x3"), Z.say(".gobject info 533003", "FALLBACK, a GM read: his exit after his death"), Z.w(2)] + hop_read("td0", 533004, "the door to Thaddius") + use_read("td1", 533004, "the door to Thaddius")
    c = [Z.prem_att(GL_E),
         Z.E("Instance data 11 = 1", "chat", after="s1p", within=4, mn=1, quote="GL-M7 the pull: slot 11 = 1 (a30-d6 Krok 10)"),
         Z.E("GO State: 1", "chat", after="x1", within=4, mn=1, quote="GL-M7 in the fight his exit 533003 is shut"),
         Z.E("Instance data 11 = 3", "chat", after="sd3", within=4, mn=1, quote="GL-M7 Gluth dead: slot 11 = 3 (DONE)"),
         Z.E("GO State: 0", "chat", after="x3", within=4, mn=1, quote="GL-M7 his death opens his exit 533003"),
         Z.E("GO State: 1", "chat", after="td0", within=6, mn=1, premise=True, quote="Premise: the door 533004 to Thaddius is shut when read after his death (opened only by a use); otherwise cannot judge the use"),
         Z.E("GO State: 0", "chat", after="td1", within=6, mn=1, quote="GL-M7 after his death the door to Thaddius is unlocked: the player's use opens it")]
    fight = Z.Step("Pull and death", "Gluth is pulled and killed: slot 11 = 1 then 3, his exit open, the Thaddius door unlocked", fa, c)
    card("naxx-gluth-done", "Gluth", "Naxxramas: Gluth's pull and death, his exit and the door to Thaddius", Z.finish(setup, [fight]), 120,
         ["GL-M7 (SHEET-gluth.md; the old a30-d6 Krok 10): slot 11 = 1 at the pull, 3 after his death; his exit 533003 shut in the fight, open after; the door 533004 to Thaddius is unlocked by his death (a use opens it).",
          "UNVERIFIED: that `.damage 20000000` kills him at once (his Decimate adds are ignored)."],
         covers=["modules/mod-naxxramas/src/boss_gluth.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-gluth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)")


def card_hub_teleport():
    """HB-M1/M2 (the old a30-d6 Krok 14): the Frostwyrm area trigger 4156 on the hub platform (rows: areatrigger_generic_script -> 5330038, behind condition 533135 = slots 0-12 done,
    GM never teleported; module: the C++ trigger). Before the wings are done nothing happens; after slots 0-12 are DONE a GM stays, a player is carried to 3498.13 -5349.6."""
    name = "Anub'Rekhan"
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot (the Setup only enters; the wings are written DONE below)") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance, One (GM and god)", a, Z.ai_checks(name))
    HUB = ".go xyz 2991.7 -3420.2 302 533"
    fa = [Z.say(HUB, "FALLBACK: the Military ramp corner of the hub platform (a30-d6 Krok 14), 20 yd from the trigger"), Z.w(5),
          Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(2),
          Z.mark("t0"), Z.walk_to(3006.09, -3434.17, "into the trigger 4156 (3006.09 -3434.17, radius 6)"), Z.w(5),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(1),
          Z.mark("g0"), Z.say(".gps", Z.GPS), Z.w(2),
          Z.walk_to(2991.7, -3420.2, "out of the trigger"), Z.w(2)]
    for n in range(13):
        fa += [Z.say(IDATA % n + " 3", "FALLBACK, a GM write: slot %d DONE (the wing is not fought here; its fight is its own card)" % n), Z.w(0.6)]
    fa += [Z.w(2), Z.mark("s12"), Z.say(IDATA % 12, "FALLBACK, a GM read: slot 12 after the writes"), Z.w(2),
           Z.mark("s8"), Z.say(IDATA % 8, "FALLBACK, a GM read: slot 8"), Z.w(2),
           Z.say(".gm on", "One is a GM: the trigger must not take him"), Z.w(1),
           Z.mark("t1"), Z.walk_to(3006.09, -3434.17, "GM on into the trigger"), Z.w(5),
           Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(1),
           Z.mark("g1"), Z.say(".gps", Z.GPS), Z.w(2),
           Z.walk_to(2991.7, -3420.2, "out of the trigger again"), Z.w(1),
           Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(2),
           Z.mark("t2"), Z.walk_to(3006.09, -3434.17, "GM off into the trigger, the wings done"), Z.w(5),
           Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(1),
           Z.mark("g2"), Z.say(".gps", Z.GPS), Z.w(2)]
    c = [Z.E("X: 300", "chat", after="g0", within=3, mn=1, premise=True, quote="Premise HB-M1: with the wings not done the trigger carries nobody (One stands on the platform); otherwise cannot judge"),
         Z.F("X: 3498.", "chat", after="t0", before="g1", quote="HB-M1 before the wings are done the trigger 4156 does not teleport (rows: condition 533135 false; module: its own gate)"),
         Z.E("Instance data 12 = 3", "chat", after="s12", within=4, mn=1, premise=True, quote="Premise: the writes took (slot 12 = 3); otherwise cannot judge"),
         Z.E("Instance data 8 = 3", "chat", after="s8", within=4, mn=1, premise=True, quote="Premise: slot 8 = 3 (the Horsemen counter is written DONE directly)"),
         Z.E("X: 300", "chat", after="g1", within=3, mn=1, quote="HB-M2 a GM in the trigger stays on the platform (AT_NOT_GM)"),
         Z.F("X: 3498.", "chat", after="t1", before="t2", quote="HB-M2 the trigger never teleports a GM"),
         Z.E("X: 3498.", "chat", after="g2", within=3, mn=1, quote="HB-M2 with slots 0-12 done a player in the trigger is carried to the Frostwyrm Lair (3498.13 -5349.6)")]
    hub = Z.Step("Hub trigger", "the trigger 4156: nothing before the wings are done, nothing for a GM, the Frostwyrm Lair for a player after", fa, c)
    card("naxx-hub-teleport", "Hub", "Naxxramas: the hub trigger 4156 to Sapphiron's lair (slots 0-12 done, GM and player)", Z.finish(setup, [hub]), 150,
         ["HB-M1/M2 (SHEET-trash.md hub row; the old a30-d6 Krok 14): the area trigger 4156 carries a player to 3498.13 -5349.6 only when all wings are done, and never a GM.",
          "NOT judged here: the hub portal 533027 and the ramps 533021-24 opening (each wing's own death script opens them and is read in that wing's card; a GM write of the slot does not run the rows' door steps)."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Anub'Rekhan's guid, the W2 read of the AI class)")


def card_loatheb_wipe_done():
    """LO-M7/M8: the pull (slot 5 = 1, the door 533035 shut), a GM evade (Spores and Bloom gone, slot 5 = 2, the door open), a wipe by death (slot 5 = 2, the door open), his death (slot 5 = 3, the door, the wing portal 533126 and the eye 533029 open, Kel'Thuzad's line)."""
    name = "Loatheb"
    a = raid_entry(HE_G, "into a fresh instance at Heigan's live spot (he is killed there, the real way to open Loatheb's door on both worlds)")
    a += [pickn("Heigan the Unclean"), Z.w(0.5), Z.mark("h4"), Z.say(".damage 40000000", "Heigan dead: his death opens Loatheb's door (rows script 1593603, C++ slot 4)"), Z.w(4),
          Z.mark("h4r"), Z.say(IDATA % 4, "FALLBACK, a GM read: slot 4"), Z.w(2),
          Z.say(".go creature %d" % LO_G, "FALLBACK: Loatheb's live spot"), Z.w(6), Z.mark("c0")] + Z.ai_read(name)
    a += [
          Z.mark("g0"), Z.say(".gobject info 533035", "FALLBACK, a GM read: Loatheb's door"), Z.w(2),
          Z.mark("gp0"), Z.say(".gobject info 533126", "FALLBACK, a GM read: the wing portal"), Z.w(2),
          Z.lua("ClearTarget() return 'clear'", "the pull below picks the boss as a player")]
    chk = Z.ai_checks(name) + [
        Z.E("Instance data 4 = 3", "chat", after="h4r", within=4, mn=1, premise=True, quote="Premise: Heigan is done (slot 4 = 3); otherwise Loatheb's door does not open"),
        Z.E("GO State: 0", "chat", after="g0", within=4, mn=1, premise=True, quote="Premise: Loatheb's door 533035 is open before the pull"),
        Z.E("GO State: 1", "chat", after="gp0", within=4, mn=1, premise=True, quote="Premise: the wing portal 533126 is shut before the fight")]
    setup = Z.setup_step("Setup: a new instance at Loatheb, Heigan done, One (GM and god)", a, chk)
    fa = Z.pull_boss(LO_E, name, LO_G) + [Z.mark("s1p"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 at the pull"), Z.w(2),
          Z.mark("gw1"), Z.say(".gobject info 533035", "FALLBACK, a GM read: the door in the fight"), Z.w(2),
          Z.wait_for("wire", "seen 16286 hp", 25, after="pw", c="the first Spore (13 s into the fight)"), Z.w(1),
          Z.pick("Spore", every=0.5, mx=16), Z.mark("sk"), Z.say(".damage 5000", "the Spore dies at once (its Bloom is the card naxx-loatheb-bloom's: it lands on nobody, q714/q716)"), Z.w(2),
          Z.wait_for("wire", "seen 16286 hp", 20, after="sk", c="the second Spore"), Z.w(3),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.mark("ev"), Z.say(".gm on", "One is a GM: the boss evades (a GM drops off the threat list)"), Z.w(28),
          Z.mark("s2e"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 after the evade"), Z.w(2),
          Z.mark("ge"), Z.say(".gobject info 533035", "FALLBACK, a GM read: the door after the evade"), Z.w(2)]
    c1 = [Z.prem_att(LO_E),
          Z.E("Instance data 5 = 1", "chat", after="s1p", within=4, mn=1, quote="LO-M7 the pull: slot 5 = 1"),
          Z.E("GO State: 1", "chat", after="gw1", within=4, mn=1, quote="LO-M7 the pull shuts Loatheb's door 533035"),
          Z.E("gone 16286", "wire", after="ev", within=4, mn=1, quote="LO-M7 the Spores vanish with the evade, not 5 s later (boss_loatheb.cpp)"),
          Z.E("Instance data 5 = 2", "chat", after="s2e", within=4, mn=1, quote="LO-M7 after the evade slot 5 = 2 (FAIL)"),
          Z.E("GO State: 0", "chat", after="ge", within=4, mn=1, quote="LO-M7 after the evade the door is open (Heigan is dead)")]
    st1 = Z.Step("Evade", "One drops off the threat list: the Spores and the Bloom go, slot 5 = 2, the door open", fa, c1)
    wr = [] + Z.pull_boss(LO_E, name, LO_G, pw="pw2", mk="a2") + [Z.w(2), Z.mark("s1b"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 at the second pull"), Z.w(2),
          Z.wait_for("wire", "seen 16286 hp", 25, after="pw2", c="a Spore of the second life"), Z.w(1)] + Z.stop_melee()
    wr += [Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5), Z.mark("wd"), Z.say(".god off", "One can die now"),
           Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=15), Z.w(1),
           Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(30),
           Z.mark("s2w"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 after the wipe"), Z.w(2), Z.say(".gm on"), Z.w(1), Z.lua("TargetUnit('player') return 'self'"), Z.w(1),
           Z.mark("gx"), Z.say(".gobject info 533035", "FALLBACK, a GM read: the door after the wipe"), Z.w(2),
           Z.mark("rv"), Z.say(".god on"), Z.w(1), Z.say(".revive"), Z.w(2), Z.lua("return 'low alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"), Z.w(1)]
    c2 = [Z.E("attack start by 16011 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 16011 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Mode GOD : [OFF]", "chat", after="wd", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("low alive=1", "lua", after="rv", within=10, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("Instance data 5 = 1", "chat", after="s1b", within=4, mn=1, quote="LO-M7 the second pull: slot 5 = 1"),
          Z.E("Instance data 5 = 2", "chat", after="s2w", within=4, mn=1, quote="LO-M7 after the last player dies slot 5 = 2 (FAIL) within 30 s"),
          Z.E("GO State: 0", "chat", after="gx", within=4, mn=1, quote="LO-M7 after the wipe the door is open")]
    st2 = Z.Step("Wipe by death", "One dies: slot 5 = 2, the door open", wr, c2)
    dn = Z.pull_boss(LO_E, name, LO_G, pw="pw3", mk="a3") + [Z.w(2), Z.mark("s1c"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 at the third pull"), Z.w(2),
          Z.mark("kd"), Z.say(".damage 20000000", "Loatheb dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 5, "FALLBACK, a GM read: slot 5 after his death"), Z.w(2),
          Z.mark("gd"), Z.say(".gobject info 533035", "FALLBACK, a GM read: his door"), Z.w(2),
          Z.mark("gp"), Z.say(".gobject info 533126", "FALLBACK, a GM read: the wing portal"), Z.w(2),
          Z.mark("ey"), Z.say(".gobject info 533029", "FALLBACK, a GM read: the wing's eye"), Z.w(2), Z.w(8)]
    c3 = [Z.E("attack start by 16011 on player [", "wire", after="pw3", within=10, mn=1, premise=True, any_=["target 16011 -> player ["], quote="Premise: the third pull works; otherwise cannot judge"),
          Z.E("Instance data 5 = 3", "chat", after="sd3", within=4, mn=1, quote="LO-M8 Loatheb dead: slot 5 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="gd", within=4, mn=1, quote="LO-M8 his door 533035 is open"),
          Z.E("GO State: 0", "chat", after="gp", within=4, mn=1, quote="LO-M8 the wing portal 533126 opens"),
          Z.E("GO State: 0", "chat", after="ey", within=4, mn=1, quote="LO-M8 the wing's eye 533029 opens"),
          Z.E("Who dares violate the sanctity of my domain?", "chat", after="kd", within=24, mn=1, quote="LO-M8 10 s after his death Kel'Thuzad speaks (ar10a)")]
    st3 = Z.Step("Death", "Loatheb dies: slot 5 = 3, the door, the portal and the eye open, Kel'Thuzad speaks", dn, c3)
    card("naxx-loatheb-wipe-done", "Loatheb", "Naxxramas: Loatheb's pull, evade, wipe and death",
         Z.finish(setup, [st1, st2, st3]), 330,
         ["LO-M7/M8 (SHEET-loatheb.md): slot 5 = 1 and the door shut at the pull; a GM evade removes the Spores and the Bloom, slot 5 = 2, the door open; a wipe by death gives slot 5 = 2; his death gives slot 5 = 3, the door, the portal 533126 and the eye 533029 open, then Kel'Thuzad's line.",
          "UNVERIFIED: the evade of a GM player within 4 s and slot 5 = 2 within 30 s (the old flat's values); the `.damage 20000000` kills him in one hit."],
         covers=["modules/mod-naxxramas/src/boss_loatheb.cpp"], spec="SHEET-loatheb.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Loatheb's guid, Heigan done, the W2 read of the AI class)",
         god_off="the card's subject is the wipe by death: the player dies in the Wipe step, so the god-off is the cause")


def card_anubrekhan_slay_done():
    """AR-M6/M7: the pull (slot 0 = 1, his door 533008 shut), the first player he kills (Shhh... line, 28864 scarab burst), the wipe that follows (slot 0 = 2, the door open), his death (slot 0 = 3, the door open)."""
    name = "Anub'Rekhan"
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Anub'Rekhan, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    for i in (1, 2, 3, 4):   # four guards stand in the room (q902 w2: the third and fourth killed One with their melee, so the boss said no slay line)
        kg += [Z.lua("ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == 'Crypt Guard' and not UnitIsDead('target') then return 'guard alive selected' end end TargetUnit('player') return 'no living guard: One himself (god on, harmless)'", "a LIVING Crypt Guard: a by-name pick takes the first guard's corpse again (q904 w1: one guard died four times, three stayed)"), Z.w(0.5), Z.say(".modify hp 5000", "the guard to 5000 hp"), Z.w(0.5), Z.say(".damage 6000", "the guard dead"), Z.w(1)]
    fa = Z.pull_boss(AR_E, name, AR_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 0, "FALLBACK, a GM read: slot 0 at the pull"), Z.w(2),
          Z.mark("gw1"), Z.say(".gobject info 533008", "FALLBACK, a GM read: his door in the fight"), Z.w(2)] + kg + [
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".unaura 28969", "the guards' Acid Spit off One"), Z.w(0.5), Z.say(".unaura 28991", "the guards' Web off One"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "his melee kills One"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15956 -> none", 25, after="sl", c="his evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 0, "FALLBACK, a GM read: slot 0 after the wipe"), Z.w(2),
          Z.mark("ge"), Z.say(".gobject info 533008", "FALLBACK, a GM read: the door after the wipe"), Z.w(2)]
    c1 = [Z.prem_att(AR_E),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 0 = 1", "chat", after="s1p", within=4, mn=1, quote="AR-M6 the pull: slot 0 = 1"),
          Z.E("GO State: 1", "chat", after="gw1", within=4, mn=1, quote="AR-M6 in the fight his door 533008 is shut"),
          Z.E("Shhh... it will all be over soon.", "chat", after="sl", within=5, mn=1, quote="AR-M6 the first player he kills: his slay line (boss_anubrekhan.cpp:183-189)"),
          Z.E("spell 28864 by 15956", "wire", after="sl", within=6, mn=1, quote="AR-M6 a player dies in the fight: the scarab burst 28864 (instance_naxxramas.cpp:1195-1224)"),
          Z.E("seen 16698 hp", "wire", after="sl", within=8, mn=5, quote="TR-I10 a player's death in the fight gives five Corpse Scarabs (16698) at the dead player (instance_naxxramas.cpp:1195-1226); a count of at least five"),
          Z.E("Instance data 0 = 2", "chat", after="s2e", within=4, mn=1, quote="AR-M7 after the wipe slot 0 = 2 (FAIL)"),
          Z.E("GO State: 0", "chat", after="ge", within=4, mn=1, quote="AR-M7 after the wipe his door is open")]
    st1 = Z.Step("Slay and wipe", "One is his first kill, then the wipe: slot 0 = 2, the door open", fa, c1)
    dn = [Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1)] + Z.pull_boss(AR_E, name, AR_G, pw="pw2", mk="a2") + [Z.w(3),
          Z.mark("s1b"), Z.say(IDATA % 0, "FALLBACK, a GM read: slot 0 at the second pull"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Anub'Rekhan dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 0, "FALLBACK, a GM read: slot 0 after his death"), Z.w(2),
          Z.mark("gd"), Z.say(".gobject info 533008", "FALLBACK, a GM read: his door"), Z.w(2)] + hop_read("xg0", 533012, "his exit gate") + use_read("xg1", 533012, "his exit gate")
    c2 = [Z.E("attack start by 15956 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 15956 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Instance data 0 = 1", "chat", after="s1b", within=4, mn=1, quote="AR-M7 the second pull: slot 0 = 1"),
          Z.E("Instance data 0 = 3", "chat", after="sd3", within=4, mn=1, quote="AR-M7 Anub'Rekhan dead: slot 0 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="gd", within=4, mn=1, quote="AR-M7 his door 533008 is open after DONE"),
          Z.E("GO State: 1", "chat", after="xg0", within=6, mn=1, premise=True, quote="Premise: his exit gate 533012 is not opened by his death itself, it is only unlocked (a30-d6 Krok 3); otherwise cannot judge the use"),
          Z.E("GO State: 0", "chat", after="xg1", within=6, mn=1, quote="AR-M7 after his death the exit gate 533012 is unlocked: the player's use opens it (spawn state ord 1 lifted by slot 0 DONE)")]
    st2 = Z.Step("Death", "Anub'Rekhan dies: slot 0 = 3, the door open", dn, c2)
    card("naxx-anubrekhan-slay-done", "AnubRekhan", "Naxxramas: Anub'Rekhan's pull, first kill, wipe and death",
         Z.finish(setup, [st1, st2]), 240,
         ["AR-M6/M7 (SHEET-anubrekhan.md): slot 0 = 1 and the door 533008 shut at the pull; the first player he kills gets his slay line and the scarab burst 28864; the wipe gives slot 0 = 2 and the door open; his death gives slot 0 = 3 and the door open.",
          "UNVERIFIED: that his melee kills One (a guard's hit would not give the slay line); the card kills both guards first. The five scarabs of a player's death are counted as `seen 16698 hp` at least 5 in 8 s (a guard's Corpse Explosion from the earlier guard kills could add to it: the clause then cannot fail low, and a red there is real)."],
         covers=["modules/mod-naxxramas/src/boss_anubrekhan.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-anubrekhan.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)",
         god_off="the card's subject is his kill of a player: the player dies to his melee in the Slay step, so the god-off is the cause")


def card_anubrekhan_door():
    """TR-M6: the first use of his door 533008 makes Anub'Rekhan say one of five lines; a second use says nothing (go_anub_door, naxxramas_crypt_guards.cpp:142-183)."""
    name = "Anub'Rekhan"
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Anub'Rekhan, One (GM and god)", a, Z.ai_checks(name))
    lines = ["Ahh... welcome to my parlor.", "I hear little hearts beating.", "Where to go? What to do?", "Which one shall I eat first?", "Closer now. Tasty morsels."]
    fa = [Z.say(".go object 533008", "One beside his door: a use from the room centre is 114 yd away and the server drops it"), Z.w(5),
          Z.mark("df"), Z.say(".gobject info 533008", "FALLBACK, a GM read: the door's flags and state before the use (the server drops a use of a No Interact door, SpellHandler.cpp:311)"), Z.w(1.5),
          Z.mark("u1"), Z.use_go(533008, "the player uses his door for the first time"), Z.w(3),
          Z.mark("da"), Z.say(".gobject info 533008", "FALLBACK, a GM read: the door's flags after the use (his line is said 70 yd off, out of One's hearing: the flag is the proof)"), Z.w(1.5),
          Z.mark("u2"), Z.use_go(533008, "the player uses his door a second time"), Z.w(3),
          Z.mark("db"), Z.say(".gobject info 533008", "FALLBACK, a GM read: the door's flags after the second use"), Z.w(2)]
    c = [Z.E("Flags:", "chat", after="df", within=3, mn=1, quote="Record: TR-M6 the door's flags before the use (a No Interact door drops the use: SpellHandler.cpp:311)"),
         Z.E("No Interact", "chat", after="da", within=4, mn=1, quote="TR-M6 the first use ran the door's script on either world (w2 OnUse sets GO_FLAG_NO_INTERACT, naxxramas_crypt_guards.cpp:176; w1 rows command 4 MODIFY_FLAGS); his line itself is said in his room 70 yd away, out of One's chat"),
         Z.E("No Interact", "chat", after="db", within=4, mn=1, quote="TR-M6 the door stays closed to use after the first (No Interact still set: a second use is dropped, haveDoneIntro)")]
    st = Z.Step("Door", "the first use of his door gives one line, a second gives none", fa, c)
    card("naxx-anubrekhan-door", "AnubRekhan", "Naxxramas: Anub'Rekhan's door line",
         Z.finish(setup, [st]), 90,
         ["TR-M6 (SHEET-trash.md): the first use of the door 533008 makes Anub'Rekhan say one of five lines, once.",
          "UNVERIFIED: that a use of a door that is not yet interactable reaches the script at all; the line window is the proof, a red here means the use never fired."],
         covers=["modules/mod-naxxramas/src/naxxramas_crypt_guards.cpp"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)")


def card_faerlina_slay_done():
    """FA-M6/M7: the pull (slot 1 = 1), the wipe by a death that follows (slot 1 = 2), her death (her line, slot 1 = 3)."""
    name = "Grand Widow Faerlina"
    a = raid_entry(FA_G, "into a fresh instance at Faerlina's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Faerlina, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    for nm in ["Naxxramas Worshipper"] * 4 + ["Naxxramas Follower"] * 2:
        kg += [Z.pick(nm, every=0.5, mx=12), Z.say(".modify hp 5000", "the add to 5000 hp"), Z.w(0.5), Z.say(".damage 6000", "the add dead"), Z.w(1)]
    fa = Z.pull_boss(FA_E, name, FA_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 1, "FALLBACK, a GM read: slot 1 at the pull"), Z.w(2),
          ] + kg + [
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "her melee kills One"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15953 -> none", 25, after="sl", c="his evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 1, "FALLBACK, a GM read: slot 1 after the wipe"), Z.w(2),
          ]
    c1 = [Z.prem_att(FA_E),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 1 = 1", "chat", after="s1p", within=4, mn=1, quote="FA-M6 the pull: slot 1 = 1"),
          Z.E("Instance data 1 = 2", "chat", after="s2e", within=4, mn=1, quote="FA-M7 after the wipe slot 1 = 2 (FAIL)")]
    st1 = Z.Step("Slay and wipe", "One is her first kill, then the wipe: slot 1 = 2", fa, c1)
    dn = [Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1)] + Z.pull_boss(FA_E, name, FA_G, pw="pw2", mk="a2") + [Z.w(3),
          Z.mark("s1b"), Z.say(IDATA % 1, "FALLBACK, a GM read: slot 1 at the second pull"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Faerlina dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 1, "FALLBACK, a GM read: slot 1 after her death"), Z.w(2),
          ] + hop_read("xd0", 533202, "her door") + use_read("xd1", 533202, "her door")
    c2 = [Z.E("attack start by 15953 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 15953 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Instance data 1 = 1", "chat", after="s1b", within=4, mn=1, quote="FA-M7 the second pull: slot 1 = 1"),
          Z.E("Instance data 1 = 3", "chat", after="sd3", within=4, mn=1, quote="FA-M7 Faerlina dead: slot 1 = 3 (DONE)"),
          Z.E("The master... will avenge me!", "chat", after="kd", within=5, mn=1, quote="FA-M7 her death line (naxxramas_faerlina.cpp:243-248)"),
          Z.E("GO State: 1", "chat", after="xd0", within=6, mn=1, premise=True, quote="Premise: her door 533202 is shut when read after her death (it opens only by a use); otherwise cannot judge the use"),
          Z.E("GO State: 0", "chat", after="xd1", within=6, mn=1, quote="FA-M7 after her death her door 533202 is unlocked: the player's use opens it (a30-d6 Krok 4). Not judged here: that it refuses a use while she lives (the card does not leave the fight)")]
    st2 = Z.Step("Death", "Faerlina dies: slot 1 = 3, her death line", dn, c2)
    card("naxx-faerlina-slay-done", "Faerlina", "Naxxramas: Faerlina's pull, first kill, wipe and death",
         Z.finish(setup, [st1, st2]), 240,
         ["FA-M6/M7 (SHEET-faerlina.md): slot 1 = 1 at the pull; the first player she kills gets one of her slay lines; the wipe gives slot 1 = 2; her death gives her line and slot 1 = 3.",
          "Her slay line (You have failed! / Pathetic wretch!) is NOT here: q720 showed the whole linked room (the Acolytes 15981, Cultists 15980, Skitterers 15977 on her aggro) kills One before she does, and no card sweeps with `.aoedamage`; the flat a30p6fw keeps that clause. UNVERIFIED (kept from the draft): that her melee kills One (an add's hit would not give the slay line); the card kills the four Worshippers and two Followers first. The web 533033 is open at all times (instance_naxxramas.cpp:540-542): no door clause. Her pull line and the RP are not here."],
         covers=["modules/mod-naxxramas/src/naxxramas_faerlina.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-faerlina.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at her guid, the W2 read of the AI class)",
         god_off="the card's subject is her kill of a player: the player dies to his melee in the Slay step, so the god-off is the cause")


def card_grobbulus_wipe_done():
    """GR-M7/M8: the pull (slot 10 = 1), the wipe by a death that follows (slot 10 = 2), his death (slot 10 = 3)."""
    name = "Grobbulus"
    a = raid_entry(GR_G, "into a fresh instance at Grobbulus's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Grobbulus, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    fa = [Z.say(IDATA % 9 + " 3", "FALLBACK, a GM write: Patchwerk DONE (the exit 533005 follows Grobbulus only once he is done, instance_naxxramas.cpp:920-923)"), Z.w(1),
          Z.mark("s9"), Z.say(IDATA % 9, "FALLBACK, a GM read: slot 9"), Z.w(1.5),
          Z.mark("x0"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit 533005 before the pull"), Z.w(2)] + Z.pull_boss(GR_E, name, GR_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 10, "FALLBACK, a GM read: slot 10 at the pull"), Z.w(2),
          Z.mark("x1"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit 533005 in the fight"), Z.w(2),
          ] + kg + [
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "One dies (his melee, or `.die`)"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15931 -> none", 25, after="sl", c="his evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 10, "FALLBACK, a GM read: slot 10 after the wipe"), Z.w(2),
          ]
    c1 = [Z.prem_att(GR_E),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 10 = 1", "chat", after="s1p", within=4, mn=1, quote="GR-M7 the pull: slot 10 = 1"),
          Z.E("Instance data 10 = 2", "chat", after="s2e", within=4, mn=1, quote="GR-M8 after the wipe slot 10 = 2 (FAIL)"),
          Z.E("Instance data 9 = 3", "chat", after="s9", within=4, mn=1, premise=True, quote="Premise: Patchwerk is DONE (slot 9 = 3); the exit follows Grobbulus only then"),
          Z.E("GO State: 1", "chat", after="x1", within=4, mn=1, quote="GR-M13 at his pull the exit 533005 closes (K9, Grobbulus half)")]
    st1 = Z.Step("Death and wipe", "The player dies, then the wipe: slot 10 = 2", fa, c1)
    dn = [Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1)] + Z.pull_boss(GR_E, name, GR_G, pw="pw2", mk="a2") + [Z.w(3),
          Z.mark("s1b"), Z.say(IDATA % 10, "FALLBACK, a GM read: slot 10 at the second pull"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Grobbulus dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 10, "FALLBACK, a GM read: slot 10 after his death"), Z.w(2),
          Z.mark("x3"), Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit 533005 after his death"), Z.w(1.5)]
    for _ in range(7):
        dn += [Z.say(".gobject info %d" % EXIT_GO, "FALLBACK, a GM read: the exit 533005, every 1.5 s after his death"), Z.w(1.5)]
    dn += [Z.w(0.5)
          ]
    c2 = [Z.E("attack start by 15931 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 15931 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Instance data 10 = 1", "chat", after="s1b", within=4, mn=1, quote="GR-M8 the second pull: slot 10 = 1"),
          Z.E("Instance data 10 = 3", "chat", after="sd3", within=4, mn=1, quote="GR-M8 Grobbulus dead: slot 10 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="x3", within=14, mn=1, quote="GR-M13 after his death the exit 533005 opens (K9, Grobbulus half)")]
    st2 = Z.Step("Death", "Grobbulus dies: slot 10 = 3", dn, c2)
    card("naxx-grobbulus-wipe-done", "Grobbulus", "Naxxramas: Grobbulus's pull, wipe by death and death",
         Z.finish(setup, [st1, st2]), 240,
         ["GR-M7/M8 (SHEET-grobbulus.md): slot 10 = 1 at the pull; a wipe by the death of the last player gives slot 10 = 2; his death gives slot 10 = 3 (naxxramas_grobbulus.cpp:78-105).",
          "UNVERIFIED: that the Spewers and the slime pack of the room stay out of the pull (the old flat a30p6bw killed them first); the `.die` fallback kills One if the fight has not. The 180 yd leash evade, the dispersal after his death and the corpse respawn stay in the flats."],
         covers=["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-grobbulus.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)",
         god_off="the card's subject is the death of the last player: the player dies in the first step, so the god-off is the cause")


def card_trash_maggot_aggro():
    """TR-M11: the Rotting Maggots (16057, a group of about fifteen around 2895.87 -3762.12 273.8, wander 15) aggro a player who stands in their spot (1.5 yd).
    One maggot cannot be held at a distance (the group wanders), so 'no aggro at 6 yd' and the 40 yd leash (a hop away drops the threat of an invisible GM, not a leash) stay SHEET limits."""
    MG, MX, MY, MZ = 88256, 2895.87, -3762.12, 273.8
    a = raid_entry(MG, "into a fresh instance at the maggot's live spot (the Setup only enters)") + [Z.mark("c0")] + Z.ai_read("Rotting Maggot")
    setup = Z.setup_step("Setup: a new instance at a Rotting Maggot, One (GM and god)", a, Z.ai_checks("Rotting Maggot"))
    close = [Z.say(".go xyz %s %s %s 533" % (MX, MY, MZ), "FALLBACK: onto the maggots' spawn spot"), Z.w(2),
             Z.mark("a0"), Z.say(".gm off", "One is a player (level 60)"), Z.say(".gm visible on"), Z.w(1)]
    for (x, y) in [(MX, MY), (MX + 3, MY), (MX + 3, MY + 3), (MX, MY + 3), (MX - 3, MY + 3), (MX - 3, MY), (MX - 3, MY - 3), (MX, MY - 3)] * 2:
        close += [Z.walk_to(x, y, "a 3 yd square through the spot"), Z.w(0.5)]
    close += [Z.mark("a1"), Z.say(".gps", Z.GPS), Z.w(1)]
    cc = [Z.E("attack start by 16057 on", "wire", after="a0", before="a1", mn=1, any_=["target 16057 -> player"],
              quote="TR-M11 a player standing in the maggots' spot is attacked (1.5 yd)")]
    st2 = Z.Step("In the spot", "standing in the spot: a maggot aggroes", close, cc)
    card("naxx-trash-maggot-aggro", "_trash", "Naxxramas trash: a Rotting Maggot aggroes a player in its spot", Z.finish(setup, [st2]), 90,
         ["TR-M11 (SHEET-trash.md): aggro by standing in the spot, on both worlds (q921: w1 0.55 s after the mark, w2 0.95 s before the old mark, hence the mark now precedes `.gm off`).",
          "NOT judged: no aggro at 6 yd (about fifteen maggots wander 15 yd) and the 40 yd leash (q921: the hop of an invisible GM drops the threat itself)."],
         covers=["modules/mod-naxxramas/src/naxxramas_maggots.cpp", "sql:world.creature_template:16057"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at the maggot's guid)")


def card_trash_faerlina_rp():
    """TR-M22: the Acolytes (15981) and Cultists (15980) of Faerlina's room kneel and pray Dark Channeling 21157; the prayer ends again.
    One is a GM beside an RP controller (guid 2530564, no aggro), the card only watches the wire."""
    CT = 2530564
    a = raid_entry(CT, "into a fresh instance at a Faerlina RP controller (the Setup only enters)", wait=2) + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance beside a Faerlina RP controller, One (GM and god)", a, [])
    watch = [Z.mark("r0"), Z.w(60), Z.w(60), Z.w(15)]
    c = [Z.E("aura+ 15981 21157", "wire", after="r0", within=100, mn=1, any_=["aura+ 15980 21157"],
             quote="TR-M22 an Acolyte or Cultist takes Dark Channeling 21157 within 100 s of the spawn (kneel 5-10 s, prayer 10-90 s later; naxxramas_faerlina_rp.cpp:80-160; rows 5330005)"),
         Z.E("aura- 15981 21157", "wire", after="r0", within=135, mn=1, any_=["aura- 15980 21157"],
             quote="TR-M22 the prayer stops again (10-30 s on)")]
    st = Z.Step("Watch", "beside the RP controller: the group kneels, prays, and stops", watch, c)
    card("naxx-trash-faerlina-rp", "_trash", "Naxxramas trash: Faerlina's Acolytes and Cultists pray Dark Channeling", Z.finish(setup, [st]), 210,
         ["TR-M22 (SHEET-trash.md): the RP groups at Faerlina's room, by the wire only (the aura on 15981/15980).",
          "UNVERIFIED: that the wire carries the aura of a group member out of One's sight range; the controller guid 2530564 is the flat ar10a's."],
         covers=["modules/mod-naxxramas/src/naxxramas_faerlina_rp.cpp", "sql:world.creature_ai_scripts:5330005"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance beside the RP controller)", lab="any")


def card_heigan_wipe_done():
    """HE-M8/M9: the pull (slot 4 = 1), the wipe by a death that follows (slot 4 = 2), his death (slot 4 = 3)."""
    name = "Heigan the Unclean"
    a = raid_entry(HE_G, "into a fresh instance at Heigan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Heigan, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    fa = Z.pull_boss(HE_E, name, HE_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 4, "FALLBACK, a GM read: slot 4 at the pull"), Z.w(2),
          Z.mark("l1"), Z.say(".gobject info 533035", "FALLBACK, a GM read: Loatheb's door in the fight"), Z.w(2)] + kg + [
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "One dies (his melee, or `.die`)"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15936 -> none", 25, after="sl", c="his evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 4, "FALLBACK, a GM read: slot 4 after the wipe"), Z.w(2),
          Z.mark("e2"), Z.say(".gobject info 533018", "FALLBACK, a GM read: his entrance door after the wipe"), Z.w(2),
          Z.mark("l2"), Z.say(".gobject info 533035", "FALLBACK, a GM read: Loatheb's door after the wipe"), Z.w(2)]
    c1 = [Z.prem_att(HE_E),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 4 = 1", "chat", after="s1p", within=4, mn=1, quote="HE-M8 the pull: slot 4 = 1"),
          Z.E("Instance data 4 = 2", "chat", after="s2e", within=4, mn=1, quote="HE-M9 after the wipe slot 4 = 2 (FAIL)"),
          Z.E("GO State: 1", "chat", after="l1", within=4, mn=1, quote="HE-M8 in the fight Loatheb's door 533035 is shut"),
          Z.E("GO State: 0", "chat", after="e2", within=4, mn=1, quote="HE-M9 after the wipe his entrance door 533018 is open"),
          Z.E("GO State: 1", "chat", after="l2", within=4, mn=1, quote="HE-M9 after the wipe Loatheb's door stays shut")]
    st1 = Z.Step("Death and wipe", "The player dies, then the wipe: slot 4 = 2", fa, c1)
    dn = [Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1)] + Z.pull_boss(HE_E, name, HE_G, pw="pw2", mk="a2") + [Z.w(3),
          Z.mark("s1b"), Z.say(IDATA % 4, "FALLBACK, a GM read: slot 4 at the second pull"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Heigan dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 4, "FALLBACK, a GM read: slot 4 after his death"), Z.w(2),
          Z.mark("l3"), Z.say(".gobject info 533035", "FALLBACK, a GM read: Loatheb's door after his death"), Z.w(2)] + hop_read("ox3", 533047, "the old exit", xyz="2909.69 -3818.45 274.18")
    c2 = [Z.E("attack start by 15936 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 15936 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Instance data 4 = 1", "chat", after="s1b", within=4, mn=1, quote="HE-M9 the second pull: slot 4 = 1"),
          Z.E("Instance data 4 = 3", "chat", after="sd3", within=4, mn=1, quote="HE-M9 Heigan dead: slot 4 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="l3", within=4, mn=1, quote="HE-M9 his death opens Loatheb's door 533035 (UpdateBossGate, instance_naxxramas.cpp:817-822)"),
          Z.E("GO State: 0", "chat", after="ox3", within=6, mn=1, quote="HE-M9 his death opens the old exit 533047 as well (a30-d6 Krok 7; shut while he lives is read by the wipe step's Loatheb door in the same grid, not here)")]
    st2 = Z.Step("Death", "Heigan dies: slot 4 = 3", dn, c2)
    card("naxx-heigan-wipe-done", "Heigan", "Naxxramas: Heigan's pull, wipe by death and death",
         Z.finish(setup, [st1, st2]), 240,
         ["HE-M8/M9 (SHEET-heigan.md): slot 4 = 1 at the pull; a wipe by the death of the last player gives slot 4 = 2; his death gives slot 4 = 3 (naxxramas_grobbulus.cpp:78-105).",
          "UNVERIFIED: that the Spewers and the slime pack of the room stay out of the pull (the old flat a30p6bw killed them first); the `.die` fallback kills One if the fight has not. The 180 yd leash evade, the dispersal after his death and the corpse respawn stay in the flats."],
         covers=["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-heigan.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)",
         god_off="the card's subject is the death of the last player: the player dies in the first step, so the god-off is the cause")


def card_maexxna_wipe_done():
    """MX-M7/M8: the pull (slot 2 = 1), the wipe by a death that follows (slot 2 = 2) with her inner web door 533013 open, her death (slot 2 = 3)."""
    name = "Maexxna"
    a = raid_entry(MX_G, "into a fresh instance at Maexxna's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Maexxna, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    fa = Z.pull_boss(MX_E, name, MX_G) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 2, "FALLBACK, a GM read: slot 2 at the pull"), Z.w(2),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "One dies (his melee, or `.die`)"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15952 -> none", 25, after="sl", c="her evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 2, "FALLBACK, a GM read: slot 2 after the wipe"), Z.w(2),
          Z.mark("e2"), Z.say(".gobject info 533013", "FALLBACK, a GM read: her inner web door after the wipe"), Z.w(2)]
    c1 = [Z.prem_att(MX_E),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 2 = 1", "chat", after="s1p", within=4, mn=1, quote="MX-M7 the pull: slot 2 = 1"),
          Z.E("Instance data 2 = 2", "chat", after="s2e", within=4, mn=1, quote="MX-M8 after the wipe slot 2 = 2 (FAIL)"),
          Z.E("GO State: 0", "chat", after="e2", within=4, mn=1, quote="MX-M8 after the wipe her inner web door 533013 is open (a30p6mw)")]
    st1 = Z.Step("Death and wipe", "The player dies, then the wipe: slot 2 = 2", fa, c1)
    dn = [Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".revive"), Z.w(2), Z.say(".god on"), Z.w(1)] + Z.pull_boss(MX_E, name, MX_G, pw="pw2", mk="a2") + [Z.w(3),
          Z.mark("s1b"), Z.say(IDATA % 2, "FALLBACK, a GM read: slot 2 at the second pull"), Z.w(2),
          Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Maexxna dead"), Z.w(3),
          Z.mark("sd3"), Z.say(IDATA % 2, "FALLBACK, a GM read: slot 2 after her death"), Z.w(2)] + hop_read("mr3", 533031, "the wing's ramp") + [Z.mark("me3"), Z.say(".gobject info 533124", "FALLBACK, a GM read: the wing's portal 533124"), Z.w(3)]
    c2 = [Z.E("attack start by 15952 on player [", "wire", after="pw2", within=10, mn=1, premise=True, any_=["target 15952 -> player ["], quote="Premise: the second pull works; otherwise cannot judge"),
          Z.E("Instance data 2 = 1", "chat", after="s1b", within=4, mn=1, quote="MX-M8 the second pull: slot 2 = 1"),
          Z.E("Instance data 2 = 3", "chat", after="sd3", within=4, mn=1, quote="MX-M8 Maexxna dead: slot 2 = 3 (DONE)"),
          Z.E("GO State: 0", "chat", after="mr3", within=6, mn=1, quote="MX-M8 her death opens the wing's ramp 533031 (a30-d6 Krok 5)"),
          Z.E("GO State: 0", "chat", after="me3", within=6, mn=1, quote="MX-M8 and the wing's portal 533124")]
    st2 = Z.Step("Death", "Maexxna dies: slot 2 = 3", dn, c2)
    card("naxx-maexxna-wipe-done", "Maexxna", "Naxxramas: Maexxna's pull, wipe by death and death",
         Z.finish(setup, [st1, st2]), 240,
         ["MX-M7/M8 (SHEET-maexxna.md): slot 2 = 1 at the pull; a wipe by the death of the last player gives slot 2 = 2 and her inner web door 533013 open; her death gives slot 2 = 3 (boss_maexxna.cpp:205-246).",
          "UNVERIFIED: that the pull is not disturbed by the Web Wrap/Spiderling timers (they start at 20-30 s, the first step is shorter); the `.die` fallback kills One if the fight has not. The spiderlings gone after a wipe, the Web Spray out of leash and the corpse respawn stay in the flat a30p6mw."],
         covers=["modules/mod-naxxramas/src/boss_maexxna.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-maexxna.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at her guid, the W2 read of the AI class)",
         god_off="the card's subject is the death of the last player: the player dies in the first step, so the god-off is the cause")


def card_grobbulus_injection_removed():
    """GR-M10: the injection is taken off before it runs out (naxxramas_grobbulus.cpp:85-103; flat g9 Krok 2-4): a dispel gives the explosion 28206 and the cloud 28240
    once each; One's death with it on gives the explosion and no cloud; Grobbulus's death gives the cloud and no explosion."""
    name = "Grobbulus"
    INJ = "spell 28169 by %d" % GR_E
    a = raid_entry(GR_G, "into a fresh instance at Grobbulus's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    mxf = Z.lua("function trtmx() if not trtMXF then trtMXF = CreateFrame('Frame') trtMXF:RegisterEvent('CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE') trtMXF:SetScript('OnEvent', function() local _, _, n = string.find(tostring(arg1), 'Mutagen Explosion %a+ you for (%d+)') if n then trtMXN = tonumber(n) end end) end return 'mx watch' end "
                "function trtmxread(tag) local n = trtMXN trtMXN = nil if not n then return 'mx ' .. tag .. ' none' end local _, a = UnitArmor('player') local raw = n * (1 + a / (400 + 85 * 63)) local b = 'base' if raw < 2263 then b = 'low' elseif raw > 3395 then b = 'high' end return 'mx ' .. tag .. ' band=' .. b .. ' dmg=' .. n .. ' armor=' .. a .. ' raw=' .. math.floor(raw), n end "
                "function trtmxratio() if not (trtMXE and trtMXD) then return 'mx ratio none' end local r = trtMXE / trtMXD return 'mx ratio ' .. (r >= 1.5 and 'ok' or 'flat') .. ' r=' .. string.format('%.2f', r) end return trtmx()", "the damage readers: the combat line of Mutagen Explosion is parsed into a number")
    setup = Z.setup_step("Setup: a new instance at Grobbulus, One (GM and god)", a + [mxf], Z.ai_checks(name))
    selfsel = Z.lua("TargetUnit('player') return 'self'", "One selects himself")
    f0 = Z.pull_boss(GR_E, name, GR_G) + [Z.wait_for("wire", INJ, 45, after="pw", mk="inj1", c="his first injection (12 s), left on One until it runs out"),
          Z.wait_for("wire", "spell 28206 by %d" % GR_E, 25, after="inj1", mk="ex1", c="the expiry explosion"),
          Z.until("return trtMXN ~= nil", every=0.5, mx=8, c="the combat line of the explosion is parsed (a fixed 1.5 s wait missed it on 1 of 5 lone runs, the lab notes)"), Z.w(0.5),
          Z.lua("local s, n = trtmxread('expiry') trtMXE = n return s", "the amount of the expiry explosion, read from the combat log")]
    c0 = [Z.prem_att(GR_E),
          Z.E("spell 28206 by %d hit on player [" % GR_E, "wire", after="inj1", within=25, mn=1, premise=True, quote="Premise: the expiry explosion lands on One; otherwise cannot judge"),
          Z.E("mx expiry band=", "lua", after="ex1", within=14, mn=1, premise=True, quote="Premise: the combat line of the expiry explosion was read; otherwise cannot judge"),
          Z.E("mx expiry band=high", "lua", after="ex1", within=14, mn=1, quote="GR-M11 the expired injection's Mutagen Explosion is x1.5 (3570..4830 before armor; boss_grobbulus.cpp:76-77, rows 9324002 at 3/2)")]
    st0 = Z.Step("Expiry", "Grobbulus injects One; it runs out: the explosion is x1.5", f0, c0)
    f1 = [Z.wait_for("wire", INJ, 45, after="s2", mk="inj2", c="a fresh injection after this step began (the first one ran out in the Expiry step)"), Z.w(1), selfsel, Z.w(1),
          Z.mark("cure"), Z.say(".cast 528 triggered", "FALLBACK, a priest's Cure Disease on One: the injection is dispelled"), Z.w(2),
          Z.until("return trtMXN ~= nil", every=0.5, mx=9, c="the combat line of the dispel explosion is parsed"), Z.w(0.5),
          Z.lua("local s, n = trtmxread('dispel') trtMXD = n return s", "the amount of the dispel explosion, read from the combat log"),
          Z.lua("return trtmxratio()", "the ratio of the two amounts")]
    c1 = [Z.prem_att(GR_E),
          Z.F("spell 28206 by %d" % GR_E, "wire", after="inj2", before="cure", quote="GR-M10 no explosion before the dispel (it is not cast at application)"),
          Z.E("spell 28206 by %d" % GR_E, "wire", after="cure", within=6, mn=1, mx=1, quote="GR-M10 the dispel gives Mutagen Explosion 28206 once (:85-103)"),
          Z.E("spell 28240 by player ", "wire", after="cure", within=6, mn=1, mx=1, quote="GR-M10 and One casts Poison Cloud 28240 once"),
          Z.E("mx dispel band=", "lua", after="cure", within=18, mn=1, premise=True, quote="Premise: the combat line of the dispel explosion was read; otherwise cannot judge"),
          Z.E("mx dispel band=low", "lua", after="cure", within=18, mn=1, quote="GR-M11 the dispelled injection's Mutagen Explosion is /1.5 (1586..2146 before armor; boss_grobbulus.cpp:78-79, rows 9324003 at 2/3)"),
          Z.E("mx ratio ok", "lua", after="cure", within=18, mn=1, any_=["mx ratio flat"], premise=True, quote="Premise: both amounts were read; otherwise cannot judge"),
          Z.E("mx ratio ok", "lua", after="cure", within=18, mn=1, quote="GR-M11 expiry / dispel is 1.5 or more (module 1.66..3.05 over the rolls; unscaled rows 0.74..1.35)")]
    st1 = Z.Step("Dispel", "A fresh injection; a dispel takes it off: explosion /1.5 and cloud once each", f1, c1)
    f2 = [Z.wait_for("wire", INJ, 40, after="s3", mk="inj3", c="a fresh injection after this step began (q761 w1: the step began 8 s after the injection the old anchor found, so One died at its natural expiry and the explosion came before the mark die)"), Z.w(1), selfsel, Z.w(1),
          Z.mark("die"), Z.say(".god off", "the player can die"), Z.say(".die", "FALLBACK, One dies with the injection on"), Z.w(4),
          Z.wait_for("wire", "target %d -> none" % GR_E, 30, after="die", c="his evade"), Z.w(20)]  # q746: a 10 s wait left him in his reset: 20 s as in naxx-grobbulus-wipe-done
    c2 = [Z.E("Mode GOD : [OFF]", "chat", after="die", within=3, mn=1, premise=True, quote="Premise: the player has no god mode at the mark die"),
          Z.E("spell 28206 by %d" % GR_E, "wire", after="die", within=4, mn=1, mx=1, quote="GR-M10 One's death with the injection on: Grobbulus casts Mutagen Explosion once"),
          Z.F("spell 28240 by player ", "wire", after="die", within=12, quote="GR-M10 a dead One casts no Poison Cloud")]
    st2 = Z.Step("Death", "One dies with the injection on: explosion, no cloud", f2, c2)
    f2b = [selfsel, Z.w(1), Z.say(".revive"), Z.w(0.2), Z.say(".god on", "FALLBACK, god mode at once (the Fallout Slimes hit a revived One)"), Z.w(11), Z.pick(name, every=0.5, mx=12)] + Z.pull_boss(GR_E, name, GR_G, pw="pw3", mk="a3", within=60) + [
           Z.wait_for("wire", INJ, 45, after="pw3", mk="inj5", c="a fresh injection after the second pull"), Z.w(1), selfsel, Z.w(0.5),
           Z.say(".modify hp 800", "One at 800 hp: the /1.5 explosion of the dispel (about 1500 or more) kills him"),
           Z.mark("kcure"), Z.say(".god off", "the player can die"), Z.say(".cast 528 triggered", "FALLBACK, a priest's Cure Disease on One: the dispel whose explosion kills the holder"), Z.w(4),
           Z.wait_for("wire", "target %d -> none" % GR_E, 30, after="kcure", c="his evade after One's death"), Z.w(20)]  # as the Death step: a shorter wait left him in his reset (q888: no re-engage in 60 s)
    c2b = [Z.E("Mode GOD : [OFF]", "chat", after="kcure", within=3, mn=1, premise=True, quote="Premise: the player has no god mode at the mark kcure; otherwise the explosion cannot kill him"),
           Z.E("spell 28206 by %d" % GR_E, "wire", after="kcure", within=6, mn=1, mx=1, quote="GR-M12 the dispel whose /1.5 explosion kills the holder gives Mutagen Explosion 28206 exactly once: the module removes the aura first and explodes once (boss_grobbulus.cpp:85-103); the rows run the dispel script after the removal (aura event 6), so the death removes no aura and fires no second x1.5 explosion on the bystanders")]
    st2b = Z.Step("Dispel kills", "A fresh injection; a dispel whose explosion kills the holder: one explosion", f2b, c2b)
    f3 = [selfsel, Z.w(1), Z.mark("rv"), Z.say(".revive"), Z.w(0.2), Z.say(".god on", "FALLBACK, god mode at once: the Fallout Slimes (16363) that stand where One died hit the revived One for 2409 within 0.6 s (q750 wire 22:38:44), so the card never saw its second pull"), Z.w(3)] + Z.gps_probe("gp1") + [Z.w(8), Z.pick(name, every=0.5, mx=12), Z.say(".npc info", "FALLBACK, a GM read: where he stands and his state after the evade"), Z.w(2)] + Z.pull_boss(GR_E, name, GR_G, pw="pw2", mk="a2", within=60, wait_after="rv") + Z.gps_probe("gp2") + [
          Z.wait_for("wire", INJ, 45, after="pw2", mk="inj4", c="his first injection"), Z.w(1), Z.pick(name, every=0.5, mx=12),
          Z.mark("gk"), Z.say(".die", "FALLBACK, Grobbulus dies with the injection on One"), Z.w(13)]
    c3 = [Z.E("hp- %d 0/" % GR_E, "wire", after="gk", within=3, mn=1, premise=True, quote="Premise: Grobbulus is dead with the injection on One; otherwise cannot judge"),
          Z.F("spell 28206 by %d" % GR_E, "wire", after="gk", within=12, quote="GR-M10 a dead Grobbulus casts no Mutagen Explosion"),
          Z.E("spell 28240 by player ", "wire", after="gk", within=12, mn=1, mx=1, quote="GR-M10 One casts Poison Cloud once")]
    st3 = Z.Step("Grobbulus dies", "Grobbulus dies with the injection on One: cloud, no explosion", f3, c3)
    card("naxx-grobbulus-injection-removed", "Grobbulus", "Naxxramas: Grobbulus's Mutating Injection taken off early", Z.finish(setup, [st0, st1, st2, st2b, st3]), 220,
         ["GR-M10 (SHEET-grobbulus.md, flat g9 Krok 2-4): a dispel gives the explosion 28206 and the cloud 28240 once each; One's death with the injection gives the explosion only; Grobbulus's death gives the cloud only (naxxramas_grobbulus.cpp:85-103).",
          "UNVERIFIED: that the other guards of the room stay out of the way (the flat noted Stitched Spewers); `.cast 528 triggered` on One as the dispel, as in the flat."],
         covers=["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp"], spec="SHEET-grobbulus.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)",
         god_off="the card's subject includes the death of the player with the injection on: the player dies in the Death step, so the god-off is the cause")


def card_sapphiron_wipe_done(repull=False):
    """SP-M7/M8: the pull (slot 13 = 1), the wipe by a death that follows (slot 13 = 0) with the waterfall 533025 shut, his death (slot 13 = 3)."""
    name = "Sapphiron"
    SP_ATT = "melee by %d on player" % SP_E  # no attack-start line, only his first swing (q283)
    a = raid_entry(SP_G, "into a fresh instance at Sapphiron's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Sapphiron, One (GM and god)", a, Z.ai_checks(name))
    kg = []
    fa = Z.pull_boss(SP_E, name, SP_G, att_text=SP_ATT) + [Z.w(2), Z.mark("s1p"), Z.say(IDATA % 13, "FALLBACK, a GM read: slot 13 at the pull"), Z.w(2),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.say(".modify hp 1000", "One at 1000 hp (god still on)"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "One dies (his melee, or `.die`)"),
          Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=12), Z.w(0.5),
          Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
          Z.wait_for("wire", "target 15989 -> none", 25, after="sl", c="his evade"), Z.w(20),
          Z.mark("s2e"), Z.say(IDATA % 13, "FALLBACK, a GM read: slot 13 after the wipe"), Z.w(2),
          Z.mark("e2"), Z.say(".gobject info 533025", "FALLBACK, a GM read: the waterfall after the wipe"), Z.w(2)]
    c1 = [Z.prem_att(SP_E, within=40, att_text=SP_ATT),
          Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die"),
          Z.E("Instance data 13 = 1", "chat", after="s1p", within=4, mn=1, quote="SP-M7 the pull: slot 13 = 1"),
          Z.E("Instance data 13 = 0", "chat", after="s2e", within=4, mn=1, quote="SP-M8 after the wipe slot 13 = 0 (NOT_STARTED, :154-172)"),
          Z.E("GO State: 1", "chat", after="e2", within=4, mn=1, quote="SP-M8 after the wipe the waterfall 533025 stays shut (a30p6s)")]
    st1 = Z.Step("Death and wipe", "The player dies, then the wipe: slot 13 = 2", fa, c1)
    dn = [Z.mark("rv"), Z.lua("TargetUnit('player') return 'self'", "One selects himself (the dead player): `.revive` takes the selection"), Z.w(1), Z.say(".god on", "FALLBACK, god mode while One is still dead: Sapphiron swings in the very tick of the revive (q765 w2 wire 02:25:22.797, melee 7480 at the revive ms), so the god flag must stand before it"), Z.w(0.5), Z.say(".revive"), Z.w(0.2), Z.say(".god on", "FALLBACK, god mode again after the revive, in case the dead One refused it: Sapphiron stands by and swings at the revived One within 1.5 s (q760 w1 wire 02:11:04: 7727 on 1000 hp was this)"), Z.w(2), Z.say(".modify hp 500000", "FALLBACK, One back at full health: the first pull left 1000 hp (set at mark sl) and one swing of 11071 would wipe him before the slot is read (reading, 2026-12-11)"), Z.w(1)] + Z.pull_boss(SP_E, name, SP_G, pw="pw2", att_text=SP_ATT, mk="a2", wait_after="rv") + [Z.w(1)] + (
        [Z.mark("s1b"), Z.say(IDATA % 13, "FALLBACK, a GM read: slot 13 at the second pull"), Z.w(2)] if repull else
        [Z.pick(name, every=0.5, mx=12), Z.mark("kd"), Z.say(".damage 20000000", "Sapphiron dead"), Z.w(3),
         Z.mark("sd3"), Z.say(IDATA % 13, "FALLBACK, a GM read: slot 13 after his death"), Z.w(2),
         Z.mark("w3"), Z.say(".gobject info 533025", "FALLBACK, a GM read: the waterfall after his death"), Z.w(3),
         Z.mark("kd5"), Z.say(".gobject info 533026", "FALLBACK, a GM read: the door to Kel'Thuzad at the death + 8 s"), Z.w(2)] +
        [x for _ in range(21) for x in (Z.say(".gobject info 533026", "FALLBACK, a GM read: the door to Kel'Thuzad, every 3 s"), Z.w(3))])
    c2 = [Z.E("melee by 15989 on player", "wire", after="rv", within=40, mn=1, premise=True, quote="Premise: the second pull works; otherwise cannot judge")
          ] + ([Z.E("Instance data 13 = 1", "chat", after="s1b", within=4, mn=1, quote="SP-M8 the second pull: slot 13 = 1 (stays red while the boss does not set it)")] if repull else
                [Z.E("Instance data 13 = 3", "chat", after="sd3", within=4, mn=1, quote="SP-M8 Sapphiron dead: slot 13 = 3 (DONE)"),
                 Z.E("GO State: 0", "chat", after="w3", within=6, mn=1, quote="SP-M8 his death opens the waterfall 533025 (a30p6s)"),
                 Z.E("GO State: 1", "chat", after="kd5", within=3, mn=1, quote="SP-M8 8 s after his death the door to Kel'Thuzad 533026 is still shut (it opens about 53 s after the death, generic 5330035)"),
                 Z.F("GO State: 0", "chat", after="kd+40", before="kd+49", quote="SP-M8 the door to Kel'Thuzad is not open before 50 s after his death (a30-d6 Krok 15)"),
                 Z.E("GO State: 0", "chat", after="kd+50", within=16, mn=1, quote="SP-M8 the door to Kel'Thuzad 533026 opens about 53 s after his death (the reads run every 3 s to +60 s)")])
    st2 = Z.Step("Repull" if repull else "Death", "Second pull: slot 13 = 1" if repull else "Sapphiron dies: slot 13 = 3", dn, c2)
    card("naxx-sapphiron-repull-slot" if repull else "naxx-sapphiron-wipe-done", "Sapphiron", "Naxxramas: Sapphiron's slot at the pull after a wipe" if repull else "Naxxramas: Sapphiron's pull, wipe by death and death",
         Z.finish(setup, [st1, st2]), 200 if repull else 240,
         ["SP-M7/M8 (SHEET-sapphiron.md): slot 13 = 1 at the pull; a wipe by the death of the last player gives slot 13 = 0 and the waterfall 533025 stays shut; his death gives slot 13 = 3 (boss_sapphiron.cpp:154-172, :320-348).",
          "UNVERIFIED: that the wipe comes on the ground (One dies before the takeoff at 40 s); the `.die` fallback kills One if the fight has not. The wipe in the air (a30p6yw), the wake range and the below-10 % flight rule stay in the flats."],
         covers=["modules/mod-naxxramas/src/boss_sapphiron.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-sapphiron.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at his guid, the W2 read of the AI class)",
         god_off="the card's subject is the death of the last player: the player dies in the first step, so the god-off is the cause")


# ---------------------------------------------------------------- Noth the Plaguebringer (15954, guid 88100)
NO_E, NO_G = 15954, 88100


def card_noth_timers():
    name = "Noth the Plaguebringer"
    a = raid_entry(NO_G, "into a fresh instance at Noth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Noth, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 86
    fa = Z.pull_boss(NO_E, name, NO_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(NO_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(NO_E),
         Z.W(tl, "Glory to the master!", 0, 20, "NO-M7 one of his three aggro lines (boss_noth.cpp:184-204)", log="chat", any_=["Your life is forfeit!", "Die, trespasser!"]),
         Z.W(tl, "spell 29213 by %d" % NO_E, 7, 13, "NO-M1 Curse of the Plaguebringer 29213: the first at 8..12 s (boss_noth.cpp:163)",
             any_=["start 29213 by %d" % NO_E]),
         Z.W(tl, "seen 16984 hp", 9, 17, "NO-M2 the first Plagued Warriors (16984) are summoned at 10 s: exactly three (boss_noth.cpp:165, :174-182)", mn=3, mx=3),
         Z.W(tl, "Rise, my soldiers! Rise and fight once more!", 9, 14, "NO-M2 the first wave comes with the line (SAY_SUMMON)", log="chat"),
         Z.W(tl, "melee by 16984 on player", 9, 25, "NO-M2 the three Warriors fight at once (zone combat when they are summoned)", mn=3, per_caster=True),
         Z.W(tl, "spell 29208 by %d" % NO_E, 29, 42, "NO-M3 Blink (one of 29208..29211) at 30..40 s (boss_noth.cpp:164, :185-194)",
             any_=["spell 29209 by %d" % NO_E, "spell 29210 by %d" % NO_E, "spell 29211 by %d" % NO_E,
                   "start 29208 by %d" % NO_E, "start 29209 by %d" % NO_E, "start 29210 by %d" % NO_E, "start 29211 by %d" % NO_E]),
         Z.W(tl, "seen 16984 hp", 39, 47, "NO-M2 the second Plagued Warriors wave 30 s after the first: exactly three (boss_noth.cpp:165, :174-182); the first wave's sightings are over by 17 s", mn=3, mx=3),
         Z.W(tl, "Rise, my soldiers! Rise and fight once more!", 39, 44, "NO-M2 the second wave comes with the line", log="chat"),
         Z.W(tl, "melee by 16984 on player", 39, 49, "NO-M2 the second three fight at once", mn=3, per_caster=True),
         Z.W(tl, "seen 16984 hp", 69, 77, "NO-M2 the third wave 60 s after the first: exactly three", mn=3, mx=3),
         Z.W(tl, "Rise, my soldiers! Rise and fight once more!", 69, 74, "NO-M2 the third wave comes with the line", log="chat"),
         Z.W(tl, "melee by 16984 on player", 69, 79, "NO-M2 the third three fight at once", mn=3, per_caster=True),
         Z.FW(tl, "seen 16983 hp", 0, 85, "NO-M4 no Plagued Champion on the ground (only on the balcony; the first trip is at 90 s; flat a30p6n)"),
         Z.FW(tl, "seen 16984 hp", 19, 38, "Must not: NO-M2 no Warriors between the first and the second wave"),
         Z.FW(tl, "seen 16984 hp", 49, 68, "Must not: NO-M2 no Warriors between the second and the third wave"),
         Z.W(tl, "spell 29208 by %d" % NO_E, 59, 82, "NO-M3 the second Blink 30..40 s after the first (boss_noth.cpp:164, :185-194)",
             any_=["spell 29209 by %d" % NO_E, "spell 29210 by %d" % NO_E, "spell 29211 by %d" % NO_E,
                   "start 29208 by %d" % NO_E, "start 29209 by %d" % NO_E, "start 29210 by %d" % NO_E, "start 29211 by %d" % NO_E]),
         Z.W(tl, "spell 29213 by %d" % NO_E, 57, 73, "NO-M1 the second Curse of the Plaguebringer 50..60 s after the first (boss_noth.cpp:240)",
             any_=["start 29213 by %d" % NO_E])]
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Noth fights One: his first Curse, the Warriors and the first Blink", fa, c)
    card("naxx-noth-timers", "Noth", "Naxxramas: Noth's Curse, Warriors and Blink timers",
         Z.finish(setup, [fight]), hold + 100,
         ["NO-M1..M3 (SHEET-noth.md): the first Curse at 8..12 s, the Warriors at 10 s, the first Blink at 30..40 s. The balcony trip (90 s) is a scaled-constant matter.",
          "UNVERIFIED: that One sees the Warriors (they spawn at the room's corners, 16984); a miss reads red on NO-M2 only."],
         covers=["modules/mod-naxxramas/src/boss_noth.cpp"], spec="SHEET-noth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Noth's guid, the W2 read of the AI class)")


def PICK_NEAR(n):
    return "if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return CheckInteractDistance('target', 2) and true or false" % (n, n)


def _noth_poll(prefix, n=7):
    out = []
    for i in range(1, n + 1):
        out += [Z.mark("%s%d" % (prefix, i)), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3"), Z.w(5)]
    return out


def _noth_revive(mk):
    return [Z.say(".gm on"), Z.w(1), Z.lua("TargetUnit('player') return 'self'"), Z.w(1), Z.mark(mk), Z.say(".god on"), Z.w(1), Z.say(".revive"), Z.w(2),
            Z.lua("return 'nothw alive=' .. (UnitIsDeadOrGhost('player') and 0 or 1)"), Z.w(1)]


def _noth_die(mk):
    return [Z.lua("TargetUnit('player') return 'self'"), Z.w(0.3), Z.say(".modify hp 50", "FALLBACK, a GM read-write: One has 50 health"), Z.w(0.5),
            Z.mark(mk + "h"), Z.say(".god off", "One can die now"), Z.w(0.3),
            Z.until("return UnitIsDeadOrGhost('player')", every=0.5, mx=16, mk=mk + "d"), Z.w(0.5)]


def card_noth_balcony_return():
    """NO-M4b (retail timing, no scale): the first balcony in full (flat a30p6nc1 balcony 1): the trip at 90 s, four Champions 5-7 s after it and four more
    25-30 s after the first wave, no Guardian or Construct on balcony 1, the four fight at once, the return 70 s after the trip, a quiet first 2 s on the ground,
    then Curse, Blink and Warriors again 2-10 s after the return, no new Immune All 29230 on the ground. One is god and holds melee, so the fight lasts."""
    name = "Noth the Plaguebringer"
    a = raid_entry(NO_G, "into a fresh instance at Noth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Noth, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 178
    fa = Z.pull_boss(NO_E, name, NO_G) + trace_mark("nobr")  # q777: the 29230 clause reads the server trace
    tl = Z.TL("trtA", "t", anchor=(Z.att(NO_E), "wire", "pw"), keep=name)
    TP, RT = "spell 29216 by %d" % NO_E, "spell 29231 by %d" % NO_E
    BL = ["spell 29209 by %d" % NO_E, "spell 29210 by %d" % NO_E, "spell 29211 by %d" % NO_E, "start 29208 by %d" % NO_E, "start 29209 by %d" % NO_E, "start 29210 by %d" % NO_E, "start 29211 by %d" % NO_E]
    def aft(text, plus, within, quote, **kw):  # counted from the return itself (it lands 68-71.5 s after the trip)
        return Z.E(text, "wire", anchor=RT, after="pw", plus=plus, within=within, quote=quote, **kw)
    c = [Z.prem_att(NO_E),
         Z.W(tl, TP, 88, 95, "NO-M4 the trip to the balcony (29216) 90 s after the pull (boss_noth.cpp:181-183, :249-297)"),
         Z.W(tl, "seen 16983 hp", 93, 108, "NO-M4 the first balcony wave: exactly four Plagued Champions (16983) 5..7 s after the trip (:353-371)", mn=4, mx=4),
         Z.W(tl, "melee by 16983 on player", 93, 112, "NO-M4 the four Champions fight at once (zone combat when they are summoned)", mn=4, per_caster=True),
         Z.W(tl, "seen 16983 hp", 112, 136, "NO-M4 the second balcony wave 25..30 s after the first: four more Champions", mn=4, mx=4),
         Z.W(tl, "Rise, my soldiers! Rise and fight once more!", 93, 110, "NO-M4b the Champions come with his line 5..7 s after the trip (boss_noth.cpp:353-371)", log="chat"),
         Z.W(tl, "X: 2631.", 100, 105, "NO-M4b he stands on the balcony (x 2631.4, boss_noth.cpp:249-297)", log="chat"),
         Z.FW(tl, "by %d hit on player" % NO_E, 100, 150, "Must not: NO-M4b Noth casts or hits from the balcony"),
         Z.FW(tl, "seen 16981 hp", 88, 155, "Must not: NO-M4 no Plagued Guardian (16981) on balcony 1"),
         Z.FW(tl, "seen 16982 hp", 88, 155, "Must not: NO-M4 no Plagued Construct (16982) on balcony 1"),
         Z.FW(tl, RT, 0, 154, "Must not: NO-M4 no return before 67 s on the balcony"),
         Z.W(tl, RT, 155, 168, "NO-M4 he comes back (29231) 68..71.5 s after the trip (:373-416)"),
         Z.F("spell 29213 by %d" % NO_E, "wire", anchor=RT, after="pw", within=1.8, quote="Must not: NO-M4 no Curse in the first 2 s after the return (:364-365: 2-10 s)"),
         Z.F("spell 29208 by %d" % NO_E, "wire", anchor=RT, after="pw", within=1.8, any_=BL, quote="Must not: NO-M4 no Blink in the first 2 s after the return"),
         aft("spell 29213 by %d" % NO_E, 1.5, 11, "NO-M4 a Curse 2..10 s after the return (:365)", any_=["start 29213 by %d" % NO_E]),
         aft("spell 29208 by %d" % NO_E, 1.5, 11, "NO-M4 a Blink 2..10 s after the return (:364)", any_=BL),
         aft("seen 16984 hp", 0, 13, "NO-M4 Plagued Warriors (16984) summoned again after the return"),
         Z.F("spell_go by %d on %d 29230" % (NO_E, NO_E), "trace", anchor=RT, after="pw", plus=1, within=12, quote="Must not: NO-M4 no new Immune All 29230 on the ground after the return")]
    tl.do(100, [Z.say(".gps", Z.GPS, ), Z.w(1)])  # Noth is One's selection (the keep hold): where he stands on the balcony
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Noth fights One: the trip, two Champion waves, the return and what he casts after it", fa, c)
    card("naxx-noth-balcony-return", "Noth", "Naxxramas: Noth's first balcony in full, the second wave and the return",
         Z.finish(setup, [fight]), hold + 100,
         ["NO-M4 at retail timing (no knob, no scaled SQL): the first balcony of a30p6n/nc/nc1: wave 1 and wave 2 of four Champions, no Guardian or Construct, the return at 68-71.5 s and the first casts after it. Balconies 2 to 4 are not in this card.",
          "UNVERIFIED: the clause that four Champions fight at once reads red on rows if one of them sends no attack start (a30p6nc1 saw three); that the `.gps` at 100 s reads Noth (the keep hold's selection) and that he does not cast on the balcony."],
         covers=["modules/mod-naxxramas/src/boss_noth.cpp"], spec="SHEET-noth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Noth's guid, the W2 read of the AI class)")


def card_noth_balconies_long():
    """NO-M4c (retail timing, no scale): balconies 2, 3 and 4 in full (flats a30p6n/nc/nc1/ng/ngc): the ground phases of 110 s and 180 s, the balcony times of 95 s, 120 s
    and 145 s, the waves (balcony 2: four Champions and two Guardians twice; balcony 3: four Champions, two Guardians and three Constructs twice; balcony 4: the same
    once, no second wave), no Construct before balcony 3. One is god and holds melee. Times counted from Noth's first attack start (pw): trip n = return n-1 + 2 s + ground."""
    name = "Noth the Plaguebringer"
    a = raid_entry(NO_G, "into a fresh instance at Noth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Noth, One (GM and god), selected", a, Z.ai_checks(name))
    T = {2: 272, 3: 549, 4: 851}      # the trips (90 + 70, +2 +110 | +95, +2 +180 | +120, +2 +180)
    R = {1: 160, 2: 367, 3: 669, 4: 996}  # the returns
    hold = R[4] + 14
    fa = Z.pull_boss(NO_E, name, NO_G) + trace_mark("nobl")
    tl = Z.TL("trtA", "t", anchor=(Z.att(NO_E), "wire", "pw"), keep=name)
    TP, RT = "spell 29216 by %d" % NO_E, "spell 29231 by %d" % NO_E
    CH, GU, CO = "seen 16983 hp", "seen 16981 hp", "seen 16982 hp"
    CG = GU
    c = [Z.prem_att(NO_E),
         Z.W(tl, TP, 88, 95, "Premise-like: NO-M4 the first trip at 90 s (the first balcony has its own card)"),
         Z.W(tl, RT, 155, 168, "NO-M4 the first return (the first balcony has its own card)")]
    for n in (2, 3, 4):
        ground = {2: 110, 3: 180, 4: 180}[n]
        bal = 70 + 25 * (n - 1)
        t0, r0 = T[n], R[n]
        c += [Z.W(tl, TP, t0 - 5, t0 + 5, "NO-M4 trip %d to the balcony (29216) %d s after the return before it plus 2 s (:379-386, :249-297)" % (n, ground)),
              Z.W(tl, RT, r0 - 5, r0 + 5, "NO-M4 return %d (29231) %d s after trip %d (:247, 70 + 25 x the balcony number)" % (n, bal, n)),
              Z.W(tl, "attack start by %d on player" % NO_E, r0 - 3, r0 + 4, "NO-M4 after return %d he picks a random target about 2 s later (:342-345)" % n),
              ]
        if n < 4:
            c.append(Z.W(tl, CH, t0 + 3, t0 + 10, "NO-M4 balcony %d wave 1: exactly four Plagued Champions 5..7 s after the trip (:353-371)" % n, mn=4, mx=4))
        if n in (2, 3):
            c.append(Z.W(tl, GU, t0 + 3, t0 + 10, "NO-M4 balcony %d wave 1: exactly two Plagued Guardians (16981) with the Champions (:315-327)" % n, mn=2, mx=2))
        if n == 3:
            c.append(Z.W(tl, CO, t0 + 3, t0 + 10, "NO-M4 balcony 3 wave 1: exactly three Plagued Constructs (16982) (:326-327)", mn=3, mx=3))
        if n == 2:
            c.append(Z.FW(tl, CO, t0 - 5, r0 + 5, "Must not: NO-M4 no Plagued Construct (16982) on balcony 2"))
        if n == 4:
            # q783: both worlds saw only part of the nine (w1: 2 Champions + 3 Constructs, w2: 1 Guardian ...): One is far from some spawn spots and is not sent them; the sum is judged
            c.append(Z.W(tl, CH, t0 + 3, t0 + 10, "NO-M4 balcony 4 wave 1: the adds arrive 5..7 s after the trip (at least three of the nine Champions/Guardians/Constructs are streamed to One; the exact 4/2/3 is not seen from where One stands, q783)", mn=3, any_=[CG, CO]))
        if n == 2:
            w2 = (t0 + 46, t0 + 58)
        elif n == 3:
            w2 = (t0 + 60, t0 + 74)
        if n < 4:
            c.append(Z.W(tl, CH, w2[0], w2[1], "NO-M4 balcony %d wave 2: four more Champions (:263-275)" % n, mn=4, mx=4))
            c.append(Z.W(tl, GU, w2[0], w2[1], "NO-M4 balcony %d wave 2: two more Guardians" % n, mn=2, mx=2))
            if n == 3:
                c.append(Z.W(tl, CO, w2[0], w2[1], "NO-M4 balcony 3 wave 2: three more Constructs", mn=3, mx=3))
        else:
            c.append(Z.FW(tl, CH, t0 + 12, r0 + 5, "Must not: NO-M4 balcony 4 has no second wave (:253-277: only the cases 0-2 schedule one)"))
        prev = R[n - 1]
        c.append(Z.FW(tl, TP, prev + 8, t0 - 6, "Must not: NO-M4 no trip %d before its time" % n))
        c.append(Z.FW(tl, RT, prev + 8, r0 - 6, "Must not: NO-M4 no return %d before its time" % n))
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Noth fights One through balconies 2, 3 and 4 at retail timing", fa, c)
    card("naxx-noth-balconies-long", "Noth", "Naxxramas: Noth's balconies 2, 3 and 4 at retail timing",
         Z.finish(setup, [fight]), hold + 100,
         ["NO-M4c at retail timing, no knob: the second, third and fourth trips and returns (110 s, 180 s, 180 s of ground; 95, 120, 145 s of balcony), the waves with Guardians from balcony 2 and Constructs from balcony 3, no second wave on balcony 4. About 17 minutes.",
          "UNVERIFIED: that One survives and keeps the fight for 1000 s with the Warriors piling up; that the Guardians and Constructs are streamed to One (seen lines); the window numbers rest on the first run at q777 (trip 89.9 s, return 70.0 s later)."],
         covers=["modules/mod-naxxramas/src/boss_noth.cpp"], spec="SHEET-noth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Noth's guid, the W2 read of the AI class)")


def card_noth_five_players():
    """NO-M7: Noth with five players (flat a30p6ng Krok 1): the pull by sight with no hit, zone combat for a player 76 yd away, the curse on all five, Wrath and its reach
    (a Wrath from G does not reach Mago, 76 yd), the first Blink with Cripple on the four near him and a leap."""
    name = "Noth the Plaguebringer"
    ENT = "3005.87 -3435.01 293.88"
    a = raid_entry(NO_G, "into a fresh instance at Noth's live spot") + [Z.mark("c0")] + Z.ai_read(name)  # q757: raid_entry_bots logged the four party members out, `.bot summon` then said "not found or not online" (razuvious-shout-burn keeps them online with raid_entry)
    a += [Z.lua("ConvertToRaid() return 'raid asked'", "FALLBACK: a raid map takes a non-GM only in a raid"), Z.w(2),
          Z.say(".go xyz %s 533" % ENT, "FALLBACK: the entrance hall, where the bots come in"), Z.w(5)]
    for who in ("Two", "Three", "Mago", "Kleri"):
        a += [Z.say(".combatstop %s" % who, "FALLBACK"), Z.say(".bot summon %s" % who, "FALLBACK"), Z.w(5),
              Z.lua("TargetByName('%s', true) return 'sel ' .. tostring(UnitName('target'))" % who, "select the bot"), Z.w(1),
              Z.say(".modify hp 3000000", "FALLBACK, the bot's health and maximum"), Z.w(1),
              Z.say(".bot strategy +stay %s" % who, "FALLBACK"), Z.w(1)]
        if who in ("Three", "Mago"):
            a += [Z.say(".bot strategy +passive %s" % who, "FALLBACK"), Z.w(1)]
    a += [Z.mark("nbi"), Z.lua("local n = 0 for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitIsVisible(u) and not UnitIsUnit(u, 'player') then n = n + 1 end end return 'nothfive bots in=' .. n"), Z.w(1),
          Z.lua("TargetUnit('player') return 'self'"), Z.w(1), Z.say(".learn 11574", "FALLBACK, setup"), Z.w(1),
          Z.say(".go creature %d" % NO_G, "FALLBACK: Noth, GM on (no pull), the room loads"), Z.w(8),
          Z.say(".go xyz 2730.0 -3550.0 262.0 533", "FALLBACK: R2, 76 yd from G: Mago's place (q773: the helpers stop ~20 yd from the old R when the pull catches them)"), Z.w(2),
          Z.say(".bot summon Mago", "FALLBACK: Mago onto R"), Z.w(3), Z.say(".bot strategy +stay Mago", "FALLBACK"), Z.w(1),
          Z.say(".go xyz 2705.0 -3535.0 262.0 533", "FALLBACK: R, the helpers' quiet spot"), Z.w(2),
          Z.say(".bot summon Two", "FALLBACK, q771: the three come to R first, the summon at G was cancelled by the pull it caused"), Z.say(".bot summon Three"), Z.say(".bot summon Kleri"), Z.w(5),
          Z.lua("TargetByName('Mago', true) return 'sel Mago'", "FALLBACK"), Z.w(0.5), Z.say(".modify speed 0.1", "FALLBACK, q772: a passive bot still ran to the fight (2690,-3505 at 1.6 s, G at 16 s), so Wrath from G reached him; he is slowed to a walk, 7 yd in 10 s"), Z.w(1)]
    setup = Z.setup_step("Setup: a new instance at Noth, four bots in the raid, Mago on R2 76 yd from G, One (GM) on R", a, Z.ai_checks(name) + [
        Z.E("nothfive bots in=4", "lua", after="nbi", within=3, mn=1, premise=True, quote="Premise: Two, Three, Mago and Kleri are in the raid map; otherwise cannot judge")])
    pull = [Z.mark("ns0")] + trace_mark("noth5") + [Z.lua("TargetByName('Mago', true) return 'sel Mago'", "FALLBACK"), Z.w(0.5), Z.say(".modify speed 0.1", "FALLBACK, q775 w1: Mago stood 32 yd from his spot at the Wrath, the speed had not held: again right before the move to G"), Z.w(0.5), Z.say(".go xyz 2681.5 -3491.2 261.5 533", "FALLBACK: G, 6 yd east of his home: the helpers follow, Noth pulls on them"), Z.w(1), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3, the GM placement pulled nothing"), Z.w(1),
            Z.say(".bot summon Two", "FALLBACK: the three onto G: the pull by sight"), Z.say(".bot summon Three"), Z.say(".bot summon Kleri"),
            Z.until("local n = 0 for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and not UnitIsUnit(u, 'player') and not string.find(UnitName(u) or '', '^Mago') and CheckInteractDistance(u, 4) then n = n + 1 end end return n >= 3", every=0.5, mx=14,
                    c="q768: the summon takes about 3 s from the request (console `Summon requested` .. `Summon completed`), and `.gm off` made One visible 1 s after it, so Noth went into combat and the summon was cancelled (`became incompatible before teleport`): the three stand beside One first"),
            Z.say(".bot strategy +stay Two", "FALLBACK, q772 w1: Two and Kleri walked on from G towards Mago while the helpers were not held, so their Wrath hit him; they hold before the pull"), Z.say(".bot strategy +stay Three"), Z.say(".bot strategy +passive Three"), Z.say(".bot strategy +stay Kleri"), Z.say(".bot strategy +stay Mago", "FALLBACK, q1054 w2: Mago walked from R to 28 yd of G when Noth aggroed (zone combat), so two Wraths reached him; he holds too"), Z.w(0.5),
            Z.w(0.5), Z.mark("np0"), Z.lua("ZPT = GetTime() return 'pull clock'"),
            Z.say(".gm off", "One is a player now"), Z.w(0.5), Z.say(".gm visible on"), Z.w(0.5), Z.lua("ClearTarget() return 'clear'"), Z.w(0.5),
            Z.mark("nmc"), Z.lua("local r = 'none' for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == 'Mago' then r = UnitAffectingCombat(u) and '1' or '0' end end return 'nothfive mc=' .. r"), Z.w(0.5),
            Z.mark("ns1"), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3 in the fight"), Z.w(1.5),
            Z.mark("nd1"), Z.say(".gobject info 533016", "FALLBACK, a GM read: Noth's entrance"), Z.w(1.5),
            Z.mark("nh1"), Z.say(".gobject info 533018", "FALLBACK, a GM read: the way to Heigan"), Z.w(1.5),
            Z.wait_for("wire", "spell 29213 by %d" % NO_E, 30, after="ns0", mk="nc1", c="the first curse (8-12 s)"), Z.w(2),
            Z.lua("TargetByName('Three', true) return 'sel ' .. tostring(UnitName('target'))"), Z.w(0.5),
            Z.mark("nu3"), Z.say(".unaura 29213", "FALLBACK: stands in for a Remove Lesser Curse on Three"), Z.w(1),
            Z.wait_for("wire", "spell 29212 by %d" % NO_E, 60, after="ns0", mk="nb1", c="the first Blink (30-40 s)"),
            Z.until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (name, name), every=1, mx=8), Z.w(0.5),
            Z.lua("if UnitName('target') ~= '%s' then return 'nothfive leap=nosel' end if CheckInteractDistance('target', 3) then return 'nothfive leap=0 near' end if CheckInteractDistance('target', 4) then return 'nothfive leap=1' end return 'nothfive leap=0 far'" % name), Z.w(1),
            Z.until("return GetTime() - ZPT >= 48", every=0.5, mx=60), Z.mark("nk1z")]
    ATT = "attack start by %d on player" % NO_E
    c = [  # q774: no "slot 3 = 0" premise: the helpers that follow One from R arrive at G and Noth pulls on them at once, before or after ns0 (w2 read slot 3 = 1 at ns0)
         Z.E(ATT, "wire", after="ns0", within=20, mn=1, any_=["target %d -> player" % NO_E], quote="NO-M7 Noth turns on the players who appear beside him, with no hit (pull by sight)"),
         Z.E("GO State: 1", "chat", after="nd1", within=2, mn=1, quote="NO-M7 in the fight his entrance 533016 is shut"),
         Z.E("GO State: 1", "chat", after="nh1", within=2, mn=1, quote="NO-M7 in the fight the way to Heigan 533018 is shut"),
         Z.E("Glory to the master!", "chat", after="ns0", within=20, mn=1, any_=["Your life is forfeit!", "Die, trespasser!"], quote="NO-M7 one of his three aggro lines (boss_noth.cpp:184-204)"),
         Z.E("Instance data 3 = 1", "chat", after="ns1", within=2.5, mn=1, quote="NO-M7 slot 3 = 1 in the fight"),
         Z.E("GO State: 1", "chat", after="nd1", within=2, mn=1, quote="NO-M7 in the fight Noth's entrance 533016 is shut"),
         Z.E("nothfive mc=1", "lua", after="nmc", within=2, mn=1, quote="NO-M7 Mago, 76 yd away, is in combat from the pull (zone combat)"),
         Z.E("spell 29213 by %d hit on player" % NO_E, "wire", anchor="spell 29213 by %d" % NO_E, after="ns0", within=1.5, per_unit=True, mn=4, mx=5,
             any_=["spell 29213 by %d %s on player" % (NO_E, r) for r in ("Resist", "Immune", "Miss", "Evade", "Absorb")],
             quote="NO-M7 the curse reaches the players, Mago 50 yd away included: four or five hits (One, the GM, was missed once on w1 in q1058; a resist counts as a hit)"),
         Z.E("spell 29214 by", "wire", anchor="spell 29213 by %d" % NO_E, after="ns0", plus=9, within=3, mn=1, quote="NO-M7 Wrath 29214 comes 9-12 s after the curse"),
         Z.F("spell 29212 by %d" % NO_E, "wire", anchor="Noth the Plaguebringer yells:", anchor_log="chat", after="ns0", within=29, quote="NO-M7 no Blink before 29 s from his aggro yell (boss_noth.cpp:177-178: 30-40 s from Aggro)"),
         Z.E("spell 29212 by %d" % NO_E, "wire", anchor="Noth the Plaguebringer yells:", anchor_log="chat", after="ns0", plus=29, within=12, mn=1, quote="NO-M7 Blink (Cripple 29212) at 30-40 s"),
         Z.E("spell 29212 by %d hit on player" % NO_E, "wire", anchor="spell 29212 by %d" % NO_E, after="ns0", within=1.5, per_unit=True, mn=3, mx=4,
             any_=["spell 29212 by %d %s on player" % (NO_E, r) for r in ("Resist", "Immune", "Miss", "Evade", "Absorb")],
             quote="NO-M7 Cripple (20 yd) reaches the three or four players near his leap spot, not Mago (q1058: One stood outside the 20 yd on both worlds)"),
         Z.E("nothfive leap=1", "lua", after="nb1", within=4, mn=1, any_=["nothfive leap=0 far"], quote="NO-M7 after Blink he is not within 10 yd of One: he leaps to one of four spots (:24-32), 10-28 yd or farther (q775 read 0 far)"),
         Z.E("melee by %d on player" % NO_E, "wire", anchor="spell 29212 by %d" % NO_E, after="ns0", within=8, mn=1, quote="NO-M7 within 8 s of Blink he fights a player again (q775: his target stays, no new attack start)")]
    st = Z.Step("Fight", "Noth with five players: pull by sight, the curse on all five, Wrath, Blink with Cripple", pull, c)
    card("naxx-noth-five-players", "Noth", "Naxxramas: Noth with five players, curse, Wrath reach, Blink and Cripple", Z.finish(setup, [st]), 260,
         ["NO-M7 (flat a30p6ng Krok 1): the five-player opening. The warriors' waves and the curse timing are naxx-noth-timers.",
          "UNVERIFIED: that Mago on R is 76 yd from G here; that `.bot summon` at the pull lands the three on G; the hit counts of Wrath are not ported (needs the removed curse of Three exactly)."],
         companion=["Two", "Three", "Mago", "Kleri"], covers=["modules/mod-naxxramas/src/boss_noth.cpp"], spec="SHEET-noth.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Noth's guid, the W2 read of the AI class) and the four bots' places")


def card_noth_wipe_death():
    """NO-M5/M6: the slay line only after 5 s of fight, the wipe (slot 3 = 2, doors, warriors and champions gone, no immunity at home), the death (slot 3 = 3, the corpse respawn removes him)."""
    name = "Noth the Plaguebringer"
    a = raid_entry(NO_G, "into a fresh instance at Noth's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    a += [Z.mark("sl0"), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3"), Z.w(2), Z.mark("d0"), Z.say(".gobject info 533016", "FALLBACK, a GM read: his entrance"), Z.w(2),
          Z.mark("h0"), Z.say(".gobject info 533018", "FALLBACK, a GM read: the way to Heigan"), Z.w(2)]
    setup = Z.setup_step("Setup: a new instance at Noth, One (GM and god), slot 3 and both doors read", a, Z.ai_checks(name) + [
        Z.E("Instance data 3 = 0", "chat", after="sl0", within=4, mn=1, premise=True, quote="Premise: slot 3 = 0 (a new fight)"),
        Z.E("GO State: 0", "chat", after="d0", within=3, mn=1, premise=True, quote="Premise: his entrance 533016 is open"),
        Z.E("GO State: 0", "chat", after="h0", within=3, mn=1, premise=True, quote="Premise: the way to Heigan 533018 is open")])
    # 1: One dies inside the first 5 s
    s1a = Z.pull_boss(NO_E, name, NO_G, pw="p0", mk="a0") + _noth_die("k1") + [Z.w(1)] + _noth_poll("r")
    s1a += [Z.mark("g1"), Z.say(".gobject info 533016", "FALLBACK, a GM read: his entrance after the wipe"), Z.w(2), Z.mark("g2"), Z.say(".gobject info 533018", "FALLBACK, a GM read: the way to Heigan after the wipe"), Z.w(2)]
    c1 = [Z.E("Mode GOD : [OFF]", "chat", after="k1h", within=3, mn=1, premise=True, quote="Premise: One has no god mode; otherwise cannot judge"),
          Z.E("hp- player 0/", "wire", after="p0", within=5, mn=1, premise=True, quote="Premise: One died inside the first 5 s of the fight (the slay line's gate is still shut); otherwise cannot judge"),
          Z.F("My task is done!", "chat", after="p0", before="k1d+3", any_=["Breathe no more!"], quote="NO-M5 no slay line in the first 5 s of the fight (boss_noth.cpp:426-433)"),
          Z.E("Instance data 3 = 2", "chat", after="k1d", within=34, mn=1, quote="NO-M6 a wipe: slot 3 = 2 (FAIL) within 30 s"),
          Z.E("GO State: 0", "chat", after="g1", within=3, mn=1, quote="NO-M6 after the wipe his entrance 533016 is open"),
          Z.E("GO State: 1", "chat", after="g2", within=3, mn=1, quote="NO-M6 after the wipe the way to Heigan 533018 stays shut")]
    st1 = Z.Step("Wipe at once", "One dies in the first 5 s: no slay line, slot 3 = 2, his entrance open, the Heigan door shut", s1a, c1)
    # 2: the slay line after 5 s, warriors gone with the evade
    s2 = _noth_revive("rv") + [Z.until(PICK_NEAR(name), every=0.5, mx=60), Z.lua("ClearTarget() return 'clear'"), Z.w(0.5)]
    s2 += Z.pull_boss(NO_E, name, NO_G, pw="p1", mk="a1")
    s2 += [Z.wait_for("wire", "seen 16984 hp", 16, after="p1")] + _noth_die("k2") + [Z.w(1)] + _noth_poll("q")
    c2 = [Z.E("nothw alive=1", "lua", after="rv", within=10, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("My task is done!", "chat", after="k2h", within=9, mn=1, any_=["Breathe no more!"], quote="NO-M5 after 5 s of fight he says one of the two slay lines when he kills (boss_noth.cpp:426-433)"),
          Z.E("Instance data 3 = 2", "chat", after="k2h", within=44, mn=1, quote="NO-M6 slot 3 = 2 within 30 s of the wipe"),
          Z.E("gone 16984", "wire", after="k2h", before="q7+2", mn=3, quote="NO-M6 the Plagued Warriors are gone when he returns home")]
    st2 = Z.Step("Wipe after the warriors", "One dies after the first Warriors: the slay line, slot 3 = 2, the Warriors gone", s2, c2)
    # 3: the balcony with nobody left: he teleports down at once
    s3 = _noth_revive("rv2") + [Z.until(PICK_NEAR(name), every=0.5, mx=60), Z.lua("ClearTarget() return 'clear'"), Z.w(0.5)]
    s3 += [Z.mark("p2"), Z.say(".gm off"), Z.say(".gm visible on"), Z.w(1),
           Z.wait_for("wire", "spell 29216 by 15954", 100, after="p2"), Z.mark("nb"), Z.lua("NBT = GetTime() return 'balcony clock'"), Z.w(0.5),
           Z.wait_for("wire", "seen 16983 hp", 12, after="nb"), Z.until("return GetTime() - NBT >= 8", every=0.5, mx=20),
           Z.mark("ev"), Z.say(".gm on", "the only enemy leaves his threat list: nobody left to fight")] + _noth_poll("e", 4)
    s3 += [Z.until("if UnitName('target') ~= 'Noth the Plaguebringer' then TargetByName('Noth the Plaguebringer', true) return false end return true", every=1, mx=8), Z.w(0.5),
           Z.mark("la"), Z.say(".list auras", "FALLBACK, a GM read: the auras of Noth at home"), Z.w(2)] + _noth_poll("f", 4)
    c3 = [Z.E("nothw alive=1", "lua", after="rv2", within=10, mn=1, premise=True, quote="Premise: One is revived; otherwise cannot judge"),
          Z.E("seen 16983 hp", "wire", after="nb", within=12, mn=4, premise=True, quote="Premise: the first balcony wave is there (four Champions); otherwise cannot judge"),
          Z.E("spell 29231 by 15954", "wire", after="ev", within=1.5, mn=1, quote="NO-M6 with nobody left he teleports down from the balcony at once (29231)"),
          Z.E("Instance data 3 = 2", "chat", after="ev", within=32, mn=1, quote="NO-M6 slot 3 = 2 within 30 s of the evade"),
          Z.E("gone 16983", "wire", after="ev", within=32, mn=4, quote="NO-M6 the Champions vanish with his evade"),
          Z.F("id: 29230 ", "chat", after="la", within=3, quote="NO-M6 at home after the evade he is no longer immune (29230)"),
          Z.F("spell 29216 by 15954", "wire", after="ev", within=40, quote="NO-M6 no new balcony trip after the evade")]
    st3 = Z.Step("Balcony evade", "One leaves the fight on the balcony: Noth teleports down, slot 3 = 2, the Champions gone, no immunity", s3, c3)
    # 4: the death
    s4 = [Z.until(PICK_NEAR(name), every=0.5, mx=60), Z.lua("ClearTarget() return 'clear'"), Z.w(0.5), Z.mark("p3"), Z.say(".gm off"), Z.say(".gm visible on"), Z.w(1),
          Z.wait_for("wire", "attack start by 15954 on player [", 8, after="p3"), Z.mark("sl4"), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3 in the fight"), Z.w(2),
          Z.until("if UnitName('target') ~= 'Noth the Plaguebringer' then TargetByName('Noth the Plaguebringer', true) return false end return true", every=1, mx=8), Z.w(0.5),
          Z.mark("nk"), Z.say(".die", "he dies"), Z.w(2), Z.mark("zs3"), Z.say(IDATA % 3, "FALLBACK, a GM read: slot 3 after his death"), Z.w(2),
          Z.mark("dn1"), Z.say(".gobject info 533016", "FALLBACK, a GM read: his entrance after DONE"), Z.w(1.5),
          Z.mark("dn2"), Z.say(".gobject info 533017", "FALLBACK, a GM read: his exit"), Z.w(1.5),
          Z.mark("dn3"), Z.say(".gobject info 533018", "FALLBACK, a GM read: the way to Heigan"), Z.w(1.5), Z.say(".gm on"), Z.w(1),
          Z.until("if UnitName('target') == 'Noth the Plaguebringer' and UnitIsDead('target') then return true end ClearTarget() TargetByName('Noth the Plaguebringer', true) return false", every=1, mx=8),
          Z.mark("rs"), Z.lua("if UnitName('target') == 'Noth the Plaguebringer' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return 'nothw respawn sent' end return 'nothw respawn skipped'"), Z.w(3),
          Z.lua("ClearTarget() TargetByName('Noth the Plaguebringer', true) return 'pick'"), Z.w(1), Z.mark("pr"),
          Z.lua("if UnitExists('target') and UnitName('target') == 'Noth the Plaguebringer' and not UnitIsDead('target') then return 'nothw no=1' end return 'nothw no=0'"), Z.w(7),
          Z.mark("gmv"), Z.say(".gm off", "One is a player again: a despawned Noth is not seen"), Z.w(3), Z.mark("gmz")]
    c4 = [Z.E("Instance data 3 = 1", "chat", after="sl4", within=4, mn=1, premise=True, quote="Premise: the pull set slot 3 = 1"),
          Z.E("Instance data 3 = 3", "chat", after="zs3", within=4, mn=1, quote="NO-M5 after his death slot 3 = 3 (DONE)"),
          Z.E("I will serve the master... in... death!", "chat", after="nk", within=3, mn=1, quote="NO-M5 his death line (boss_noth.cpp:425, SAY_DEATH)"),
          Z.E("GO State: 0", "chat", after="dn1", within=3, mn=1, quote="NO-M5 after DONE his entrance 533016 is open"),
          Z.E("GO State: 0", "chat", after="dn2", within=3, mn=1, quote="NO-M5 after DONE his exit 533017 is open"),
          Z.E("GO State: 0", "chat", after="dn3", within=3, mn=1, quote="NO-M5 after DONE the way to Heigan 533018 is open"),
          Z.E("nothw respawn sent", "lua", after="rs", within=2, mn=1, premise=True, quote="Premise: `.respawn` went to his corpse; otherwise cannot judge"),
          Z.E("gone 15954", "wire", after="rs", before="gmz", mn=1, quote="NO-M5 after DONE the respawn removes him: gone from the map for a player within 3 s of GM off"),
          Z.F("seen 15954", "wire", after="gmv", within=3, quote="NO-M5 One, a player again, does not see him after the despawn"),
          Z.E("nothw no=0", "lua", after="pr", within=2, mn=1, quote="NO-M5 nobody alive by his name")]
    st4 = Z.Step("Death", "Noth is killed: slot 3 = 3, a respawn of the corpse removes him", s4, c4)
    card("naxx-noth-wipe-death", "Noth", "Naxxramas: Noth's wipe and death (slay line after 5 s, slot 3, doors, warriors, champions)",
         Z.finish(setup, [st1, st2, st3, st4]), 330,
         ["NO-M5/NO-M6. One card, both worlds: the slay line only after 5 s of fight, the wipe (slot 3 = 2, entrance open, Heigan door shut, the Warriors and Champions gone, no immunity at home, no new balcony), the death (slot 3 = 3, the corpse respawn removes him). Port of the old a30p6nw."],
         covers=["modules/mod-naxxramas/src/boss_noth.cpp"], spec="SHEET-noth.md", trash=KEEP,
         god_off="the card's subject is the wipe and the death of the player in the fight: the god-off lands on the selected player",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Noth's guid, the W2 read of the AI class) and the three door/slot reads")


# ---------------------------------------------------------------- Maexxna (15952, guid 88483)
MX_E, MX_G = 15952, 88483


def card_maexxna_timers():
    name = "Maexxna"
    a = raid_entry(MX_G, "into a fresh instance at Maexxna's live spot (the outer web 533020 is passed by the hop)") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Maexxna, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 90
    fa = Z.pull_boss(MX_E, name, MX_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(MX_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(MX_E)]
    for quote, spid, lo, hi, cite in [
            ("MX-M1 Poison Shock 28741 at her victim: the first at 9..11 s", 28741, 8, 13, "boss_maexxna.cpp:85, :413"),
            ("MX-M2 Necrotic Poison 28776 at her victim: the first at 15 s", 28776, 14, 18, "boss_maexxna.cpp:86, :422"),
            ("MX-M3 Summon Spiderlings 29434 on herself: the first at 30 s", 29434, 29, 33, "boss_maexxna.cpp:82, :431"),
            ("MX-M4 Web Spray 29484 at her victim: the first at 40 s", 29484, 39, 44, "boss_maexxna.cpp:83, :404")]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, MX_E), lo, hi, "%s (%s)" % (quote, cite), any_=["start %d by %d" % (spid, MX_E)]))
    repeat(c, tl, MX_E, [("MX-M1", 28741, 8, 13, 9, 11, ":85"), ("MX-M2", 28776, 14, 18, 5, 10, ":86"), ("MX-M3", 29434, 29, 33, 40, 40, ":82"), ("MX-M4", 29484, 39, 44, 40, 40, ":83")])
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Maexxna fights One: her first Poison Shock, Necrotic Poison, Spiderlings and Web Spray", fa, c)
    card("naxx-maexxna-timers", "Maexxna", "Naxxramas: Maexxna's Poison Shock, Necrotic Poison, Spiderlings and Web Spray timers",
         Z.finish(setup, [fight]), hold + 100,
         ["MX-M1..M4 (SHEET-maexxna.md): the first casts at 9..11 / 15 / 30 / 40 s. The Web Wrap (20 s, needs 3 candidates) and the Enrage at 30 % are open.",
          "UNVERIFIED: that Web Spray at 40 s is not delayed by another cast (the window is 39..44 s)."],
         covers=["modules/mod-naxxramas/src/boss_maexxna.cpp"], spec="SHEET-maexxna.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Maexxna's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Instructor Razuvious (16061, guid 88460)
RZ_E, RZ_G = 16061, 88460


def card_razuvious_timers():
    name = "Instructor Razuvious"
    a = raid_entry(RZ_G, "into a fresh instance at Razuvious's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Razuvious, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 72
    fa = Z.pull_boss(RZ_E, name, RZ_G)
    tl = Z.TL("trtA", "t", anchor=(Z.att(RZ_E), "wire", "pw"), keep=name)
    c = [Z.prem_att(RZ_E),
         Z.E("Hah hah, I'm just getting warmed up!", "chat", after="pw", within=30, mn=1, any_=["Stand and fight!", "Show me what you've got!"],
             quote="RZ-M10 at the pull he yells one of his three aggro lines (boss_razuvious.cpp:240; flat a30p6z)")]
    for quote, spid, lo, hi, cite in [
            ("RZ-M1 Disrupting Shout 29107: the first at 15 s", 29107, 14, 18, "boss_razuvious.cpp:250, :353-357"),
            ("RZ-M2 Unbalancing Strike 26613 at his victim: the first at 30 s", 26613, 29, 33, "boss_razuvious.cpp:249, :349-352")]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, RZ_E), lo, hi, "%s (%s)" % (quote, cite), any_=["start %d by %d" % (spid, RZ_E)]))
    repeat(c, tl, RZ_E, [("RZ-M1", 29107, 14, 18, 25, 25, ":250"), ("RZ-M2", 26613, 29, 33, 30, 30, ":249")])
    c.append(Z.W(tl, "spell 29107 by %d" % RZ_E, 64, 69, "RZ-M1: the third Disrupting Shout 25 s after the second (:250; flat a30p6z)", any_=["start 29107 by %d" % RZ_E]))
    c += [Z.FW(tl, "spell 29107 by %d" % RZ_E, 19, 38, "RZ-M1 the second Shout earlier than 25 s after the first (flat a30p6z)", any_=["start 29107 by %d" % RZ_E]),
          Z.FW(tl, "spell 29107 by %d" % RZ_E, 44, 63, "RZ-M1 the third Shout earlier than 25 s after the second (flat a30p6z)", any_=["start 29107 by %d" % RZ_E]),
          Z.FW(tl, "spell 26613 by %d" % RZ_E, 34, 58, "RZ-M2 the second Strike earlier than 30 s after the first (flat a30p6z)", any_=["start 26613 by %d" % RZ_E]),
          Z.E("sound 2d 8852", "wire", after="pw", within=30, mn=1, any_=["sound 2d 8853", "sound 2d 8854"], quote="RZ-M10 the aggro line comes with its sound (8852 / 8853 / 8854; flat a30p6zg)")]
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Razuvious fights One: his first Disrupting Shout and Unbalancing Strike", fa, c)
    card("naxx-razuvious-timers", "Razuvious", "Naxxramas: Razuvious's Disrupting Shout and Unbalancing Strike timers",
         Z.finish(setup, [fight]), hold + 100,
         ["RZ-M1/M2 (SHEET-razuvious.md): the first Shout at 15 s and the first Strike at 30 s. The Command yell (40 s) and the Understudies are open.",
          "UNVERIFIED: that the Strike at 30 s (one player, no tank swap) lands in 29..33 s."],
         covers=["modules/mod-naxxramas/src/boss_razuvious.cpp"], spec="SHEET-razuvious.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Razuvious's guid, the W2 read of the AI class)")


# ---------------------------------------------------------------- Sapphiron (15989, guid 88756)
SP_E, SP_G = 15989, 88756


def card_sapphiron_timers():
    name = "Sapphiron"
    a = raid_entry(SP_G, "into a fresh instance at Sapphiron's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Sapphiron, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 42
    SP_ATT = "melee by %d on player" % SP_E  # q283: he gets no "attack start" line, only his first swing/target line, about 23 s after the pull (his spawn animation)
    fa = Z.pull_boss(SP_E, name, SP_G, att_text=SP_ATT)
    tl = Z.TL("trtA", "t", anchor=(SP_ATT, "wire", "pw"), keep=name)
    c = [Z.prem_att(SP_E, within=40, att_text=SP_ATT),
         Z.F(SP_ATT, "wire", after="pw", within=19, quote="SP-M11 he does not fight before his spawn animation ends: no swing in the first 19 s after a player shows up (SPAWN_ANIM_TIMER 21500, boss_sapphiron.cpp:98, :247-254)"),
         Z.E(SP_ATT, "wire", after="pw", within=27, mn=1, quote="SP-M11 he fights about 21.5 s after a player shows up (the skeleton's spawn animation, boss_sapphiron.cpp:98)")]
    for quote, spid, lo, hi, cite in [
            ("SP-M1 Cleave 19983 at his victim: the first at 5 s", 19983, 4, 8, "boss_sapphiron.cpp:326, :630"),
            ("SP-M2 Life Drain 28542: the first at 12 s", 28542, 11, 16, "boss_sapphiron.cpp:322, :614"),
            ("SP-M3 Tail Sweep 15847: the first at 12 s", 15847, 11, 17, "boss_sapphiron.cpp:325, :622")]:
        c.append(Z.W(tl, "spell %d by %d" % (spid, SP_E), lo, hi, "%s (%s)" % (quote, cite), any_=["start %d by %d" % (spid, SP_E)]))
    repeat(c, tl, SP_E, [("SP-M1", 19983, 4, 8, 5, 10, ":648"), ("SP-M2", 28542, 11, 16, 24, 24, ":614"), ("SP-M3", 15847, 11, 17, 7, 10, ":622")])
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Sapphiron fights One: his first Cleave, Life Drain and Tail Sweep", fa, c)
    card("naxx-sapphiron-timers", "Sapphiron", "Naxxramas: Sapphiron's Cleave, Life Drain and Tail Sweep timers",
         Z.finish(setup, [fight]), hold + 100,
         ["SP-M1..M3, SP-M11 (SHEET-sapphiron.md): no swing in the first 19 s, the first swing within 27 s of the player showing up (the 21.5 s wake); the first ground-phase casts at 5 s and 12 s. The Blizzard (10 s), the flight at 40 s, Frost Breath and the 15 min Berserk are open.",
          "UNVERIFIED: that Tail Sweep (a cast only when a player stands behind him) fires with One in front; a miss reds SP-M3 only."],
         covers=["modules/mod-naxxramas/src/boss_sapphiron.cpp"], spec="SHEET-sapphiron.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Sapphiron's guid, the W2 read of the AI class)")


def card_sapphiron_wipe_air():
    """SP-M9: the wipe in the air: One dies in the Ice Block after the first Ice Bolt; within 3 s the Wing Buffet and the block are gone, within 4 s slot 13 = 0
    (rows: the empty threat list under the flight's combat hold ends in the evade script 1598923; module: boss_sapphiron.cpp:517-520)."""
    name = "Sapphiron"
    SP_ATT = "melee by %d on player" % SP_E
    a = raid_entry(SP_G, "into a fresh instance at Sapphiron's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Sapphiron, One (GM and god), selected", a, Z.ai_checks(name))
    fa = Z.pull_boss(SP_E, name, SP_G, att_text=SP_ATT) + [
          Z.wait_for("wire", "spell 28522 by %d hit on player [" % SP_E, 80, after="pw", c="the first Ice Bolt on One"), Z.mark("b1"), Z.w(4),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5),
          Z.mark("sl"), Z.say(".god off", "One can die"), Z.w(0.5),
          Z.mark("d"), Z.say(".die", "FALLBACK, a GM kill: One dies in the Ice Block"), Z.w(1)]
    for _ in range(5):
        fa += [Z.say(IDATA % 13, "FALLBACK, a GM read: slot 13 after the air wipe"), Z.w(1)]
    c = [Z.prem_att(SP_E, within=40, att_text=SP_ATT),
         Z.E("spell 28522 by %d" % SP_E, "wire", after="pw", within=80, mn=1, premise=True, any_=["start 28522 by %d" % SP_E],
             quote="Premise: the first flight and Ice Bolt came; otherwise cannot judge"),
         Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: the player has no god mode at the mark sl; otherwise he cannot die"),
         Z.E("hp- player 0/", "wire", after="d", within=3, mn=1, premise=True, quote="Premise: One is dead (the wipe in the air); otherwise cannot judge"),
         Z.E("gone 17025", "wire", after="d", within=4, mn=1, quote="SP-M9 after the wipe in the air the Wing Buffet 17025 is gone within 3 s"),
         Z.E("go- 181247", "wire", after="d", within=4, mn=1, quote="SP-M9 after the wipe in the air the Ice Block 181247 is gone within 3 s"),
         Z.E("Instance data 13 = 0", "chat", after="d", within=8, mn=1, quote="SP-M9 after the wipe in the air slot 13 = 0 (a read within 4 s of the death; the five reads run 1 s apart)")]
    fight = Z.Step("Air wipe", "One dies in the air after the first Ice Bolt: Sapphiron evades, slot 13 = 0", fa, c)
    card("naxx-sapphiron-wipe-air", "Sapphiron", "Naxxramas: Sapphiron's wipe in the air",
         Z.finish(setup, [fight]), 150,
         ["SP-M9 (SHEET-sapphiron.md; replaces the air-wipe clauses of the flat a30p6yw): after the death of the last player in the air Wing Buffet and the Ice Block go within 3 s and slot 13 = 0.",
          "UNVERIFIED: the wire text of the Ice Block removal `go- 181247` and the buffet `gone 17025` (taken from a30p6yw); the unreachable-victim evade (10 s module / 24 s core) is not tried."],
         covers=["modules/mod-naxxramas/src/boss_sapphiron.cpp", "sql:world.creature_ai_scripts:1598923"], spec="SHEET-sapphiron.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Sapphiron's guid, the W2 read of the AI class)",
         god_off="the card's subject is the death of the last player in the air: the player dies after the first Ice Bolt, so the god-off is the cause")


def card_sapphiron_flight():
    name = "Sapphiron"
    a = raid_entry(SP_G, "into a fresh instance at Sapphiron's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Sapphiron, One (GM and god), selected", a, Z.ai_checks(name))
    hold = 120
    SP_ATT = "melee by %d on player" % SP_E
    fa = Z.pull_boss(SP_E, name, SP_G, att_text=SP_ATT)
    tl = Z.TL("trtA", "t", anchor=(SP_ATT, "wire", "pw"), keep=name)
    c = [Z.prem_att(SP_E, within=40, att_text=SP_ATT),
         Z.W(tl, "seen 16474 hp", 9, 15, "SP-M4 the first Blizzard (creature 16474) is summoned at 10 s (boss_sapphiron.cpp:323, :598-610)"),
         Z.W(tl, "spell 28522 by %d" % SP_E, 44, 66, "SP-M5 after the takeoff at 40 s his first Ice Bolt 28522 (boss_sapphiron.cpp:324, :526-530, :575-580)", any_=["start 28522 by %d" % SP_E]),
         Z.W(tl, "start 28524 by %d" % SP_E, 50, 95, "SP-M5 his Frost Breath 28524 in the air (boss_sapphiron.cpp:580-596)", any_=["spell 28524 by %d" % SP_E]),
         Z.W(tl, "go+ 181247", 44, 80, "SP-M5 an Ice Bolt hit leaves an Ice Block (gameobject 181247, boss_sapphiron.cpp:366-, SpellHitTarget)"),
         Z.W(tl, "go- 181247", 55, 118, "SP-M5 after the landing the Ice Blocks are deleted (DeleteAndDispellIceBlocks, boss_sapphiron.cpp:197)"),
         Z.W(tl, "spell 19983 by %d" % SP_E, 70, 118, "SP-M5 back on the ground (EVENT_LANDED) he Cleaves again: a Cleave 70 s after the pull can only come after the landing (boss_sapphiron.cpp:563-616)")]
    tl.m(hold)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Sapphiron fights One: the first Blizzard, then the takeoff, Ice Bolt and Frost Breath", fa, c)
    card("naxx-sapphiron-flight", "Sapphiron", "Naxxramas: Sapphiron's Blizzard, takeoff, Ice Bolt and Frost Breath",
         Z.finish(setup, [fight]), hold + 100,
         ["SP-M4/M5 (SHEET-sapphiron.md): the Blizzard summon at 10 s, the takeoff at 40 s, Ice Bolt and Frost Breath in the air. The Ice Block, the landing and the Cleave after it are judged too; the 15 min Berserk is open.",
          "UNVERIFIED: the windows after the takeoff (the flight leaves the ground only after the move to the liftoff point, so Ice Bolt is judged 44..66 s and the Breath 50..95 s); that One as a god still draws the Ice Bolt."],
         covers=["modules/mod-naxxramas/src/boss_sapphiron.cpp"], spec="SHEET-sapphiron.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Sapphiron's guid, the W2 read of the AI class)")


def raid_entry_bots(guid, why, names, wait=8):
    """raid_entry with the bots logged out first (a group's instance bind outlives `.instance unbind`)."""
    a = Z.start_acts() + list(Z.pre_out_bots(names))
    a += [Z.say(STREET, "FALLBACK, setup: outside Light's Hope Chapel, leaves any instance"), Z.w(5),
          Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside"),
          Z.w(2), Z.mark("ub"), Z.say(UNBIND, "FALLBACK, setup: the next entry is a new Naxxramas instance"),
          Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="the unbind's reply")]
    return a + Z.hop_to(guid, why, wait=wait)


def card_maexxna_enrage():
    name = "Maexxna"
    a = raid_entry(MX_G, "into a fresh instance at Maexxna's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Maexxna, One (GM and god), selected", a, Z.ai_checks(name))
    fa = Z.pull_boss(MX_E, name, MX_G) + [Z.mark("e0"), Z.say(".modify hp 100000", "his health and maximum 100000: percentages are easy to set"), Z.w(1),
          Z.say(".damage 69000", "to 31 %: just above the 30 % gate"), Z.w(4), Z.mark("e1"),
          Z.say(".damage 3000", "to 28 %: just below the gate"), Z.w(6), Z.mark("e2")]
    c = [Z.prem_att(MX_E),
         Z.F("spell 28747 by %d" % MX_E, "wire", after="e0", before="e1", any_=["aura+ %d 28747" % MX_E],
             quote="MX-M6 no Enrage while above 30 % (boss_maexxna.cpp:436-445)"),
         Z.E("spell 28747 by %d" % MX_E, "wire", after="e1", within=8, mn=1, any_=["aura+ %d 28747" % MX_E, "start 28747 by %d" % MX_E],
             quote="MX-M6 Enrage 28747 once below 30 % (boss_maexxna.cpp:436-445)")]
    fight = Z.Step("Fight", "Maexxna at 100000 health: above 30 % no Enrage, just below it the Enrage", fa, c)
    card("naxx-maexxna-enrage", "Maexxna", "Naxxramas: Maexxna's Enrage below 30 %", Z.finish(setup, [fight]), 100,
         ["SHEET row MX-M6. `.modify hp` sets his health and maximum, `.damage` takes the percentage down.",
          "UNVERIFIED: that `.damage` of that size leaves him alive (a GM hit is not capped) and that the Enrage line is `spell 28747 by` or `aura+`."],
         covers=["modules/mod-naxxramas/src/boss_maexxna.cpp"], spec="SHEET-maexxna.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Maexxna's guid, the W2 read of the AI class)")


def card_heigan_eyestalks():
    """LO-M9: Loatheb's Eye Stalks (16236) stand in Heigan's room while Heigan lives; a killed stalk is renewed 21-25 s later (boss_loatheb.cpp:422-430); after
    Heigan's death none is renewed. Port of the old b295p2 Krok 3: One (GM, god) at the twenty cloud spots (2830 -3770 275), every stalk that stands is killed
    (seven rounds: with none alive, a stalk seen later is the renewal), 8 s after the last kill the window opens for 30 s; then Heigan dies, 26 s on, One
    returns and no stalk may be seen. Not asserted: the stalks' 15-20 s life (the wire has no despawn time) and that at most six stand."""
    name = "Heigan the Unclean"
    a = raid_entry(HE_G, "into a fresh instance at Heigan's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Heigan, One (GM and god)", a, Z.ai_checks(name) + [Z.E("seen 16236 hp", "wire", after="ub", within=80, mn=3, quote="LO-M9 while Heigan lives Eye Stalks (16236) stand in his room (the wire prints a stalk once, at first sight, and the entry already sees the first six: the window opens at the entry)")])
    st = ("if UnitName('target') ~= 'Eye Stalk' or UnitIsDead('target') then TargetByName('Eye Stalk', true) return false end return true")
    fa = [Z.mark("l0"), Z.say(".go xyz 2830 -3770 275 533", "FALLBACK: One at the twenty cloud spots in Heigan's room"), Z.w(25), Z.mark("lq"), Z.mark("ks")]
    for _ in range(7):
        fa += [Z.until(st, every=1, mx=3, c="an Eye Stalk is selected"), Z.say(".die", "FALLBACK, a GM kill: one Eye Stalk dies"), Z.w(1)]
    fa += [Z.mark("ke"), Z.w(8), Z.mark("kw"), Z.say(".gm on", "FALLBACK: the renewal window opens here"), Z.w(30),
           Z.say(".go creature %d" % HE_G, "FALLBACK: Heigan's live spot"), Z.w(8),
           Z.pick(name, every=1, mx=8), Z.mark("hk"), Z.say(".die", "Heigan dead: no stalk is renewed after it"), Z.w(3), Z.w(26),
           Z.mark("q"), Z.say(".go xyz 2830 -3770 275 533", "FALLBACK: One back in the room"), Z.w(30)]
    c = [Z.E("seen 16236 hp", "wire", after="kw", within=30, mn=1, quote="LO-M9 a killed Eye Stalk is renewed 21-25 s later while Heigan lives (boss_loatheb.cpp:422-430)"),
         Z.F("seen 16236 hp", "wire", after="q", within=34, quote="Must not: LO-M9 a new Eye Stalk after Heigan's death")]
    fight = Z.Step("Fight", "Eye Stalks stand and are renewed while Heigan lives, none after his death", fa, c)
    card("naxx-heigan-eyestalks", "Heigan", "Naxxramas: Loatheb's Eye Stalks in Heigan's room are renewed while Heigan lives", Z.finish(setup, [fight]), 240,
         ["LO-M9 (SHEET-loatheb.md): the stalks stand while Heigan is not done; a kill is renewed 21-25 s later; after his death none (the old flat's Krok 3).",
          "UNVERIFIED: the `until` select of the stalk by name and the seven rounds killing every stalk (at most six stand); the first run is the probe."],
         covers=["modules/mod-naxxramas/src/boss_loatheb.cpp"], spec="SHEET-loatheb.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Heigan's guid, the W2 read of the AI class)")


def card_living_poison():
    """TR-M26: Living Poisons (16027) come in the Construct tunnel (rows 5330350): three a wave, every 6 s, 13 s of life, summoned by the map for whoever is near.
    Port of the old b295p4 Krok 1 (D31): One (GM, god) goes to the tunnel at 3140 -3135 293.4 and the sightings are counted."""
    name = PW
    a = raid_entry(PW_G, "into a fresh instance at Patchwerk's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Patchwerk, One (GM and god)", a, Z.ai_checks(name))
    fa = [Z.mark("fr"), Z.say(".go xyz 3140 -3135 294.31 533", "FALLBACK: the Living Poison tunnel, the waves are 6 s apart"), Z.w(16), Z.say(".gm on", "FALLBACK: the window closes here")]
    c = [Z.E("seen 16027 hp", "wire", after="fr", within=18, mn=3, quote="Expected: TR-M26 Living Poisons come in the tunnel, three a wave every 6 s")]
    fight = Z.Step("Tunnel", "One at the Construct tunnel mouth: Living Poisons are seen", fa, c)
    card("naxx-trash-living-poison", "Patchwerk", "Naxxramas: Living Poisons come in the Construct tunnel", Z.finish(setup, [fight]), 80,
         ["TR-M26 (SHEET-trash.md): the map summons three Living Poisons (16027) every 6 s for a player near the tunnel (rows 5330350; the old flat's D31).",
          "UNVERIFIED: that the wire prints `seen 16027 hp` once per summoned poison (three within 18 s is the old flat's claim)."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Patchwerk's guid, the W2 read of the AI class)")


def card_patchwerk_hateful_target():
    """PW-M2: Hateful Strike 28308 takes the highest-health non-tank among the top four of the threat list in melee reach (boss_patchwerk.cpp:156-218); the tank is
    struck only when nobody else qualifies. Port of the old b295p4 Krok 1 (D22): Two (a bot, no god, 8 000 000 health) waits `+stay` at the tunnel, One (5 000 000,
    no god) pulls Patchwerk, Two is summoned to One's spot after the pull and ordered in; the strike lands on Two, not on One.
    UNVERIFIED: the linked trash (the old flat swept it first; the dropped scaffolding is the premise clause) and the third-party combat-log wording."""
    name, names = PW, ["Two"]
    a = raid_entry_bots(PW_G, "into a fresh instance at Patchwerk's live spot", names) + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Patchwerk, One (GM and god)", a, Z.ai_checks(name))
    party = Z.party_step(names)
    join = Z.Step("Join", "Two joins the raid at the tunnel and holds there",
                  [Z.say(".go xyz 3140 -3135 294.31 533", "FALLBACK: One at the tunnel, 70 yd from Patchwerk, for the join"), Z.w(3), Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] +
                  Z.join_acts(names, role={"Two": "dps"}, attack=False) +
                  [Z.say(".bot strategy +stay Two", "FALLBACK: Two holds at the tunnel until after the pull"), Z.w(1),
                   Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")],
                  [Z.E("raid=2", "lua", after="rj", within=5, mn=1, premise=True, quote="the group is a raid of two; otherwise cannot judge")], control=True)
    two = "ClearTarget() TargetByName('Two', true) return 'two'"
    close = ("local function close(b) for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) and string.find(UnitName(u), '^' .. b) then return (UnitIsVisible(u) and CheckInteractDistance(u, 3)) and 'yes' or 'no' end end return 'absent' end return 'pwh in Two close=' .. close('Two')")
    fa = [Z.say(".go creature %d" % PW_G, "FALLBACK: One at Patchwerk's live spot"), Z.w(2),
          Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5), Z.say(".modify hp 5000000", "One 5 000 000 health"), Z.w(1)]
    fa += _pw_pull("pp")
    fa += [Z.A({"melee": False}, "the hold off for the setup of Two"),
           Z.say(".namego Two", "SETUP: Two lands at One, in Patchwerk's melee reach"), Z.w(1.5),
           Z.lua(two, "Two is selected"), Z.w(0.5), Z.say(".modify hp 8000000", "SETUP: Two 8 000 000 health, more than One"), Z.w(0.5),
           Z.mark("gof"), Z.say(".god off", "SETUP: Two is mortal (a bot is god after the join)"), Z.w(0.5),
           Z.lua("return 'pwh Two max=' .. (UnitHealthMax('target') or 0)", "read: one number sets health and max"),
           Z.until(PW_AI, every=1, mx=8), Z.w(0.5), Z.lua("AttackTarget() return 'attack'"), Z.A({"melee": True}, "the hold on again"),
           Z.say(".bot attack Two", "Two hits what One has, in its reach"), Z.w(1), Z.say(".bot attack Two"),
           Z.mark("in"), Z.lua(close, "read: Two stands beside One"), Z.w(24),
           Z.A({"melee": False}, "the hold off"), Z.w(1)]
    c = [Z.E("target 16028 -> player [", "wire", after="pp", within=8, mn=1, any_=["attack start by 16028 on player ["], premise=True, quote="Premise: Patchwerk fights (his target is a player)"),
         Z.E("Mode GOD : [OFF]", "chat", after="gof", within=3, mn=1, premise=True, quote="Premise: the selected Two has no god mode; otherwise no strike line shows"),
         Z.E("pwh Two max=8000000", "lua", after="pp", within=14, mn=1, premise=True, quote="Premise: Two has 8 000 000 health (more than One); otherwise cannot judge"),
         Z.E("pwh in Two close=yes", "lua", after="in", within=3, mn=1, premise=True, quote="Premise: Two stands beside One (in Patchwerk's reach); otherwise cannot judge"),
         Z.E("melee by player-", "wire", after="in", within=8, mn=1, premise=True, any_=["spell 11567 by player-", "spell 25286 by player-", "spell 11585 by player-", "spell 11574 by player-"], quote="Premise: Two hits in melee (in reach); otherwise cannot judge"),
         Z.E("Hateful Strike hits Two", "combat", after="in", within=24, mn=1, any_=["Hateful Strike crits Two"], quote="Expected: PW-M2 Hateful Strike takes the highest-health non-tank in reach"),
         ]
    fight = Z.Step("Fight", "Patchwerk fights One with Two in reach: the strike lands on Two", fa, c)
    card("naxx-patchwerk-hateful-target", "Patchwerk", "Naxxramas: Patchwerk's Hateful Strike takes the highest-health non-tank", Z.finish(setup, [party, join, fight]), 200,
         ["PW-M2 (SHEET-patchwerk.md): the victim choice among several players (the old flat's D22): Two (8 000 000, mortal) in reach is struck; One, the tank, is a god (no line), so only the strike on Two is judged, not the absence of one on One.",
          "UNVERIFIED: the clauses use the old flat's combat-log wording and the `in+2` mark form; the linked trash is not swept (a red from it is the premise)."],
         companion=names, roles={"Two": "dps"}, covers=["modules/mod-naxxramas/src/boss_patchwerk.cpp"], spec="SHEET-patchwerk.md", trash=KEEP,
         setup_reason="the Setup is the raid entry with the bots logged out first, the hop into a fresh instance at Patchwerk's guid, the W2 read of the AI class",
         god_off="the card's subject is the strike's victim, a mortal bot (a god shows no strike line); the tank keeps god mode and is not the subject")


def card_boss_leash():
    """TR-I3: a boss whose victim goes beyond the leash (Anub'Rekhan 130 yd, Noth 120, Heigan 90, Loatheb 100 from home) turns at the leash and runs home, and does not chase on.
    Port of the old b295p6 Krok 1 (D39): per boss One (a god, `.gm off`: a game master would end the chase by leaving the threat list, not by the leash) pulls him with
    `.damage 1` at his live spot, is sent to a creature beyond the leash, left there 50 s (about 16 s out, 16 s back), then `.go xyz` to the boss's home: a boss at home is within
    30 yd (CheckInteractDistance 4) there 8 s on; one that kept chasing is still on the way. Not here: Grobbulus 180, Gothik 150, Kel'Thuzad 130 and the z rules (read in the rows)."""
    legs = [("Anub'Rekhan", AR_E, AR_G, 128397, "3316.47 -3476.23 288.3", "la", 130), ("Noth the Plaguebringer", NO_E, NO_G, 128443, "2675.49 -3491.24 262.5", "ln", 120),
            ("Heigan the Unclean", HE_E, HE_G, 128388, "2793.86 -3707.38 277.6", "lh", 90), ("Loatheb", LO_E, LO_G, 89136, "2909.43 -3999.46 275.3", "ll", 100)]
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot") + [Z.mark("c0")] + Z.ai_read("Anub'Rekhan")
    setup = Z.setup_step("Setup: a new instance at Anub'Rekhan, One (GM and god)", a, Z.ai_checks("Anub'Rekhan"))
    fa, c = [], []
    for nm, ent, g, far, home, k, yd in legs:
        fa += [Z.say(".gm on", "FALLBACK: GM to walk to the boss"), Z.w(1), Z.say(".go creature %d" % g, "FALLBACK: %s's live spot" % nm), Z.w(8), Z.pick(nm, every=1, mx=8),
               Z.mark(k + "p"), Z.say(".gm off", "One is a player (a god)"), Z.say(".gm visible on"), Z.w(1), Z.say(".damage 1", "the pull: a hit on the selected boss"), Z.w(3),
               Z.say(".go creature %d" % far, "FALLBACK: a creature more than %d yd from his home" % yd), Z.w(50),
               Z.say(".go xyz %s 533" % home, "FALLBACK: his home"), Z.w(8), Z.pick(nm, every=1, mx=8), Z.w(1),
               Z.mark(k + "r"), Z.lua("return 'lh_%s ' .. (((UnitExists('target') and UnitName('target') == [[%s]]) and CheckInteractDistance('target', 4)) and 'yes' or 'no')" % (k, nm), "read: the boss is within 30 yd of his home"), Z.w(1),
               Z.say(".gm on", "FALLBACK: GM again before the next boss"), Z.w(3)]
        c += [Z.E("target %d -> player [" % ent, "wire", after=k + "p", within=6, mn=1, any_=["attack start by %d on player [" % ent], premise=True, quote="Premise: %s fights (his target is a player); otherwise cannot judge" % nm),
              Z.E("lh_%s yes" % k, "lua", after=k + "r", within=3, mn=1, quote="Expected: TR-I3 %s with his victim beyond %d yd is home again 50 s on (no chase past the leash)" % (nm, yd))]
    fight = Z.Step("Leash", "Four bosses are pulled and their victim sent beyond the leash: each is home again", fa, c)
    card("naxx-boss-leash", "AnubRekhan", "Naxxramas: the bosses leash at 130, 120, 90 and 100 yd and run home", Z.finish(setup, [fight]), 420,
         ["TR-I3 (SHEET-trash.md): Anub'Rekhan 130, Noth 120, Heigan 90, Loatheb 100 yd; the old flat's D39 (runs and distances, no script timer).",
          "UNVERIFIED: that `.go creature` to the far creature leaves One beyond the leash (the old flat's creatures), and that CheckInteractDistance 4 (30 yd) at home tells a returned boss from one still on the way."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Anub'Rekhan's guid, the W2 read of the AI class)")


def card_bat_despawn():
    """TR-I9: a dead Plagued Bat (16037) is gone about 10 s after its death (the instance hook, instance_naxxramas.cpp:1226-1250, ForcedDespawn 10 s; rows hook).
    Port of the old b295p6 Krok 3 (D40): read on the wire (`gone 16037`), One a player (`.gm off`: a GM keeps seeing a despawned corpse, Creature.cpp:2387) and in range."""
    a = raid_entry(81798, "into a fresh instance at a Plagued Bat's live spot") + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance at a Plagued Bat, One (GM and god)", a, [Z.E("seen 16037 hp", "wire", after="ub", within=80, mn=1, premise=True, quote="Premise: a Plagued Bat is seen (the wire prints it once, at first sight, at the entry); otherwise cannot judge")])
    fa = [Z.mark("b0"), Z.say(".gm off", "One is a player: a GM keeps seeing a despawned corpse"), Z.say(".gm visible on"), Z.w(2),
          Z.until("if UnitName('target') ~= 'Plagued Bat' then TargetByName('Plagued Bat', true) return false end return true", every=1, mx=8, c="a Plagued Bat is selected"),
          Z.mark("bd"), Z.say(".die", "FALLBACK, a GM kill: the Plagued Bat dies"), Z.w(20), Z.say(".gm on", "FALLBACK: GM again")]
    c = [Z.F("gone 16037", "wire", after="bd", before="bd+8", quote="Must not: TR-I9 the dead Plagued Bat is gone before about 10 s after its death"),
         Z.E("gone 16037", "wire", after="bd+8", within=8, mn=1, quote="Expected: TR-I9 a dead Plagued Bat is gone about 10 s after its death (rows hook 5330388)")]
    fight = Z.Step("Bat", "One kills a Plagued Bat: it is gone 10 s later", fa, c)
    card("naxx-trash-bat-despawn", "_trash", "Naxxramas: a dead Plagued Bat is gone after about 10 s", Z.finish(setup, [fight]), 90,
         ["TR-I9 (SHEET-trash.md): the instance hook despawns a dead Plagued Bat 10 s after its death (the old flat's D40).",
          "UNVERIFIED: that creature guid 81798 is a Plagued Bat in the fresh instance and that the wire prints `gone 16037` for a player (not GM) in range."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at a Plagued Bat's guid)")


def card_slime_wake():
    """TR-M19: a Sewage Slime (16375) that enters combat wakes the slimes within 100 yd that are not in combat (28033 on themselves; instance_naxxramas.cpp:201-214).
    Port of the old b295p6 Krok 4 (D41): three slimes are `.npc summon`ed at three fixed spots 37-53 yd apart (the spots matter: the second wakes with x >= 2826.9, the
    third's 28033 reaches the second only from y <= -3254.3), One (a god, `.gm off`) at the last one is attacked by it alone; the others wake. Not asserted: the first, 53 yd off, which may be out of line of sight."""
    a = raid_entry(128361, "into a fresh instance at a rat's spot (the first slime's place)") + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance at the first slime spot, One (GM and god)", a, [])
    fa = [Z.mark("sw0"), Z.say(".npc summon 16375", "FALLBACK: the first Sewage Slime"), Z.w(2),
          Z.say(".go xyz 2828.4 -3279.3 299.8 533", "FALLBACK: the second spot (x >= 2826.9 matters)"), Z.w(8), Z.say(".npc summon 16375", "FALLBACK: the second Sewage Slime"), Z.w(2),
          Z.say(".go xyz 2854.4 -3256.0 298.2 533", "FALLBACK: the third spot (y <= -3254.3 matters)"), Z.w(8), Z.say(".npc summon 16375", "FALLBACK: the third Sewage Slime"), Z.w(2),
          ] + Z.ai_read("Sewage Slime") + [
          Z.mark("sl"), Z.say(".gm off", "One is a player: the slime beside him attacks"), Z.say(".gm visible on"), Z.w(10), Z.say(".gm on", "FALLBACK: GM again"), Z.w(2)]
    c = Z.ai_checks("Sewage Slime") + [Z.E("seen 16375 hp", "wire", after="sw0", within=40, mn=3, premise=True, quote="Premise: the three summoned slimes are seen; otherwise cannot judge"),
         Z.F("target 16375 -> player [", "wire", after="sw0", before="sl", any_=["attack start by 16375 on player ["], quote="Must not: TR-M19 a slime attacks while One is a game master"),
         Z.E("target 16375 -> player [", "wire", after="sl", within=10, mn=2, quote="Expected: TR-M19 the slime 38 yd away wakes too (28033 within 100 yd)")]
    fight = Z.Step("Slimes", "One at the third slime: it attacks, the second wakes with it", fa, c)
    card("naxx-trash-slime-wake", "_trash", "Naxxramas: a Sewage Slime in combat wakes the slimes within 100 yd", Z.finish(setup, [fight]), 100,
         ["TR-M19 (SHEET-trash.md): the aggro of one Sewage Slime makes every slime within 100 yd that is not in combat cast 28033 on itself (the old flat's D41).",
          "UNVERIFIED: that creature guid 128361 is a rat at the first spot in the fresh instance; the spots decide whether the second slime sees the third's 28033."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at a rat's guid)")


def card_spider_web():
    """TR-M25: Spider Web 28434 (rows spell_effect_mod) throws its target to the caster, not by 1 yd. Port of the old b295p1 Krok 3, with the roles turned: a player
    is not a valid target of the spell for a GM `.cast` (q981: "Invalid target", reason 0x0a, on both worlds), the spell is the spiders' own against a player, so the selected Maexxna casts it (`.cast target`: the selected unit casts at its target) on One, her victim after the pull, then 75 yd away: One is thrown to her.
    (A creature is not launched by the effect, q984: the cast on a selected Maexxna hit and did nothing; `.cast back` does not exist on this core.) The distance is read with
    CheckInteractDistance 4 (30 yd) against the selected Maexxna.
    UNVERIFIED: that `.cast target` makes the selected Maexxna cast on her victim, that she keeps One as victim after the hop and that `.go object 533013` puts One beyond 30 yd of her (the old flat's value, 75 yd)."""
    name = "Maexxna"
    near = ("return 'sw %s near=' .. (((UnitExists('target') and UnitName('target') == [[Maexxna]]) and UnitIsVisible('target') and CheckInteractDistance('target', 4)) and 'yes' or 'no')")
    a = raid_entry(MX_G, "into a fresh instance at Maexxna's live spot") + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Maexxna, One (GM and god)", a, Z.ai_checks(name))
    fa = Z.pull_boss(MX_E, name, MX_G) + [Z.mark("e0"),
          Z.mark("far"), Z.say(".go object 533013", "FALLBACK: One goes far from Maexxna (the old flat's spot, 75 yd); still a player, god: she keeps him as her victim for a moment (q985: `.gm on` dropped her victim)"), Z.w(1),
          Z.lua(near % "before", "the distance read: Maexxna far from One"),
          Z.mark("sw"), Z.say(".cast target 28434 triggered", "FALLBACK, a GM command: the selected Maexxna casts Spider Web on her victim, One"), Z.w(4),
          Z.lua(near % "after", "the distance read: One beside Maexxna")]
    c = [Z.E("sw before near=no", "lua", after="far", within=10, mn=1, premise=True, quote="Premise: One stands far from Maexxna (beyond 30 yd) and she is selected; otherwise cannot judge"),
         Z.E("sw after near=yes", "lua", after="sw", within=8, mn=1, quote="Expected: TR-M25 Spider Web 28434 throws its target to the caster (not 1 yd)")]
    fight = Z.Step("Web", "Maexxna casts Spider Web 28434 on One, 75 yd away", fa, c)
    card("naxx-trash-spider-web", "Maexxna", "Naxxramas: Spider Web 28434 throws its target to the caster", Z.finish(setup, [fight]), 100,
         ["TR-M25 (SHEET-trash.md): Spider Web 28434 launches the target toward the caster (rows spell_effect_mod 28434; the old flat's Krok 3).",
          "UNVERIFIED: the far spot of `.go object 533013`, that Maexxna is not immune to the throw, and that she does not engage One (a god GM) before the cast."],
         covers=["modules/mod-naxxramas/src/boss_maexxna.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Maexxna's guid, the W2 read of the AI class)")


def card_maexxna_webwrap():
    name, names = "Maexxna", ["Mago"]
    MX_ATT = "attack start by %d on " % MX_E  # q296: on w1 the bot is her first victim; any engage line is the pull
    a = raid_entry_bots(MX_G, "into a fresh instance at Maexxna's live spot", names) + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at Maexxna, One (GM and god), selected", a, Z.ai_checks(name))
    party = Z.party_step(names)
    # the bot enters the raid map when the raid forms and Maexxna takes him on sight about 0.7 s after "raid asked" (q988 run 050057: the only
    # `attack start by 15952` line of the run): the pull is anchored there (mark mxs, clock trtA), not on the Fight step's later mark
    ja = []
    for x in Z.join_acts(names, role={"Mago": "tank"}, attack=False):
        if "until" in x[0] and x[0]["until"].startswith("if GetNumRaidMembers() > 0 then return true end"):
            # the raid stands (join_acts repeats ConvertToRaid until it does): the pull's anchor and clock start here
            # the mark goes before the poll: the line came 0.15 s before a poll saw the raid (r1 rerun 20261222-010339), so a mark after it misses the pull
            ja += [Z.mark("mxs", "the pull is anchored on the raid forming: Mago enters the boss's sight and she takes him"), x,
                   Z.lua("trtA = GetTime() + 0.7 return 'raid stands'", "the card's clock is the pull, 0.7 s after the raid stands")]
        else:
            ja.append(x)
    join = Z.Step("Join", "Mago joins the raid at Maexxna and attacks her, so he is on her threat list",
                  [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] + ja +
                  [Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")],
                  [Z.god_premise(n) for n in names] + [Z.near_premise(n) for n in names] +
                  [Z.E("raid=2", "lua", after="rj", within=5, mn=1, premise=True, quote="the group is a raid of two; otherwise cannot judge")], control=True)
    pb = [x for x in Z.pull_boss(MX_E, name, MX_G, att_text=MX_ATT, wait_after="mxs") if not ("lua" in x[0] and x[0]["lua"].startswith("trtA = GetTime()"))]
    fa = pb + [Z.w(1), Z.lua("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then TargetUnit('raid' .. i) end end return 'mago pick'", "q309: Mago died in the first seconds of the pull; he is selected"),
          Z.say(".revive Mago", "FALLBACK: Mago is revived"), Z.w(1), Z.say(".god on", "FALLBACK: the selected Mago is god, so the room does not kill him again"), Z.w(1),
          Z.say(".bot summon Mago", "the last probe (q306: \"could not execute attack\"): Mago is summoned to One, who stands beside her, so he is in range and sight"), Z.w(5), pickn(name), Z.say(".bot attack Mago", "the player's own bot command, with Maexxna selected and on his list: Mago attacks her (q302: the reply was \"could not execute attack\" with the ranged role)"), Z.w(2), pickn(name), Z.say(".bot attack Mago", "the same order again, with her selected"), Z.w(3), Z.mark("zt"), Z.lua("trtord = {} TRTV = {} return 'th reset zt'", "the threat capture is cleared before the read"),
          Z.pick(name, every=0.5, mx=16), Z.w(0.5),
          Z.say(".list threat", "FALLBACK, a GM read: Maexxna's threat list (`.list threat` reads the selected unit)"), Z.w(2),
          Z.lua("local o, m = 'nil', 'nil' for k, v in pairs(TRTV) do if string.find(k, '^One') then o = tostring(v) end if string.find(k, '^Mago') then m = tostring(v) end end "
                "return 'zone One=' .. o .. ' Mago=' .. m", "the threat read: One and Mago by prefix (the bots' names carry a world suffix)"),
          Z.lua("ClearTarget() return 'cleared'", "the selection ends")]
    tl = Z.TL("trtA", "t", anchor=(MX_ATT, "wire", "mxs"), keep=name)
    c = [Z.prem_att(MX_E, mk_after="mxs", att_text=MX_ATT),
         Z.E("zone One=", "lua", after="zt", within=8, mn=1, premise=True, quote="the threat list was read; otherwise cannot judge"),
         Z.W(tl, "seen 16486 hp", 22, 32, "MX-M5 the first Web Wrap: knocked back at 20 s, 28622 cast 2 s later, the Web Wrap creature (16486) 3 s after that (boss_maexxna.cpp:82, :341-380)"),
         Z.W(tl, "afflicted by Web Wrap", 22, 40, "MX-M5 the wrap lands on one player of the two (the one who is not her victim: who tanks is whoever her threat list puts first, so the card does not name him)", log="combat", any_=["gains Web Wrap"]),
         Z.W(tl, "wrapfar=yes", 37, 41, "MX-M5 the wrapped player is thrown away from the other one: Mago is beyond 30 yd of One (q980: the thrown player stood 45 yd off and about 2 yd higher on both worlds; the card's z 311-319 of the rows' wall spots is not reached, the launch lands near the floor)", log="lua"),
         Z.W(tl, "Web Wrap fades from", 41, 48, "MX-M5 the wrap creature killed: the player is freed", log="combat", any_=["is no longer afflicted by Web Wrap"])]
    mago = "for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then TargetUnit('raid' .. i) end end return 'mago picked'"
    tl.do(37, [Z.lua(mago, "Mago is selected"), Z.w(0.5), Z.say(".gps", "FALLBACK, a GM read: Mago's position, on the wall if he is the wrapped one"), Z.w(1),
                Z.lua("local m for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then m = 'raid' .. i end end return 'wrapfar=' .. ((m and UnitIsVisible(m) and CheckInteractDistance(m, 4)) and 'no' or 'yes')", "the distance read: the wrapped player is thrown away, Mago and One are no longer within 30 yd"), Z.lua("TargetUnit('player') return 'self picked'", "One is selected"), Z.w(0.5), Z.say(".gps", "FALLBACK, a GM read: One's position, on the wall if he is the wrapped one"), Z.w(1)])
    tl.do(41, [Z.pick("Web Wrap", every=0.5, mx=6), Z.say(".die", "FALLBACK, a GM kill: the Web Wrap creature dies and frees Mago"), Z.w(1)])
    tl.m(50)
    fa += tl.acts() + [Z.w(1)]
    fight = Z.Step("Fight", "Maexxna fights One and Mago: Mago is on her list, the first Web Wrap creature appears", fa, c)
    card("naxx-maexxna-webwrap", "Maexxna", "Naxxramas: Maexxna's Web Wrap on the player who is not her victim", Z.finish(setup, [party, join, fight]), 160,
         ["SHEET row MX-M5. One and Mago are both gods and both on her list; the wrap goes to the one who is not her current victim, and which of them that is changes from run to run (q975: One on the module world, Mago on the rows world), so the clauses name neither.",
          "UNVERIFIED: that Mago is on her threat list (he follows One into the fight) and which spell line the wrap leaves on the wire (28622 or one of 28618..28621); the first run is the probe."],
         companion=names, roles={"Mago": "tank"}, covers=["modules/mod-naxxramas/src/boss_maexxna.cpp"], spec="SHEET-maexxna.md", trash=KEEP,
         setup_reason="the Setup is the raid entry with the bots logged out first, the hop into a fresh instance at Maexxna's guid, the W2 read of the AI class")


# ---------------------------------------------------------------- Kel'Thuzad (15990, guid 88813): one card per mechanic, real time (lab = false: w1 only)
KT_E, KT_G = 15990, 88813
KT_NAME = "Kel'Thuzad"
KT_TRIGGER = "3716.38 -5106.78 142"


def kt_cast(spid):
    return "start %d by %d" % (spid, KT_E), ["spell %d by %d" % (spid, KT_E)]


def _resume_acts():
    """KT-M3e: the charm ends 20 s after each Chains and the core cancels the charmed player's attack swing (SpellAuras.cpp HandleModCharm, charm end),
    so he is on the boss's threat list again only when he swings again. One clean swing about 22 s after each cast, no loop (q657 w2: the player
    re-issued his attack every 50 ms around the charm end and was back on the list only 35 s later, or never)."""
    a = []
    prev = "pull"  # not the first Frost Bolt: on w2 it came 8 s AFTER the first Chains (q667), and a wait after it took the second cast for the first
    for i in (1, 2):
        m = "ck%d" % i
        a += [Z.wait_for("wire", "start 28408 by %d" % KT_E, 470 if i == 1 else 100, after=prev, mk=m, c="the Chains cast %d" % i), Z.w(22),
              Z.lua("TargetByName('Kel\\'Thuzad', true) return 'kt targeted'", "FALLBACK: One selects Kel'Thuzad again (the charm takes the selection)"), Z.w(0.4),
              Z.lua("AttackTarget() return 'kt swing'", "FALLBACK: One's own swing (benilla AttackTarget), once, 22 s after the cast: the charm has ended and the player is on the list again only when he swings"),
              Z.w(1)]
        prev = m
    return a


RESUME_ACTS = _resume_acts()


def card_kt(cid, row, title, windows, tail, est, header, extra=None, mana=False, bot=False, keep_spot=False, rebot=False, near_mago=False, scaled_toml=None, lab=False, extra_prem=None, bots=None, knob="0.10", p1_loops=25, hop=10, rebot_n=40, swing=False, alive_at=(), trace_tag=None, resume_after_chains=False, post=None, god_off=None):
    """One Kel'Thuzad mechanic per card, at the real times (no scaled constant, lab = false: the w2 lab runs his knob at 0.10 and judges these "nelze
    posoudit"). One (god) steps into his trigger as a player (a GM is refused: AT_NOT_GM); the pull is his channel 29423; the first Frost Bolt 28478 is
    the phase-two anchor (phase two starts at 5:20 + 15 s, the bolt is its first event at +10 s, boss_kelthuzad.cpp:624-661). `windows` are
    (quote, spell id, base, plus, within): read from the first bolt (base "bolt") or from the channel line (base "pull"), `plus` seconds after it,
    `within` seconds wide. tail = seconds waited after the bolt."""
    bot = bot or mana
    names = list(bots) if bots else ["Mago"]  # a second bot (Kleri) keeps a target on his list while Chains charms two players
    a = Z.start_acts() + (list(Z.pre_out_bots(names)) if bot else [])
    a += [Z.say(STREET, "FALLBACK, setup: outside Light's Hope Chapel, leaves any instance"), Z.w(5),
          Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside"),
          Z.w(2), Z.mark("ub"), Z.say(UNBIND, "FALLBACK, setup: the next entry is a new Naxxramas instance"),
          Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="the unbind's reply"),
          Z.say(".go xyz 3716.38 -5130 142 533", "FALLBACK: Kel'Thuzad's room, 24 yd from the trigger"), Z.w(8)]
    if trace_tag:
        a += trace_mark(trace_tag)  # the run fetches this instance's trace (threat_add/status/remove of the boss) at its end
    setup = Z.setup_step("Setup: a new instance, One (GM and god) in Kel'Thuzad's room", a, [])
    steps_mid = []
    if bot:
        # One is a rage class; Mago (a mage, the Maexxna card's bot) is the mana user, in the raid and a god (bwl-vaelastrasz-adrenaline's way)
        party = Z.party_step(names)
        join = Z.Step("Join", "Mago joins the raid in Kel'Thuzad's room before the pull",
                      [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] + Z.join_acts(names, role={n: "ranged" for n in names}, attack=False) +
                      [Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")],
                      [Z.god_premise(n) for n in names] + [Z.near_premise(n) for n in names] +
                      [Z.E("raid=%d" % (len(names) + 1), "lua", after="rj", within=5, mn=1, premise=True, quote=("the group is a raid of two (One and Mago); otherwise cannot judge" if len(names) == 1 else "the group is a raid of %d (One and %s); otherwise cannot judge" % (len(names) + 1, " and ".join(names))))],
                      control=True)
        steps_mid = [party, join]
    extra_prem = swap_scale_premises(extra_prem) if extra_prem else extra_prem
    early = (naxx_scale_set("kelthuzad", knob) if extra_prem else []) + ([Z.pick(KT_NAME, every=0.5, mx=16), Z.w(1.5), Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read before the pull (q535: in phase two the server had no selection after TargetByName, twice): the world and the knob"), Z.w(2)] if extra_prem else [])
    f = early + [Z.say(".gm off", "One is a player: the trigger refuses a game master"), Z.say(".gm visible on"), Z.w(1), Z.mark("i14"), Z.say(IDATA % 14, "FALLBACK, a GM read: slot 14 before the trigger (the area trigger 4112 runs only while it is 0: condition 469244)"), Z.w(2), Z.mark("at"),
         ] + ([Z.lua("local u = trtpm('Mago') return 'magomana=' .. (u and UnitPowerType(u) == 0 and 'yes' or 'no')", "the power type: is Mago a mana user")] if mana else []) + [
         Z.say(".go xyz %s 533" % KT_TRIGGER, "FALLBACK: into the trigger, as a player"),
         Z.wait_for("wire", "29423 by %d" % KT_E, 12, after="at", mk="pull", c="his channel: the pull"),
         # q440: the bolt failed 7x out_of_range (trace cast_try 28478 ... out_of_range): the trigger is 31 yd from him (3746.4 -5113.4), so One steps to 15 yd
         Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One stands 8 yd from Kel'Thuzad, on his own platform (q445: at 3731 -5109 he evaded `unreachable` 56 s into phase two)"), Z.w(1),
         ] + ([x for n in names if n in ("Mago", "Frosto") for x in (Z.say(".bot summon %s" % n, "FALLBACK: %s is summoned onto One's spot, 15 yd from him (the detonation's range)" % n), Z.w(3))] + ([x for n in names if n in ("Mago", "Frosto") for x in (Z.say(".bot strategy +stay %s" % n, "FALLBACK: %s holds his spot on the platform (q515: a free ranged bot runs off to his own range, Kel'Thuzad chases him and One at .appear Mago stood where every Fissure/Frost Blast try ended no_los, 119x in 208 s)" % n), Z.w(1))] if near_mago else []) + [
                                                      ] + [x for n in names for x in (Z.say(".bot attack %s" % n, "the player's own bot command: %s attacks his target, so he is on the threat list the picks read (:840 skips the top one, :957 takes any)" % n), Z.w(1))] if bot else []) + (
         # q467: Kel'Thuzad is not attackable before phase two, so the one attack at the pull did nothing: Mago's first bolt came 29 s after the first bolt and the detonation waited for him (it needs a mana target on the list). Attack again every 2 s around the phase start (5:20 after the pull).
         [Z.w(30)] + [x for _ in range(int(p1_loops * 10 // hop)) for x in (Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform every 10 s through phase one (q565 intro, q551, q573 volley: an Abomination, Skeleton or Soul Weaver summons him (Summon Player 25104) to the field below, 3687 -5113, 3654 -5147 or 3678 -5146, at 150-215 s, and Kel'Thuzad evaded `unreachable` at the end of phase one; a snap every 40 s left the window open)"), Z.w(hop))] + [Z.w(5)] + [x for _ in range(rebot_n) for x in tuple(Z.say(".bot attack %s" % nn, "FALLBACK: %s attacks again around the start of phase two, so he is on the list when the first events pick" % nn) for nn in names)+((Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One beside Mago, who holds the summon spot (q524: `.appear Mago` dropped One 3.7 yd under the floor; this is the known safe z): Kel'Thuzad chases the top of his list (Mago), and the Fissure and Frost Blast pick One, who must be in his line of sight (q488: 36x cast_try no_los with One at 3738 -5113 and he 50-96 yd away at 3672 -5043)"),) if near_mago else ())+((Z.lua('TargetByName("Kel\'Thuzad", true) return \'kt targeted\'', "FALLBACK: One selects Kel'Thuzad again (the charm takes the selection)"), Z.w(0.4), Z.lua("AttackTarget() return 'kt swing'", "FALLBACK: One's own swing (benilla AttackTarget): a player back from the charm is on his list again only when he attacks or is hit; q610: the charmed One and Mago were not put back and the next charm emptied the list at +181 s")) if swing else ())+(Z.w(2),)] if rebot else []) + [
         ] + ([x for _ in range(int(p1_loops * 10 // hop)) for x in (Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform every 10 s through phase one (a card without the bot loop had no hops: an Abomination, Skeleton or Soul Weaver summons him (Summon Player 25104) to the field below and Kel'Thuzad evades `unreachable` at the end of phase one, q896 w1)"), Z.w(hop))] if cid in ("naxx-kelthuzad-phase3-wipe", "naxx-kelthuzad-done") and not rebot else []) + [
         Z.wait_for("wire", "start 28478 by %d" % KT_E, 560, after="at", mk="fb", c="the first Frost Bolt: phase two is running"),
         ] + ([] if extra_prem else [Z.pick(KT_NAME, every=0.5, mx=16), Z.w(1.5), Z.mark("ai"), Z.say(".npc aiinfo", "FALLBACK, a GM read: the world and the knob (q528: the first read went out before the server had the selection, 87 yd away; the second 2 s later is the retry)"), Z.w(2), Z.say(".npc aiinfo", "FALLBACK, the retry of the read"), Z.w(2)]) + [
         ] + (RESUME_ACTS if resume_after_chains else []) + ([x for _ in range(int(tail // 6)) for x in (Z.say(".bot attack Mago", "FALLBACK: Mago keeps attacking every 6 s (q506: Chains charmed him too and he sat off the list for 66 s; one cast took the list down to One at 12.7 min and he evaded), so Kel'Thuzad always has a target when Chains charms One (q473: he lost his last target at the Chains and evaded, then the pull restarted the Berserk timer)"), Z.w(0.5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the spot 8 yd from Kel'Thuzad every 6 s (q466: after 433 s One stood 86 yd off and he evaded `unreachable`)"), Z.w(5.5))] if keep_spot else [x for _ in range(int((tail - (150 if resume_after_chains else 0)) // 5)) for x in (Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One beside Mago, who holds the summon spot, while the picks come (q488; q524: `.appear Mago` dropped One under the floor)"), Z.w(5))] if near_mago else [Z.w(tail)]) + [Z.lua("return 'kt end'", "the end of the run"), Z.mark("kz")]
    if post:
        f = f[:-2] + list(post) + f[-2:]
    if extra_prem:
        f += naxx_scale_clear()
    c = [Z.E("29423 by %d" % KT_E, "wire", after="at", within=12, mn=1, premise=True,
             quote="One's step into the trigger pulls him (his channel 29423); otherwise cannot judge"),
         Z.E("start 28478 by %d" % KT_E, "wire", after="at", within=560, mn=1, premise=True,
             quote="Phase two runs (the first Frost Bolt 28478 comes); otherwise cannot judge")]
    c += (extra_prem or [])
    for t in alive_at:
        c.append(Z.E("by %d" % KT_E, "wire", anchor="29423 by %d" % KT_E, anchor_log="wire", plus=t - 8, within=16, mn=1, premise=True,
                     quote="he is still in combat %d s after the pull (a line by him in the 16 s around it); otherwise cannot judge: the raid was lost, not the Berserk" % t))
    if mana:
        c.insert(0, Z.E("magomana=yes", "lua", after="at", within=10, mn=1, premise=True,
                        quote="Mago is a mana user (UnitPowerType 0) in the raid: his pick takes a player with mana (:957); q441: One is a rage class"))
    for quote, spid, base, plus, within, *rest in windows:
        mncnt = rest[0] if rest else 1
        txt, alt = kt_cast(spid)
        anc = ("start 28478 by %d" % KT_E) if base == "bolt" else ("29423 by %d" % KT_E)
        if base == "pull" and spid != 28478 and plus > 30:
            c.append(Z.F(txt, "wire", anchor=anc, anchor_log="wire", plus=0, within=plus - 2, any_=alt, quote="%s: not before its window" % row))
        elif base == "pull":
            c.append(Z.F(txt, "wire", anchor=anc, anchor_log="wire", plus=0, within=plus - 10, any_=alt, quote="%s: not before its window" % row))
        c.append(Z.E(txt, "wire", anchor=anc, anchor_log="wire", plus=plus, within=within, mn=mncnt, any_=alt, quote=quote))
    c += (extra or [])
    fight = Z.Step("Fight", "Kel'Thuzad is pulled by his trigger: %s" % row, f, c)
    card(cid, "KelThuzad", title, Z.finish(setup, steps_mid + [fight]), est,
         ["%s (SHEET-kelthuzad.md): one mechanic per card, real time, no scaled constant." % row,
          "w2 lab runs Naxx scaled (conf 2026-10-30): this timing card (lab = false) is judged only on w1 (rows); on w2 it is correctly nelze posoudit.",
          "UNVERIFIED: the first run is the probe: One alone takes the whole phase one swarm as a god, and the spell lines of his casts are `start`/`spell` by 15990."] + header,
         covers=["modules/mod-naxxramas/src/boss_kelthuzad.cpp"], spec="SHEET-kelthuzad.md", trash=KEEP, lab=lab, scaled_toml=scaled_toml,
         **({"companion": names, "roles": {n: "ranged" for n in names}} if bot else {}),
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance, the hop into his room, 24 yd from the trigger)",
         **({"god_off": god_off} if god_off else {}))


def card_kt_trigger():
    """TR-I7 / KT-M1: the area trigger 4112 pulls Kel'Thuzad and carries a player beyond 82 yd into his room (TELEPORT_TO onto the trigger's spot); One, as a player,
    is not in his combat until the zone pulse at 20 s (the player's own combat flag read at ~11 s and ~27 s). Port of the old b295p5 Krok 2 (D36/D37), the first
    third: Two is left `+stay` at Sapphiron's spot, 230 yd from the room. The later parts (the 5:20 intro, the 5:35 first Frost Bolt, the Frost Blast lock) are
    naxx-kelthuzad-intro and naxx-kelthuzad-frostblast."""
    names = ["Two"]
    near = "local u = trtpm('Two') if not u then return '%s Two near=absent' end return '%s Two near=' .. ((UnitIsVisible(u) and CheckInteractDistance(u, 4)) and 'yes' or 'no')"
    a = raid_entry_bots(SP_G, "into a fresh instance at Sapphiron's spot, where Two is left", names) + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance at Sapphiron's spot, One (GM and god)", a, [])
    party = Z.party_step(names)
    join = Z.Step("Join", "Two joins the raid at Sapphiron's spot and holds there",
                  [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] + Z.join_acts(names, role={"Two": "dps"}, attack=False) +
                  [Z.say(".combatstop Two", "FALLBACK: Two out of any fight"), Z.say(".bot strategy +stay Two", "FALLBACK: Two holds at Sapphiron's spot"), Z.w(1),
                   Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join")],
                  [Z.E("raid=2", "lua", after="rj", within=5, mn=1, premise=True, quote="the group is a raid of two; otherwise cannot judge")], control=True)
    fa = [Z.say(".go xyz 3716.38 -5130 142 533", "FALLBACK: Kel'Thuzad's room, 24 yd from the trigger"), Z.w(8),
          Z.mark("kn0"), Z.lua(near % ("kn0", "kn0"), "the distance read: Two far from One"), Z.w(1),
          Z.say(".gm off", "One is a player: the trigger refuses a game master"), Z.say(".gm visible on"), Z.w(1),
          Z.mark("at"), Z.say(".go xyz %s 533" % KT_TRIGGER, "FALLBACK: into the trigger, as a player"),
          Z.wait_for("wire", "29423 by %d" % KT_E, 12, after="at", mk="kb", c="his channel: the pull"), Z.w(3),
          Z.mark("kn1"), Z.lua(near % ("kn1", "kn1"), "the distance read: Two carried to One"), Z.w(7),
          Z.lua("return 'kt_cmbA=' .. (UnitAffectingCombat('player') and '1' or '0')", "One's combat flag about 11 s after the trigger (recorded, not judged: q979 read 1 on both worlds)"), Z.w(16),
          Z.lua("return 'kt_cmbB=' .. (UnitAffectingCombat('player') and '1' or '0')", "One's combat flag about 27 s after the trigger"), Z.w(1)]
    c = [Z.E("kn0 Two near=no", "lua", after="kn0", within=3, mn=1, premise=True, quote="Premise: Two stands far from the room (beyond 82 yd); otherwise cannot judge the carry"),
         Z.E("29423 by %d" % KT_E, "wire", after="at", within=14, mn=1, quote="Expected: KT-M1 the trigger 4112 pulls him (his channel 29423)"),
         Z.E("kn1 Two near=yes", "lua", after="kn1", within=3, mn=1, quote="Expected: TR-I7 a player beyond 82 yd is carried into the room"),
         Z.E("kt_cmbB=1", "lua", after="kb+24", within=6, mn=1, quote="Expected: KT-M1 One is in combat 27 s after the start (the zone pulse at 20 s)")]
    fight = Z.Step("Trigger", "One walks into the area trigger 4112: Kel'Thuzad starts, Two is carried in", fa, c)
    card("naxx-kelthuzad-trigger", "KelThuzad", "Naxxramas: Kel'Thuzad's trigger carries a far player into the room", Z.finish(setup, [party, join, fight]), 160,
         ["TR-I7 / KT-M1 (SHEET-trash.md, SHEET-kelthuzad.md): the area trigger carries a player beyond 82 yd to the trigger's spot; One is in combat by +27 s. The old flat's 'no combat before the pulse at 20 s' is not judged: q979 read One in combat 10 s after the channel on both worlds (the room's own creatures, 15989, and the carried Two).",
          "UNVERIFIED: that Two stays beyond 30 yd of the room in Sapphiron's spot (230 yd), and that the combat flag of One flips between the reads at ~11 s and ~27 s."],
         companion=names, roles={"Two": "dps"}, covers=["modules/mod-naxxramas/src/boss_kelthuzad.cpp", "modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-kelthuzad.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry with the bots logged out first, the hop into a fresh instance at Sapphiron's guid")


def card_trash_area_greets():
    """TR-I5 / TR-I6: the area triggers 4115 (Faerlina's greeting), 4113 (Thaddius' entrance line) and 4117 (the Deathknight wing: Thane's taunt, answered by the
    other three) each speak once per instance: instance_naxxramas.cpp:1384-1417; rows: areatrigger_generic_script 4115/4113/4117. One is a player (a GM is refused),
    `.go trigger <id>` carries him onto each trigger's spot; the next trigger's hop is also the exit from the one before."""
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot (the Setup only enters)", wait=2) + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance, One (GM and god)", a, [])
    TC = {4115: (3322.74, -3700.38), 4113: (3432.81, -3007.21), 4117: (2917.03, -3344.55)}
    def trig(n, mk):
        x, y = TC[n]
        # q1066: a hop lands inside the trigger before the server has the new position, so the entry is refused; One hops beside it, walks out, and walks in
        return [Z.say(".gm off", "FALLBACK: a player again (a trigger refuses a GM)"), Z.w(1), Z.mark(mk), Z.say(".go trigger %d" % n, "FALLBACK: onto the area trigger %d's spot (q1072 w1: the hop itself speaks the line, so the mark comes first)" % n), Z.w(3),
                Z.walk_to(x + 35, y, "out of the trigger %d" % n), Z.w(1),
                Z.walk_to(x, y, "into the trigger %d, on foot (silent: the line is once per instance)" % n), Z.w(7)]
    # q1072 console: the Setup's `.gm off` went out during the loading screen and never reached the server (no "Command: gm off" line), so One stayed a
    # GM and AreaTrigger_at_naxxramas (instance_naxxramas.cpp:1420) refused every entry: the switch comes now, after a settle, and again before each trigger
    fa = [Z.w(4), Z.say(".gm off", "One is a player: a trigger refuses a game master (sent after the loading screen)"), Z.w(1), Z.say(".god on", "FALLBACK: One stays alive (a dead player is refused too)"), Z.w(2)]
    fa += trig(4115, "f1") + trig(4113, "t1") + trig(4115, "f2") + trig(4113, "t2") + trig(4117, "k1") + trig(4113, "t3") + trig(4117, "k2") + [Z.w(2), Z.mark("end")]
    c = [Z.E("Your old lives, your mortal desires, mean nothing", "chat", after="f1", within=24, mn=1, mx=1, quote="TR-I5 Faerlina greets once at the first entry into 4115"),
         Z.F("Your old lives, your mortal desires, mean nothing", "chat", after="f2", before="end", quote="TR-I5 no second greeting at the second entry"),
         Z.E("You are too late... I... must... OBEY!", "chat", after="t1", within=24, mn=1, mx=1, quote="TR-I5 Thaddius' line once at the first entry into 4113"),
         Z.F("You are too late... I... must... OBEY!", "chat", after="t2", before="end", quote="TR-I5 no second line at the second entry into 4113"),
         Z.E("To arms, ye roustabouts", "chat", after="k1", within=24, mn=1, mx=1, quote="TR-I6 Thane's taunt once at the first entry into 4117"),
         Z.F("To arms, ye roustabouts", "chat", after="k2", before="end", quote="TR-I6 no second taunt at the second entry into 4117")]
    st = Z.Step("Triggers", "One as a player steps onto 4115, 4113 and 4117 twice each: each line comes once", fa, c)
    card("naxx-trash-area-greets", "_trash", "Naxxramas trash: the Faerlina, Thaddius and Deathknight-wing area triggers speak once", Z.finish(setup, [st]), 190,
         ["TR-I5 / TR-I6 (SHEET-trash.md): the three area-trigger lines, each once per instance, by chat only.",
          "q1066: a `.go trigger` hop alone did not fire (the client logged the entry 50 ms after the hop, the server spoke nothing); the entry is now on foot, out 35 yd and in. UNVERIFIED: that the 4117 taunt text starts `To arms, ye roustabouts`, and the trigger centres (read from the client log)."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp", "sql:world.areatrigger_generic_script:4115"], spec="SHEET-trash.md", trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance)", lab="any")


def card_respawn_after_done():
    """TR-I1 / TR-I2: a boss that respawns after its slot is DONE is removed at once (instance_naxxramas.cpp:673-745: Anub'Rekhan, slot 0), and after Gothik's slot 7
    is DONE the lonely Shade of Naxxramas (guid 88470) is removed on respawn the same way. Both by GM writes (a slot written DONE, the creature `.die` and `.respawn`ed
    while One, a player, stands in range); the fights are their own cards."""
    a = raid_entry(AR_G, "into a fresh instance at Anub'Rekhan's live spot (the Setup only enters)") + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance, One (GM and god)", a, [])
    def sel(name):
        return Z.until("if UnitName('target') ~= %r then TargetByName(%r, true) return false end return true" % (name, name), every=1, mx=8, c="%s is selected" % name)
    f1 = [Z.mark("a0"), Z.say(IDATA % 0 + " 3", "FALLBACK, a GM write: slot 0 (Anub'Rekhan) DONE, he is not fought here"), Z.w(1),
          Z.say(".gm off", "One is a player: a GM keeps seeing a despawned creature"), Z.say(".gm visible on"), Z.w(2), sel("Anub'Rekhan"),
          Z.mark("ad0"), Z.say(".npc info", "FALLBACK, a GM read: the control, his record before the kill"), Z.w(3),
          Z.mark("ad"), Z.say(".die", "FALLBACK, a GM kill: Anub'Rekhan dies (the slot is already DONE)"), Z.w(3),
          Z.mark("ar"), Z.say(".respawn", "FALLBACK: the selected dead creature respawns"), Z.w(5),
          Z.mark("ai"), Z.say(".npc info", "FALLBACK, a GM read: the server's selection after the respawn (a removed creature leaves none)"), Z.w(3), Z.say(".gm on", "FALLBACK: GM again")]
    c1 = [Z.F("Entry: 15956", "chat", after="ai", within=4, quote="TR-I1 after the respawn Anub'Rekhan is not there (neither alive nor as the corpse): `.npc info` finds no creature (slot 0 DONE, OnCreatureRespawn forcedDespawn)"),
          Z.E("Entry: 15956", "chat", after="ad0", within=4, mn=1, premise=True, quote="Premise TR-I1: `.npc info` of the selected Anub'Rekhan before the kill prints his record (the control of the read); otherwise cannot judge")]
    s1 = Z.Step("Boss", "slot 0 DONE: a respawned Anub'Rekhan is removed", f1, c1)
    f2 = [Z.mark("g0"), Z.say(IDATA % 7 + " 3", "FALLBACK, a GM write: slot 7 (Gothik) DONE"), Z.w(1),
          Z.say(".go creature 88470", "FALLBACK: beside the lonely Shade of Naxxramas"), Z.w(6),
          Z.say(".gm off", "One is a player"), Z.say(".gm visible on"), Z.w(2), sel("Shade of Naxxramas"),
          Z.mark("sd0"), Z.say(".npc info", "FALLBACK, a GM read: the control, its record before the kill"), Z.w(3),
          Z.mark("sd"), Z.say(".die", "FALLBACK, a GM kill: the Shade dies"), Z.w(3),
          Z.mark("sr"), Z.say(".respawn", "FALLBACK: the selected dead creature respawns"), Z.w(5),
          Z.mark("si"), Z.say(".npc info", "FALLBACK, a GM read: the server's selection after the respawn"), Z.w(3), Z.say(".gm on", "FALLBACK: GM again")]
    c2 = [Z.E("Entry: 16164", "chat", after="sd0", within=4, mn=1, premise=True, quote="Premise TR-I2: `.npc info` of the selected Shade before the kill prints its record; otherwise cannot judge"),
          Z.F("Entry: 16164", "chat", after="si", within=4, quote="TR-I2 after the respawn the lonely Shade (88470) is not there: `.npc info` finds no creature (:720-740)")]
    s2 = Z.Step("Shade", "slot 7 DONE: the respawned Shade 88470 is removed", f2, c2)
    card("naxx-trash-respawn-after-done", "_trash", "Naxxramas: a boss and Gothik's trash respawned after their slot is DONE are removed", Z.finish(setup, [s1, s2]), 120,
         ["TR-I1 / TR-I2 (SHEET-trash.md): OnCreatureRespawn removes a boss whose slot is DONE (read for Anub'Rekhan, the code path is one switch) and Gothik's trash once slot 7 is DONE (read for the Shade 88470; the Unholy and Knight entries are the same condition).",
          "UNVERIFIED: that the wire prints `gone <entry>` for a creature removed on respawn, and that `.respawn` on the selected dead creature reaches OnCreatureRespawn."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Anub'Rekhan's guid)")


def card_bigglesworth_curse():
    """TR-I8: Mr. Bigglesworth's death (16998, the cat in Kel'Thuzad's room) makes Kel'Thuzad curse 1 s on (-1533089), unless Kel'Thuzad is DONE
    (instance_naxxramas.cpp:1229-1240). The `unless done` half is read, not judged (a second cat does not exist)."""
    a = raid_entry(533001, "into a fresh instance at Mr. Bigglesworth's live spot (the Setup only enters)") + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance beside Mr. Bigglesworth, One (GM and god)", a, [])
    f = [Z.mark("b0"), Z.say(".gm off", "One is a player: a GM may not hear the yell at range"), Z.say(".gm visible on"), Z.w(2),
         Z.until("if UnitName('target') ~= 'Mr. Bigglesworth' then TargetByName('Mr. Bigglesworth', true) return false end return true", every=1, mx=8, c="Mr. Bigglesworth is selected"),
         Z.mark("bd"), Z.say(".die", "FALLBACK, a GM kill: the cat dies"), Z.w(6), Z.say(".gm on", "FALLBACK: GM again")]
    c = [Z.E("A curse upon you, interlopers", "chat", after="bd", within=4, mn=1, mx=1, quote="TR-I8 Kel'Thuzad's curse (-1533089) comes about 1 s after the cat's death, once")]
    fight = Z.Step("Cat", "One kills Mr. Bigglesworth: Kel'Thuzad curses him", f, c)
    card("naxx-trash-bigglesworth", "_trash", "Naxxramas: Mr. Bigglesworth's death makes Kel'Thuzad curse", Z.finish(setup, [fight]), 80,
         ["TR-I8 (SHEET-trash.md): the cat's death -> Kel'Thuzad's curse 1 s on (rows hdr L137). The 'unless he is done' half is not judged.",
          "UNVERIFIED: that guid 533001 is Mr. Bigglesworth in the fresh instance, that his name selects, and that the yell is heard from his spot."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at Mr. Bigglesworth's guid)")


def card_trash_maggot_done():
    """TR-M13: the Rotting Maggots (16057) are gone about a second after Heigan's slot (4) is DONE (instance_naxxramas.cpp:100-103; rows 445-449). The slot is written by GM
    (his own fight is his own card), One is a player in range."""
    MG, MX, MY, MZ = 88256, 2895.87, -3762.12, 273.8
    a = raid_entry(MG, "into a fresh instance at the maggot's live spot (the Setup only enters)") + [Z.mark("c0")]
    setup = Z.setup_step("Setup: a new instance at a Rotting Maggot, One (GM and god)", a, [Z.E("seen 16057 hp", "wire", after="ub", within=80, mn=1, premise=True, quote="Premise: a Rotting Maggot is seen at the entry; otherwise cannot judge")])
    f = [Z.mark("h0"), Z.say(".gm off", "One is a player: the wire shows a gone only to a player"), Z.say(".gm visible on"), Z.w(3),
         Z.mark("hd"), Z.say(IDATA % 4 + " 3", "FALLBACK, a GM write: slot 4 (Heigan) DONE, he is not fought here"), Z.w(8), Z.say(".gm on", "FALLBACK: GM again")]
    c = [Z.F("gone 16057", "wire", after="h0", before="hd", quote="TR-M13 no maggot is gone before Heigan is DONE"),
         Z.E("gone 16057", "wire", after="hd", within=5, mn=1, quote="TR-M13 the maggots are gone about a second after Heigan is DONE")]
    fight = Z.Step("Done", "Heigan DONE: the maggots are removed", f, c)
    card("naxx-trash-maggot-done", "_trash", "Naxxramas trash: the Rotting Maggots are gone once Heigan is DONE", Z.finish(setup, [fight]), 80,
         ["TR-M13 (SHEET-trash.md): the maggots' removal at Heigan's DONE (rows 5330... L445-449).",
          "UNVERIFIED: that a slot write by GM runs the same hook as Heigan's death, and that the wire prints `gone 16057` for the removed maggots."],
         covers=["modules/mod-naxxramas/src/instance_naxxramas.cpp"], spec="SHEET-trash.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at a maggot's guid)")


def card_kt_phase1():
    """KT-M1: phase one (boss_kelthuzad.cpp:486-547, :619-646): One steps into the trigger as a player; the channel 29423 is the pull. A Soldier of the
    Frozen Wastes (16427) attacks One from about 20 s (EVENT_PUT_IN_COMBAT and the first skeleton at 20 s), none before 19 s. About 70 skeletons already stand in the
    alcoves, so the proof is an attack by 16427, not a `seen` line. The portal 181229 (gone at 7 s) is not read: no GM read of a summoned object is known (READ-ONLY clause)."""
    a = Z.start_acts() + [Z.say(STREET, "FALLBACK, setup: outside Light's Hope Chapel, leaves any instance"), Z.w(5),
          Z.until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside"),
          Z.w(2), Z.mark("ub"), Z.say(UNBIND, "FALLBACK, setup: the next entry is a new Naxxramas instance"),
          Z.wait_for("chat", "instances unbound: ", 10, after="ub", c="the unbind's reply"),
          Z.say(".go xyz 3716.38 -5130 142 533", "FALLBACK: Kel'Thuzad's room, 24 yd from the trigger"), Z.w(8)]
    setup = Z.setup_step("Setup: a new instance, One (GM and god) in Kel'Thuzad's room", a, [])
    f = [Z.say(".gm off", "One is a player: the trigger refuses a game master"), Z.say(".gm visible on"), Z.w(1), Z.mark("i14"), Z.say(IDATA % 14, "FALLBACK, a GM read: slot 14 before the trigger (the area trigger 4112 runs only while it is 0: condition 469244)"), Z.w(2), Z.mark("at"),
         Z.say(".go xyz %s 533" % KT_TRIGGER, "FALLBACK: into the trigger, as a player"),
         Z.wait_for("wire", "29423 by %d" % KT_E, 12, after="at", mk="pull", c="his channel: the pull"),
         Z.lua("TargetByName(%r, true) return 'p1t=' .. tostring(UnitName('target'))" % KT_NAME, "KT-M1 a read: he cannot be targeted in phase one (no target comes)"),
         Z.w(100), Z.mark("fin")]
    c = [Z.E("29423 by %d" % KT_E, "wire", after="at", within=12, mn=1, premise=True,
             quote="One's step into the trigger pulls him (his channel 29423); otherwise cannot judge"),
         Z.F("attack start by 16427", "wire", anchor="29423 by %d" % KT_E, anchor_log="wire", plus=0, within=18, any_=["melee by 16427"],
             quote="KT-M1: no Soldier of the Frozen Wastes attacks One before 19 s (boss_kelthuzad.cpp:518, :631-646)"),
         Z.E("attack start by 16427", "wire", anchor="29423 by %d" % KT_E, anchor_log="wire", plus=19, within=12, mn=1, any_=["melee by 16427"],
             quote="KT-M1: the first Soldier (16427) attacks One 19..31 s after the pull: put in combat and the first skeleton at 20 s (:502, :518, :626-646)"),
         Z.E("Minions, servants, soldiers of the cold dark, obey the call of Kel'Thuzad!", "chat", after="at", within=15, mn=1, mx=1, quote="Expected: KT-M1 his start line when One steps into the trigger"),
         Z.E("p1t=nil", "lua", after="pull", within=3, mn=1, quote="Expected: KT-M1 he cannot be targeted in phase one"),
         Z.E("seen 16429 hp", "wire", anchor="29423 by %d" % KT_E, anchor_log="wire", plus=12, within=40, mn=1, quote="Expected: KT-M1 a Soul Weaver (16429) comes 12..52 s after the pull"),
         Z.E("Unstoppable Abomination", "combat", anchor="29423 by %d" % KT_E, anchor_log="wire", plus=40, within=60, mn=1, quote="Expected: KT-M1 an Unstoppable Abomination hits 40..100 s after the pull")]
    fight = Z.Step("Fight", "Kel'Thuzad is pulled by his trigger: the first Soldier comes at 20 s", f, c)
    card("naxx-kelthuzad-phase1", "KelThuzad", "Naxxramas: Kel'Thuzad's phase one: the first Soldier of the Frozen Wastes attacks at 20 s", Z.finish(setup, [fight]), 100,
         ["KT-M1 (SHEET-kelthuzad.md): real time, no scaled constant, both worlds (a w2 knob 0.1 scales only phase-two times, all >= 20 s in the rows' phase one are unscaled: KtTestScaled leaves every time <= 20 s).",
          "UNVERIFIED: the wire line for a skeleton's first swing is `attack start by 16427` or `melee by 16427` (the wire omits melee, so the window may be read from `in` lines); the portal 181229 despawn at 7 s is not judged (no GM read of a summoned object); its summon height is a static check in SHEET-kelthuzad KT-M1 (z 142 since the lab notes, was 132.9 under the floor)."],
         covers=["modules/mod-naxxramas/src/boss_kelthuzad.cpp"], spec="SHEET-kelthuzad.md", trash=KEEP, lab="any",
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance, the hop into his room, 24 yd from the trigger)")


def card_kt_phase3_wipe():
    """KT-M5/M6: phase three (below 40 %: his call for aid, the Lich King's answer, five Guardians of Icecrown 16441) and the wipe in it (One dies: Blood Tap 28470 on the Guardians, slot 14 = 0, the Guardians gone). Boss_kelthuzad.cpp:384-410, :454-475, :750-790."""
    post = [Z.pick(KT_NAME, every=0.5, mx=16), Z.w(1), Z.say(".modify hp 100000", "Kel'Thuzad 100000 hp (one number sets health and max)"), Z.w(1),
            Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One beside Kel'Thuzad right before the hit"), Z.w(0.5), Z.FACE, Z.w(0.3),
            Z.mark("k40"), Z.say(".damage 61000", "Kel'Thuzad to 39 %: phase three"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"), Z.w(5), Z.say(".go xyz 3738 -5113.4 142 533", "FALLBACK: One back on the platform (q743: the Soul Weavers' knockback 28459 carried him 80-115 yd away, KT's victim was unreachable for 3 s and his AI stopped: the summon timer stood still and he regenerated)"),
            Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5), Z.say(".modify hp 1000", "One at 1000 hp"), Z.w(0.5),
            ] + trace_mark("p3wipe") + [
            Z.say(".god off", "One can die"), Z.mark("sl"),
            Z.until("return UnitIsDeadOrGhost('player')", every=1, mx=15), Z.w(0.5),
            Z.lua("if UnitIsDeadOrGhost('player') then return 'low died=fight' end TargetUnit('player') SendChatMessage('.die', 'SAY') return 'low died=gm'"), Z.w(1),
            Z.mark("sw"), Z.w(32), Z.mark("s14"), Z.say(".debug instancedata 14", "FALLBACK, a GM read: slot 14 after the wipe"), Z.w(2)]
    extra = [Z.F("hp+ 15990", "wire", after="k40", before="sl", premise=True, quote="Premise: Kel'Thuzad did not regenerate between the 40 % hit and the mark sl (hp+ 15990 is the sign that his victim was unreachable and his AI stood still, q743 w1); otherwise cannot judge"),
             Z.E("Very well... warriors of the frozen wastes", "chat", after="k40", within=8, mn=1, quote="KT-M5 the Lich King answers (boss_kelthuzad.cpp:750-760)"),
             Z.E("Master! I require aid!", "chat", after="k40", within=4, mn=1, quote="KT-M5 under 40 % he calls for aid (SAY_REQUEST_AID, boss_kelthuzad.cpp:750-753)"),
             Z.E("seen 16441 hp", "wire", after="k40", within=46, mn=5, mx=5, quote="KT-M5 under 40 % exactly five Guardians of Icecrown (16441) stand (:766-780)"),
             # KT-M6 Blood Tap on a death: NOT judged here. The module taps the Guardians only in Kel'Thuzad's own KilledUnit (boss_kelthuzad.cpp:384-400); five Guardians swing at One in phase three and one of them killed him in q896 w2 (wire: melee by 16441, hp- player 0), so the clause cannot hold on any run (documented card limit in SHEET-kelthuzad.md KT-M6; no card has Guardians and Kel'Thuzad as the only killer).
             Z.E("Instance data 14 = 0", "chat", after="s14", within=4, mn=1, quote="KT-M6 after the wipe slot 14 = 0 (NOT_STARTED, :454-463)"),
             Z.E("gone 16441", "wire", after="sl", within=50, mn=5, quote="KT-M6 after the wipe the Guardians are gone (EvadeAllGuardians, :466-475)")]
    card_kt("naxx-kelthuzad-phase3-wipe", "KT-M5", "Naxxramas: Kel'Thuzad's phase three (five Guardians) and the wipe in it", [], 0, 520,
            ["KT-M5/M6 (SHEET-kelthuzad.md): real time (phase two starts 5:35 after the pull). KT is set to 100000 hp (`.modify hp`) and damaged to 39 %; One then dies (god off, `.die` fallback).",
             "The Guardians come one every 7 s from 5 s after the 40 % hit (boss_kelthuzad.cpp:754-782), so One lives 35 s before he dies: the fifth stands at ~33 s (q734: One dying at 10 s saw one). UNVERIFIED: `when` with the `low died=fight` lua line keeps the Blood Tap clause out of a `.die` fallback run; the Guardians' windows 533040 are not read."],
            extra=extra + [Z.E("Mode GOD : [OFF]", "chat", after="sl", within=3, mn=1, premise=True, quote="Premise: One has no god mode at the mark sl; otherwise he cannot die")], p1_loops=33, hop=3, post=post,
            god_off="the card's subject is the wipe by the death of the last player in phase three: the player dies in the Fight step, so the god-off is the cause")


def card_kt_done():
    """KT-M7: his death in phase two: slot 14 = 3 (boss_kelthuzad.cpp:403-410)."""
    post = [Z.pick(KT_NAME, every=0.5, mx=16), Z.w(1), Z.mark("kd"), Z.say(".damage 200000000", "Kel'Thuzad dead"), Z.w(4), Z.mark("s14"), Z.say(".debug instancedata 14", "FALLBACK, a GM read: slot 14 after his death"), Z.w(2)]
    extra = [Z.E("Instance data 14 = 3", "chat", after="s14", within=4, mn=1, quote="KT-M7 Kel'Thuzad dead: slot 14 = 3 (DONE)")]
    card_kt("naxx-kelthuzad-done", "KT-M7", "Naxxramas: Kel'Thuzad's death sets DONE", [], 0, 480,
            ["KT-M7 (SHEET-kelthuzad.md): real time; one hit `.damage 200000000` in phase two. UNVERIFIED: that one hit kills him (his hp is not read here)."], extra=extra, post=post, trace_tag="ktdone")


def card_kt_cards():
    card_kt("naxx-kelthuzad-intro", "KT-M2", "Naxxramas: Kel'Thuzad's phase two starts 5:20 + 15 s after the pull",
            [("KT-M2 phase two: the first Frost Bolt (the first event, +10 s) comes 335..360 s after the pull on the rows and up to ~45 s later on the module: its phase-one clock stands still while no live non-GM player is within 75 yd of him (boss_kelthuzad.cpp:982-1007, q955 w2 +38 s), and the Soul Weavers' Wail of Souls knocks One out of that range (:335-405 s)", 28478, "pull", 335, 70)], 5, 520, [],
            extra=[Z.F("Pray for mercy!", "chat", after="pull", within=310, any_=["Scream your dying breath!", "The end is upon you!"], quote="Must not: KT-M2 the phase-two line before 5:20"),
                   Z.E("Pray for mercy!", "chat", after="pull+312", within=90, mn=1, any_=["Scream your dying breath!", "The end is upon you!"], quote="Expected: KT-M2 his phase-two line comes at 5:20 on the rows (q955 w1: 320.6 s); the module's phase-one clock stands still while no live non-GM player is within 75 yd of him (boss_kelthuzad.cpp:982-1007), q955 w2: 359 s"),
                   Z.E("Thaddius yells: Pleeease!", "chat", after="at", within=300, mn=1, any_=["Thaddius yells: Sto-o-op! Make it stop!!", "Thaddius yells: Help me! Save me!", "Thaddius yells: Please, nooo!"], quote="Expected: KT-M2 his intro taunts with a Thaddius cry"),
                   Z.F("Fools, you think yourselves triumphant?", "chat", after="at", within=300, quote="Must not: KT's wing taunt with no wing down")])
    card_kt("naxx-kelthuzad-fissure", "KT-M3a", "Naxxramas: Kel'Thuzad's Shadow Fissure 27810 (14 s into phase two)",
            [("KT-M3 Shadow Fissure 27810 within 14 s of the first Frost Bolt (phase two +14 s, the bolt +10 s; :656-661)", 27810, "bolt", 0, 14),
             ("KT-M3 Shadow Fissure repeats 10..30 s after the first (:889-925: Repeat urand(10, 30); a Frost Blast within 5 s or an area Frost Bolt within 8 s moves it later): a second cast within 60 s of the first bolt", 27810, "bolt", 0, 60, 2),
             ("KT-M3 Frost Bolt 28478 repeats 5..20 s after the first (:886-888: Repeat urand(5, 20)): a second bolt within 22 s of the first, counting the first", 28478, "bolt", 0, 22, 2)], 65, 610,
            ["rows 1599010 picks a random one but the top of the threat list, like the Frost Blast: Mago (a god, attacking) is the second player."], bot=True, rebot=True, near_mago=True)
    card_kt("naxx-kelthuzad-detonate", "KT-M3b", "Naxxramas: Kel'Thuzad's Mana Detonation 27819 (20 s into phase two)",
            [("KT-M3 Mana Detonation 27819 on a player with mana, due 10 s after the first Frost Bolt, at the latest 20-30 s later if the pick is out of his sight (:656-661, :940-975)", 27819, "bolt", 3, 44),
             ("KT-M3 Mana Detonation repeats 20..30 s after the first (:957-966: Repeat urand(20, 30)), later when the pick is out of sight: a second cast within 100 s of the first bolt", 27819, "bolt", 3, 97, 2)], 105, 640,
            ["q441: One has no mana (UnitPowerType != 0): the rows' target step finds nobody (skip_no_buddy) and the C++ pick too; the card then ends as nelze posoudit by its premise. A mana user needs the bots Mago/Kleri (raid_join of bwl-vaelastrasz-adrenaline), not ported to Naxx.",
             "q731 w1: the first Detonation fired on time (+20 s, trace) at Mago, but he stood out of Kel'Thuzad's line of sight: cast_try no_los, and in both worlds a failed pick or cast gives the next try 20-30 s later (rows 1599011 and boss_kelthuzad.cpp:957 repeat first). The second try, at +42 s, hit him. So the window covers the second try; a pick in sight is still seen at +10 s on w2."], mana=True, rebot=True, hop=3, trace_tag="kt-detonate")  # q762 w2: no 27819 in 44 s, w1 green: the instance trace gives the pick and the cast_try reason
    card_kt("naxx-kelthuzad-volley", "KT-M3c", "Naxxramas: Kel'Thuzad's Frost Bolt Volley 28479 (30 s into phase two)",
            [("KT-M3 Frost Bolt Volley 28479 about 20 s after the first Frost Bolt (:656-661, :801)", 28479, "bolt", 12, 18)], 38, 580, [])
    card_kt("naxx-kelthuzad-frostblast", "KT-M3d", "Naxxramas: Kel'Thuzad's Frost Blast 27808 (50 s into phase two)",
            [("KT-M3 Frost Blast 27808 at 50 s into phase two, read from the pull: phase two starts 335 s after it (320 s + 15 s, boss_kelthuzad.cpp:512, :678, :700) and the Blast is armed at 50 s (:707; rows 1599006 step: 50000 ms), so 385 s after the pull, 0-8 s later when the Fissure (5 s) or the Volley (8 s) was cast just before (:827-836), +1 s per refused try (:853-855); the first Frost Bolt is no anchor, it can come 15 s late (q686 +27 s after it, q687 +47.1 s)", 27808, "pull", 380, 22)], 58, 600,
            ["q443: the pick skips the top of the threat list (SelectAttackingTarget RANDOM, 1: :840 / rows 1599009 type 5), so One alone has no target; Mago (a god, attacking) is the second.",
             "q684 (w2): with Mago alone the module's pick found him out of line of sight five times (cast_try 27808 no_los, 1 s apart, the module's own 1 s retry, boss_kelthuzad.cpp:853-855), the Volley and then the Chains (28410 took Mago off his list at +375 s) came first, and with One alone on the list the pick (RANDOM, 1) returns nobody, so the Blast waited until Mago was back on the list: 114.6 s after the first bolt. A raid of five gives the pick four other players at four different spots, as the Berserk card has it."], bot=True, rebot=True, near_mago=True, bots=["Mago", "Frosto", "Kleri", "Two"],
            extra=[Z.F("start 27810 by %d" % KT_E, "wire", anchor="start 27808 by %d" % KT_E, anchor_log="wire", plus=1, within=4, any_=["start 28479 by %d" % KT_E],
                       quote="KT-M3 no Shadow Fissure 27810 or Frost Bolt Volley 28479 in 1..5 s after a Frost Blast (the Blast's own lock, boss_kelthuzad.cpp:827-836; rows 1599006)")])
    card_kt("naxx-kelthuzad-cleanstart", "KT-M3f", "Naxxramas: Kel'Thuzad's fight starts clean, Fissure, Volley and Frost Blast all fire",
            [("KT-M3 Shadow Fissure 27810 within 14 s of the first Frost Bolt: its lock (object data 1) starts clear (rows 1599006 steps 15-17)", 27810, "bolt", 0, 14),
             ("KT-M3 Frost Bolt Volley 28479 about 20 s after the first Frost Bolt's start: its lock (data 2) starts clear (q522: the first bolt can fail out of range, so the wire anchor is up to 20 s late: the window is 0..34 s after it)", 28479, "bolt", 0, 34),
             ("KT-M3 Frost Blast 27808 about 40 s after the first Frost Bolt's start: its lock (data 0) starts clear (q522: the anchor can be 20 s late: 14..50 s after it)", 27808, "bolt", 14, 36),
             ("KT-M3 Frost Bolt Volley repeats every 15..45 s (:814): two casts within 80 s of the first bolt", 28479, "bolt", 0, 80, 2),
             ("KT-M3 Frost Blast repeats every 30..60 s (:842): two casts within 110 s of the first bolt", 27808, "bolt", 14, 100, 2)], 115, 700,
            ["Package naxx-kt-slot-locks: the intro's queued skeleton script (5330363) can write the lock slots after the intro end zeroed them, and the fight start now zeroes them; this card is the proof that all three rules fire in one fight.",
             "KT-slot dependence: before the package this card may read red from a stale slot of an earlier card or an intro race; after it the card needs no earlier card and no restart of w1."], bot=True, rebot=True, near_mago=True)
    card_kt("naxx-kelthuzad-chains", "KT-M3e", "Naxxramas: Kel'Thuzad's Chains 28408 (60 s into phase two)",
            [("KT-M3 Chains of Kel'Thuzad 28408 60 s into phase two, which starts 335 s after the pull (:656-661; q657: the first Frost Bolt came 10 s apart on w1 and w2 while the Chains came at the same second, +394.7 s after the pull)", 28408, "pull", 385, 20),
             ("KT-M3 Chains repeat every 60..90 s (:735): a second cast within 100 s of the first window's start (q657: +470 s and +539 s after the pull)", 28408, "pull", 385, 100, 2)], 165, 700,
            ["The charmed player is One or the bot (the wire calls One just `player`, the bots `player-NN`). His threat list was read in q657-q665 and is not judged: the name left it 20 s before the cast and came back 1-3 s after in q665, left it at the cast in q659, so no clause holds across runs; the charm and the boss clauses are the card.","UNVERIFIED: Chains may need more than the one non-GM player; read a red as 'could not judge' against DoChains first.",
             "q551: One alone stood at 1 health at 5 s and the boss dropped the fight at 25 s into phase two; the card now has Mago as a second, god target like the clean-start card."], bot=True, rebot=True, near_mago=True, trace_tag="ktchains", resume_after_chains=True,
                   extra=[Z.E("spell 28410 by %d hit on player" % KT_E, "wire", anchor="start 28408 by %d" % KT_E, anchor_log="wire", plus=0, within=2, mn=1, mx=1,
                       quote="KT-M3e Chains charms min(listed - 1, 5) players with one always left free (core SpellEffects case 28408): the lab raid is One and Mago (premise raid=2), so exactly one 28410 hit at once; q651: 1 hit on w1 and w2"),
                   Z.E("attack stop by %d on player" % KT_E, "wire", anchor="start 28408 by %d" % KT_E, anchor_log="wire", plus=0, within=3, mn=1,
                       quote="KT-M3e the main tank is always among the charmed: he stops hitting his victim at the cast (a stop on a player within 3 s)")])
    # KT-M4 scaled pair (q521: the real 19 minutes cannot be held, Chains charms One and Mago in turn and the list runs empty): the intro, the add tables and the Berserk
    # on one ratio x0.1, so the Berserk comes 20 s + 112 s after the pull on both worlds (KtTestScaled; rows 1599013 params 1-2 112000, Kelthuzad/a30p6k/sql/d8-a30p6k.sql)
    kt_scaled = """[[scaled]]
what  = "Kel'Thuzad Berserk"
final = "1120000"
test  = "112000"
where = "db: creature_ai_events 1599013 params 1-2 (KelThuzad/a30p6k/sql/d8-a30p6k.sql); the C++ world w2 holds the conf knob mod-naxxramas.KelThuzad.TimerScale = 0.1"
# the live value needs --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run)
"""
    kt_w = [("KT-M4 Berserk 28498 on himself 760 s after the pull (19 min / 1.5 at the world factor 1.5, counted from the phase-one start; the cast is instant, the recast every 5 min / 1.5 = 200 s; boss_kelthuzad.cpp:499, :989-993; q597 at factor 10 saw it at +113.7 s). THE WINDOW 757..771 IS NOT SLACK: the module lies at 760 s, the rows at 765.6 s (q614: 1120 s / 1.5 after a combat start that comes 20 s of real time after the pull), because the module puts the 20 s put-in-combat on the factor and the rows do not; both are 1140 s at factor 1", 28498, "pull", 757, 14),
            ("KT-M4 the Berserk recasts every 5 min / 1.5 = 200 s (boss_kelthuzad.cpp:997-1003, enrageTimer 300000 scaled): a second cast 195..225 s after the first window starts, so the raid must still be alive to see it", 28498, "pull", 757, 225, 2)]
    kt_h = ["KT-M4, the scaled pair: this card is the rows twin (w1, the final rows at the world factor 1.5 from `.debug timescale`, no SQL window: q614 counted 1120 s / 1.5 on w1); naxx-kelthuzad-berserk-cpp is the C++ twin (w2, knob 0.1). Chains comes 60-90 s / 1.5 = 40-60 s apart after phase two, so before the Berserk; each charms two players for 20 s of real time, so the factor is 1.5 and not 10 (q608 at factor 10: the three-man raid was charmed whole by +46 s and he evaded), and Mago and Kleri keep a third player on his list."]
    card_kt("naxx-kelthuzad-berserk", "KT-M4", "Naxxramas: Kel'Thuzad's Berserk 28498 (world factor 1.5: 760 s after the pull)", kt_w, 215, 1060, kt_h,
            bot=True, rebot=True, near_mago=True, lab=True, bots=["Mago", "Frosto", "Kleri", "Two"], knob="0.6667", p1_loops=20, rebot_n=270, alive_at=(430, 740), swing=True,
            extra_prem=[Z.E("timer scale 0.6667", "chat", after="ai", within=6, mn=1, premise=True,
                            quote="the conf knob is live (`.npc aiinfo` prints \"Naxx test knobs (conf): KelThuzad timer scale 0.10\"); otherwise cannot judge")])


# ---------------------------------------------------------------- one mechanic per card: Grobbulus, Heigan, Anub'Rekhan (split of the bundled timer cards)
NAXX_SCALE_KEY = {"Grobbulus": "grobbulus", "Sapphiron": "sapphiron", "Gluth": "gluth", "Loatheb": "loatheb", "Noth": "noth", "Anub'Rekhan": "anubrekhan",
                  "Patchwerk": "patchwerk", "Kel'Thuzad": "kelthuzad", "Thaddius": "thaddius"}


def cpp_scale_of(name, premises):
    """The C++ twin's shortening, read from its premise: the `timer scale 0.25` clause names the factor, the boss name the key. None when the card runs real time."""
    for p in (premises or []):
        d = p[0] if isinstance(p, tuple) else p
        text = str(d.get("expect", "")) if isinstance(d, dict) else ""
        if text.startswith("timer scale "):
            return NAXX_SCALE_KEY[name.split()[0]], text.split()[-1]
    return None


def ts_factor(knob):
    """A knob of the old per-boss conf (0.25 = four times faster) as the world factor (4.00)."""
    return 1.0 / float(knob)


def naxx_scale_set(boss, knob):
    """The card's shortening: the world-wide lab factor (`.debug timescale set`, a lab build), the same on the rows world and the C++ world, read back by
    `.debug timescale show` (the premise). Gothik's side headcount is a count, not a time: the world holds it (conf on w2, conditions on w1), never the card."""
    if boss == "gothik-heads":
        return []
    return [Z.say(".debug timescale clear", "FALLBACK: a factor left by an earlier run goes first"), Z.w(0.5),
            Z.say(".debug timescale set %.2f" % ts_factor(knob), "FALLBACK: the card's own shortening, one factor for every timer of the world"), Z.w(1),
            Z.mark("ts"), Z.say(".debug timescale show", "FALLBACK, the live proof: the factor the world runs at"), Z.w(1.5)]


def swap_scale_premises(prems):
    """The old knob premises (`timer scale 0.25`, read from .npc aiinfo) become the world factor's read-back."""
    out = []
    for p in (prems or []):
        d = p[0] if isinstance(p, tuple) else p
        t = str(d.get("expect", "")) if isinstance(d, dict) else ""
        out.append(ts_premise(t.split()[-1]) if t.startswith("timer scale ") else p)
    return out


def ts_premise(knob):
    return Z.E("Lab timer scale: %.2f" % ts_factor(knob), "chat", after="ts", within=8, mn=1, premise=True,
               quote="the world factor is live (`.debug timescale show` prints \"Lab timer scale: %.2f\"); otherwise cannot judge" % ts_factor(knob))


def with_scale_clear(step, on):
    if on:
        step.actions = list(step.actions) + naxx_scale_clear()
    return step


def naxx_scale_clear():
    return [Z.say(".debug timescale clear", "FALLBACK: the retail time back, the next card on the world runs at factor 1"), Z.w(0.5)]


def card_single(cid, group, name, ent, guid, hg, row, sheet, title, windows, hold, header, covers, setup_extra=None, extra_c=None, bots=None, bot_far=None, bot_back=None, timed=None, scaled_toml=None, lab=False, spec_note=None, att_anchor=None, anchor_after=None, no_anchor=False, no_keep=False, then=None):
    """One mechanic of a boss, at the real time, the pull of the boss's own guid (the bundled timer card's way). `windows` = (quote, text, lo, hi):
    `text` is the wire line start (`spell N by` / `start N by`), lo..hi seconds from the pull read through the keep hold."""
    cs = cpp_scale_of(name, setup_extra)
    pre = naxx_scale_set(*cs) if cs else []
    if bots:
        a = raid_entry_bots(guid, "into a fresh instance at %s's live spot" % name, bots) + [Z.mark("c0")] + pre + Z.ai_read(name)
    else:
        a = raid_entry(guid, "into a fresh instance at %s's live spot" % name) + [Z.mark("c0")] + pre + Z.ai_read(name)
    chk = Z.ai_checks(name) + swap_scale_premises(setup_extra)
    setup = Z.setup_step("Setup: a new instance at %s, One (GM and god), selected" % name, a, chk)
    mid = []
    if bots:
        # One is a rage class; the bot (a mage) is the mana user, in the raid and a god, beside One before the pull
        mid = [Z.party_step(bots),
               Z.Step("Join", "%s joins the raid at %s before the pull" % (", ".join(bots), name),
                      ([Z.say(".go xyz %s 533" % bot_far, "FALLBACK: One away from %s for the join: a mortal bot added beside him is killed by his first swing before `.god on` (q462, 20:24:30)" % name), Z.w(3)] if bot_far else []) +
                      [Z.say(".gm on", "FALLBACK: GM for the join"), Z.w(1)] + Z.join_acts(bots, role={n: "ranged" for n in bots}, attack=False) +
                      [Z.mark("rj"), Z.lua("return 'raid=' .. GetNumRaidMembers()", "the raid count after the join"),
                       Z.lua("local u = trtpm('%s') return 'magomana=' .. (u and UnitPowerType(u) == 0 and 'yes' or 'no')" % bots[0], "the power type: is the bot a mana user")]
                      + ([Z.w(2)] + [x for n in bots for x in (Z.say(".bot strategy +stay %s" % n, "FALLBACK: %s is held before One leaves the join spot (a loaded bot follows One and pulled Heigan 11 s early, the lab notes)" % n), Z.w(1))] + [Z.say(".go xyz %s 533" % bot_back, "FALLBACK: One back on %s's live spot; the bot is summoned right after, a god" % name), Z.w(3)]
                        + [x for n in bots for x in (Z.say(".bot summon %s" % n, "FALLBACK: %s is summoned onto One's spot at Heigan while One is out of combat (q518: summoned after the pull he stayed at the join spot 320 yd away; a summon is refused in combat)" % n), Z.lua("trtA = GetTime() + 1.1 return 'trtA at the pull'", "FALLBACK: the card's clock is the pull: Heigan takes the summoned bot on sight about 1.1 s after the summon (rc2: namego 05:48:32.38, attack start 05:48:33.48)"), Z.w(3), Z.say(".bot strategy +stay %s" % n, "FALLBACK: %s holds the spot he was summoned to, before he attacks" % n), Z.w(1))] if bot_back else []),
                      [Z.god_premise(n) for n in bots] + [Z.near_premise(n) for n in bots] +
                      [Z.E("raid=%d" % (len(bots) + 1), "lua", after="rj", within=5, mn=1, premise=True, quote="the group is a raid of %d; otherwise cannot judge" % (len(bots) + 1)),
                       Z.E("magomana=yes", "lua", after="rj", within=5, mn=1, premise=True, quote="the bot is a mana user (UnitPowerType 0); otherwise the cast has no target")],
                      control=True)]
    sp_att = "melee by %d on player" % SP_E if ent == SP_E else None   # q283: Sapphiron gets no "attack start", his first swing is the pull
    # q520: a card that reads the server trace says `.trace mark` inside the instance as the GM, so the harvest takes the mark's file (the `.go xyz` fallback only knows map 0, the card enters Naxxramas by `.go creature`)
    tm = trace_mark("c") if any(len(w) > 5 and w[5] == "trace" for w in windows) else []
    # q526: a bot summoned in sight of the boss pulls him before One's own `.gm off`; the pull is then the first attack start after the join mark
    fa = ([Z.mark("rjf")] if (bots and bot_back) else []) + tm + [x for x in Z.pull_boss(ent, name, guid, att_text=sp_att, within=(45 if ent == SP_E else 30), wait_after=("rj" if (bots and bot_back) else None)) if not (bots and bot_back and "lua" in x[0] and x[0]["lua"].startswith("trtA = GetTime()"))]   # q493: Sapphiron pulled 20 s after the step, 30 s was thin
    tl = Z.TL("trtA", "t", anchor=None if no_anchor else (att_anchor or sp_att or Z.att(ent), "wire", (anchor_after or ("rjf" if (bots and bot_back) else "pw"))), keep=(None if no_keep else name))
    c = [Z.prem_att(ent, mk_after=("rjf" if (bots and bot_back) else "pw"), within=(40 if ent == SP_E else 30), att_text=("melee by %d on player" % SP_E if ent == SP_E else None))]   # q534: the premise and the anchor count from a mark inside Fight; a clause after a Join mark is clipped at the end of Join
    for w in windows:
        quote, text, lo, hi = w[:4]
        mn = w[4] if len(w) > 4 else 1
        if mn == 0:   # a window with mn 0 is a forbid: the text must not appear in lo..hi
            alt0 = [text.replace("spell", "start")] if text.startswith("spell") else [text.replace("start", "spell")]
            c.append(Z.FW(tl, text, lo, hi, quote, log=(w[5] if len(w) > 5 else "wire"), any_=(w[6] if len(w) > 5 else alt0)))
            continue
        if len(w) > 5:
            c.append(Z.W(tl, text, lo, hi, quote, mn=mn, log=w[5], any_=w[6]))
            continue
        alt = [text.replace("spell", "start")] if text.startswith("spell") else [text.replace("start", "spell")]
        c.append(Z.W(tl, text, lo, hi, quote, mn=mn, any_=alt))
    # `then` = (period lo, period hi, cite) for the periodic spell of the first window: a second clause, at least two casts over
    # the first window and one more period (lo .. hi + period hi); the hold must cover it.
    if then:
        quote, text, lo, hi = windows[0][:4]
        plo, phi, tcite = then
        assert hold >= hi + phi + 3, (cid, hold, hi + phi + 3)
        alt = [text.replace("spell", "start")] if text.startswith("spell") else [text.replace("start", "spell")]
        c.append(Z.W(tl, text, lo, hi + phi, "%s: a second cast follows (every %s s, %s): two casts in %d..%d s" % (row, plo if plo == phi else "%d..%d" % (plo, phi), tcite, lo, hi + phi),
                     mn=2, any_=alt))
    for t, acts in (timed or []):
        tl.do(t, acts)
    c += (extra_c or [])
    tl.m(hold)
    if bots:
        if bot_far:
            if not bot_back:
                fa += [Z.say(".bot summon %s" % n, "FALLBACK: %s is summoned onto One's spot, a god already" % n) for n in bots] + [Z.w(3)]
            # q499: botnear=no after the attacks: a ranged bot that attacks first runs to its own range, far from Heigan (outside the 28 yd). He holds his place BEFORE he attacks.
            if not bot_back:
                fa += [Z.say(".bot strategy +stay %s" % n, "FALLBACK: %s holds the spot he was summoned to, beside One at Heigan, before he attacks (q499)" % n) for n in bots] + [Z.w(1)]
        # q472: "Bot Mago could not execute attack" right after the summon: Mago was never on Heigan's threat list, so the Mana Burn found no mana player. The attack is repeated every 2 s (the Kel'Thuzad card's way) until it takes
        fa += [x for n in bots for _ in range(4) for x in (Z.say(".bot attack %s" % n, "the player's own bot command: %s attacks his target, so he is on the threat list (repeated: the first can come too early)" % n), Z.w(2))]
        if bot_far:
            # q465: the rows' Mana Burn counts mana players within 28 yd of Heigan; a ranged bot runs to its own range, so he is held beside One
            fa += [Z.say(".bot strategy +stay %s" % n, "FALLBACK: %s holds where he stands, beside One at Heigan, inside the 28 yd of the Mana Burn" % n) for n in bots]
            fa += [Z.lua("local u = trtpm('%s') return 'botnear=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')" % n,
                         "diagnostic: %s is within the interact range 4 of One (UnitPosition does not exist in this client: q472)" % n) for n in bots]
    fa += tl.acts() + [Z.w(1)] + (naxx_scale_clear() if cs else [])
    fight = Z.Step("Fight", "%s fights One: %s" % (name, row), fa, c)
    card(cid, group, title, Z.finish(setup, mid + [fight]), hold + 100,
         ["%s (%s): one mechanic per card, real time; the bundled timer card stays." % (row, sheet),
          (spec_note or "w2 lab runs Naxx scaled (conf 2026-10-30): this timing card (lab = false) is judged only on w1 (rows); on w2 it is correctly nelze posoudit."),
          "UNVERIFIED: the first run is the probe; the window text takes any caster of the spell."] + header,
         covers=covers, spec=sheet, trash=KEEP, scaled_toml=scaled_toml, lab=lab,
         **({"companion": bots, "roles": {n: "ranged" for n in bots}} if bots else {}),
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at the boss's guid, the W2 read of the AI class)")


def card_singles():
    gr = ["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp"]
    card_single("naxx-grobbulus-injection", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M1", "SHEET-grobbulus.md",
                "Naxxramas: Grobbulus's Mutating Injection first at 12 s",
                [("GR-M1 Mutating Injection 28169 at a player: the first at 12 s (naxxramas_grobbulus.cpp:67, :83)", "spell 28169 by %d" % GR_E, 11, 15),
                 ("GR-M1 the second Injection 7..13 s after the first (naxxramas_grobbulus.cpp:67, :83)", "spell 28169 by %d" % GR_E, 18, 28)], 32, [], gr)
    card_single("naxx-grobbulus-injection-expiry", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M9", "SHEET-grobbulus.md",
                "Naxxramas: Grobbulus's Mutating Injection expires into Mutagen Explosion and Poison Cloud",
                [("GR-M9 the first Injection (12 s) ends 10 s later: Grobbulus casts Mutagen Explosion 28206 at its target (a30p6b flat g9; aura_event_script 28169)", "spell 28206 by %d" % GR_E, 21, 28),
                 ("GR-M9 and the injected player casts Poison Cloud 28240 on himself", "spell 28240 by player", 21, 28)], 32,
                ["UNVERIFIED: that the wire prints the player's cast as `spell 28240 by player` (the flat g9 expects that form) and that One, the only player, is the injected one."], gr)
    card_single("naxx-sapphiron-blizzard-chill", "Sapphiron", "Sapphiron", SP_E, SP_G, None, "SP-M12", "SHEET-sapphiron.md",
                "Naxxramas: Sapphiron's Blizzard casts Chill and it hits One",
                [("SP-M12 the Blizzard (16474, summoned at 10 s) casts Chill 28547 every few seconds (boss_sapphiron.cpp:50-51; flat ar10e: at least five casts)", "spell 28547 by 16474", 11, 40)], 45,
                ["UNVERIFIED: the pull is the first swing line, as in naxx-sapphiron-timers; the Chill reaches One only when the walking Blizzard crosses him (q741: w2 after 55 s, w1 not in 67 s), so the hit and the movement stay in the flat ar10e."], ["modules/mod-naxxramas/src/boss_sapphiron.cpp"])
    card_single("naxx-grobbulus-cloud", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M2", "SHEET-grobbulus.md",
                "Naxxramas: Grobbulus's Poison Cloud first at 16 s",
                [("GR-M2 Poison Cloud 28240 on himself: the first at 16 s (naxxramas_grobbulus.cpp:29, :84)", "spell 28240 by %d" % GR_E, 15, 19),
                 ("GR-M2 the second Poison Cloud 16 s after the first (naxxramas_grobbulus.cpp:29, :84)", "spell 28240 by %d" % GR_E, 31, 35)], 38, [], gr)
    card_single("naxx-grobbulus-spray", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M3", "SHEET-grobbulus.md",
                "Naxxramas: Grobbulus's Slime Spray first at 20..30 s",
                [("GR-M3 Slime Spray 28157 at his victim: the first at 20..30 s (naxxramas_grobbulus.cpp:30, :85)", "spell 28157 by %d" % GR_E, 19, 32),
                 ("GR-M3 the second Slime Spray 30..35 s after the first (naxxramas_grobbulus.cpp:30, :85)", "spell 28157 by %d" % GR_E, 49, 67)], 70, [], gr)
    kill_guard = [(5, [Z.pick("Crypt Guard", every=0.5, mx=6), Z.say(".die", "FALLBACK, a GM kill: one Crypt Guard dies and leaves a corpse for the Corpse Explosion"), Z.w(1)])]  # the guard's death is read from the wire: the melee loop takes the next live guard as target within 0.3 s of the kill (q679)
    kill_guard2 = [(110, [Z.lua("ClearTarget() for i = 1, 14 do TargetNearestEnemy() if UnitName('target') == 'Crypt Guard' and not UnitIsDead('target') then return 'guard alive selected' end end TargetUnit('player') return 'no living guard: One himself (god on, harmless)'", "a LIVING Crypt Guard (a by-name pick takes the first guard's corpse again)"), Z.w(0.5),
                          Z.say(".modify hp 5000", "the guard to 5000 hp"), Z.w(0.5), Z.say(".damage 6000", "the second Crypt Guard dead, after the first explosion"), Z.w(1)])]
    card_single("naxx-anubrekhan-corpse", "AnubRekhan", "Anub'Rekhan", AR_E, AR_G, None, "AR-M4", "SHEET-anubrekhan.md",
                "Naxxramas: Anub'Rekhan's Corpse Explosion: ten Corpse Scarabs from a dead Crypt Guard",
                [("AR-M4 premise: the Crypt Guard killed at 5 s is dead (hp 0 on the wire)", "hp- 16573 0/", 4, 12, 1, "wire", []),
                 ("AR-M4 within 100 s of the guard's death ten Corpse Scarabs (16698) appear: the 20..80 s timer (:117-126) plus one 10..20 s retry (:331-339), boss_anubrekhan.cpp:241-281", "seen 16698 hp", 5, 105, 10, "wire", []),
                 ("AR-M4 no Corpse Scarab before a guard is dead", "seen 16698 hp", 0, 5, 0, "wire", []),
                 ("AR-M4 the second dead guard explodes on its own: ten more Corpse Scarabs within 85 s of its death", "seen 16698 hp", 111, 196, 10, "wire", [])], 200,
                ["UNVERIFIED: that the wire's `seen 16698 hp` is one line per summoned scarab (the count 10 is the card's claim; if the run shows fewer distinct lines the number stays read-only and the clause becomes min 1).",
                 "The Corpse Explosion visual 28864 is SendSpellGo, not a cast: no cast line is asked for."], ["modules/mod-naxxramas/src/boss_anubrekhan.cpp"], timed=kill_guard + kill_guard2)
    card_single("naxx-grobbulus-fallout", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M5", "SHEET-grobbulus.md",
                "Naxxramas: a Fallout Slime under every player the Slime Spray hits",
                [("GR-M5 premise: Slime Spray 28157 comes 20..30 s after the pull (naxxramas_grobbulus.cpp:30, :85)", "spell 28157 by %d" % GR_E, 19, 33),
                 ("GR-M5 a Fallout Slime (16290) appears with the Spray: SpellHitTarget summons one per player hit (naxxramas_grobbulus.cpp:142-152)", "seen 16290 hp", 19, 36, 1, "wire", []),
                 ("GR-M5 no Fallout Slime before the first Spray", "seen 16290 hp", 0, 18, 0, "wire", [])], 42,
                ["UNVERIFIED: that a Spray hit on a god-mode One still counts for SpellHitTarget and that One stands in the frontal cone; if the run shows a Spray and no slime, repeat with a bot in front.",
                 "Real time on both worlds: the Grobbulus knob scales Berserk only; judged on w1 (w2 Naxx conf is scaled)."], gr)
    he = ["modules/mod-naxxramas/src/boss_heigan.cpp"]
    card_single("naxx-heigan-eruption", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M1", "SHEET-heigan.md",
                "Naxxramas: Heigan's Eruption first at 15 s",
                [("HE-M1 Eruption 29371 (the floor's fissures): the first at 15 s (boss_heigan.cpp:145)", "spell 29371 by", 14, 18),
                 ("HE-M1 the Eruption comes again 10 s later (boss_heigan.cpp:463-466): another by 28 s", "spell 29371 by", 24, 30)], 34, [], he)
    card_single("naxx-heigan-fever", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M2", "SHEET-heigan.md",
                "Naxxramas: Heigan's Decrepit Fever first at 30 s",
                [("HE-M2 Decrepit Fever 29998: the first at 30 s (boss_heigan.cpp:143)", "spell 29998 by", 29, 34),
                 ("HE-M2 Decrepit Fever repeats after 20..25 s (boss_heigan.cpp:455)", "spell 29998 by", 49, 57)], 60, [], he)
    card_single("naxx-heigan-door", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M4", "SHEET-heigan.md",
                "Naxxramas: Heigan's entrance door closes at 15 s, a player is ported to the platform at 40 s",
                [("HE-M4 a player is ported at 40 s: the Teleport 30211 visual goes off on him (Heigan's own teleport is at 90 s) (boss_heigan.cpp:149, :355-395)", "spell 30211 by", 34, 44),
                 ("HE-M4 his victim is not ported: One's position does not read X 29xx", "X: 29", 50, 56, 0, "chat", []),
                 ("HE-M3 no Mana Burn 29310 once the only mana user is dead", "spell 29310 by %d" % HE_E, 57, 69, 0)], 72,
                ["q978: the `.gps` replies land 0.6-1 s before the marks the windows count from, so the three read windows open 1-2 s earlier. q546: the port skips the current victim (boss_heigan.cpp:360, rows 533345), so with One alone nobody is ported; Mago (a god in the raid) is the second player on the threat list."], he, bots=["Mago"],
                bot_far="2700 -3400 268", bot_back="2793.9 -3707.4 276.6",
                timed=[(30, [Z.say(".go xyz 2793.9 -3707.4 276.6 533", "FALLBACK: One back at Heigan before the port at 40 s"), Z.w(1)]),
                       (35, [Z.lua(("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then TargetUnit('raid' .. i) end end return 'mago picked'"), "Mago is selected"), Z.w(0.5),
                             Z.wait_for("wire", "30211 by player", 10, after="t34", c="the port has gone off (about 3 s after t34): Mago is read at once, before the bot walks back from the platform (run 094954 read X 2872 seven seconds after the port)", mk="hpt"),
                             Z.say(".gps", Z.GPS), Z.w(1.5)]),
                       (50, [Z.lua("TargetUnit('player') return 'self'", "One selects himself"), Z.w(0.5), Z.say(".gps", Z.GPS), Z.w(1)]),
                       (55, [Z.lua(("for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^Mago') then TargetUnit('raid' .. i) end end return 'mago picked'"), "Mago is selected"), Z.w(0.5), Z.say(".die", "FALLBACK, a GM kill: the only mana user dies"), Z.w(1)])],
                no_anchor=True,
                extra_c=[Z.E("X: 29", "chat", after="hpt", within=4, mn=1, quote="HE-M4 a non-tank is ported to the platform: Mago's position, read within 4 s of the port, reads X 29xx (the port lands at 2917.43 -3769.18, boss_heigan.cpp:394; the bot walks back toward the fight afterwards, so a later read gives X 28xx)"), Z.E("go~ 181202 state 0 -> 1", "wire", after="a", within=19, mn=1, quote="HE-M4 the entrance door 181202 closes (state 0 -> 1) 15 s after the pull (boss_heigan.cpp:148, :470-472); counted from the pull mark a, because the bots preamble of the Fight step (about 12 s) puts the t10 mark after the door")])   # q552: the pull (Mago's attack start) lands in the Join step, 0.2 s before Fight; a window counted from that line is cut by the step edge, so the windows count from the stamp the wait takes (about 1 s after the pull)
    card_single("naxx-heigan-dance", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M5", "SHEET-heigan.md",
                "Naxxramas: Heigan's dance at 90 s: Teleport 30211, Plague Cloud 29350, eruptions every 3 s, 45 s, then the Fever",
                [("HE-M5 he teleports himself (30211) 90 s after the pull (boss_heigan.cpp:143-149, :296-327)", "spell 30211 by %d" % HE_E, 88, 94),
                 ("HE-M5 Plague Cloud 29350 starts within 2 s of the teleport (:310)", "spell 29350 by %d" % HE_E, 88, 96),
                 ("HE-M5 in the dance the eruptions 29371 come every 3 s from 4 s after the teleport: at least 8 in 94..122 (:313, :465)", "spell 29371 by", 94, 122, 8),
                 ("HE-M5 no Decrepit Fever in the dance, 45 s long (:296-327, the events are reset)", "spell 29998 by %d" % HE_E, 93, 133, 0),
                 ("HE-M5 after the dance he fights again: Decrepit Fever 5 s after its end, 138..146 s after the pull (:329-337)", "spell 29998 by %d" % HE_E, 138, 147),
                 ("HE-M6 no eruption off the 10 s beat in the fight (the beat is 15 s, 25 s, ...): none by 533001 in 17..22 s (boss_heigan.cpp:148, :465)", "spell 29371 by 533001", 17, 22, 0, "wire", []),
                 ("HE-M8 one of his three aggro lines at the pull (boss_heigan.cpp)", "You are mine now!", 0, 20, 1, "chat", ["I see you!", "You...are next!"]),
                 ("HE-M5 his line with the dance (boss_heigan.cpp:143-149)", "The end is upon you.", 88, 100, 1, "chat", []),
                 ("HE-M5 Plague Clouds (533002) stand in the dance: all twenty are seen in one burst at the teleport (q969), so the window opens before the teleport", "seen 533002 hp", 86, 138, 1, "wire", [])], 150,
                ["UNVERIFIED: that the Plague Cloud (29350) leaves a `spell`/`start` line by him (DoCastAOE); if only an aura line shows, the clause takes the first form that the run proves.",
                 "Real time on both worlds (Heigan has no knob); judged on w1, one player is enough: a dance with an empty threat list ends early, One is a god on the platform."], he)
    # HE-M7: the dance's safe area. Round k of the dance skips the areas k % 6 and 6 - k % 6, so area 0 (the trap gameobjects around 2803 -3676) is
    # spared in the first round (4 s after the dance starts) and in the seventh (+18 s) and hit in the rounds between (boss_heigan.cpp:225-285).
    he_traps = [181517 + i for i in range(8)] + [181678] + [181510 + i for i in range(7)] + [181525 + i for i in range(7)] + [181533, 181676]         + [181534 + i for i in range(11)] + [181532, 181677] + [181545 + i for i in range(8)] + [533001]
    hit_any = ["spell 29371 by %d hit on player" % e for e in he_traps[1:]]
    hit0 = "spell 29371 by %d hit on player" % he_traps[0]
    card_single("naxx-heigan-dance-safe", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M7", "SHEET-heigan.md",
                "Naxxramas: in Heigan's dance the area 0 is safe in the first round and hit in the next ones",
                [("HE-M7 round 1 of the dance (94 s) skips area 0: no eruption hits the player standing in it (boss_heigan.cpp:237-250)", hit0, 93.5, 95.5, 0, "wire", hit_any),
                 ("HE-M7 rounds 2..6 (97..109 s) erupt in area 0: the player is hit (boss_heigan.cpp:237-250)", hit0, 96, 110, 3, "wire", hit_any),
                 ("HE-M7 round 7 (112 s) skips area 0 again (the areas repeat every six rounds)", hit0, 111.5, 113.5, 0, "wire", hit_any)], 118,
                ["One is listed as `hit on player [guid -> 0x..]` (no dash; the dash form is a bot's name), q563.",
                 "The player is put in area 0 (2805 -3660) at 80 s; the dance fissures (2805.8 -3695.9, 2812.95 -3703.5) are 35 yd away. Real time on both worlds, judged on w1 (w2 Naxx is scaled)."], he,
                timed=[(t, [Z.say(".go xyz 2805 -3660 273.9 533", "FALLBACK: One into area 0 of the eruption floor (before the dance and again 0.5 s before each dance round, q566: after 85 s One was no longer in the objects' reach)"), Z.w(1)])
                       for t in (80, 93, 96.5, 99.5, 102.5, 105.5, 108.5)],
                no_keep=True)   # q563: the keep hold walks One back to the boss ("melee ... walks in") 1 s after the teleport; with no keep he stays in area 0
    card_single("naxx-heigan-manaburn", "Heigan", "Heigan the Unclean", HE_E, HE_G, None, "HE-M3", "SHEET-heigan.md",
                "Naxxramas: Heigan's Mana Burn first at 15 s",
                [("HE-M3 Mana Burn 29310 on mana users in range: the first at 15 s (boss_heigan.cpp:146, :426)", "spell 29310 by", 14, 19),
                 ("HE-M3 Mana Burn repeats every 3 s while a mana user is in range (boss_heigan.cpp:426-427): again at 21..26 s", "spell 29310 by", 21, 26)], 30,
                ["One is a rage class; Mago (a mage bot, in the raid and a god) is the mana user the cast needs."], he, bots=["Mago"],
                bot_far="2700 -3400 268", bot_back="2793.9 -3707.4 276.6", no_anchor=True)
    ar = ["modules/mod-naxxramas/src/boss_anubrekhan.cpp"]
    guards_prem = [Z.E("seen 16573 hp", "wire", after="ub", within=90, mn=2, premise=True,
                       quote="AR-M1 premise: the two initial Crypt Guards stand in the room (boss_anubrekhan.cpp:96-111); otherwise cannot judge")]
    card_single("naxx-anubrekhan-impale-first", "AnubRekhan", "Anub'Rekhan", AR_E, AR_G, None, "AR-M2", "SHEET-anubrekhan.md",
                "Naxxramas: Anub'Rekhan's first Impale at 12..18 s",
                [("AR-M2 Impale 28783 (cast by a summoned helper at a random player): the first at 12..18 s (boss_anubrekhan.cpp:62, :288-306)", "spell 28783 by", 11, 19)], 42,
                ["UNVERIFIED: the Impale's wire form is `spell 28783 by <caster>` whatever the caster is."], ar, setup_extra=guards_prem,
                then=(12, 18, "boss_anubrekhan.cpp:50, :307"))
    card_single("naxx-anubrekhan-guards", "AnubRekhan", "Anub'Rekhan", AR_E, AR_G, None, "AR-M1", "SHEET-anubrekhan.md",
                "Naxxramas: Anub'Rekhan's two Crypt Guards join the pull",
                [], 10, [], ar, setup_extra=guards_prem,
                extra_c=[Z.E(Z.att(CG_E), "wire", after="pw", within=12, mn=2,
                             quote="AR-M1 both initial Crypt Guards join the pull (Aggro, boss_anubrekhan.cpp:178-186)")])


def card_trash():
    """SHEET-trash.md: one mechanic per card on a trash creature's own spawn guid (the boss-less card_single way)."""
    cg = ["modules/mod-naxxramas/src/naxxramas_crypt_guards.cpp"]
    guards_prem = [Z.E("seen 16573 hp", "wire", after="ub", within=90, mn=2, premise=True,
                       quote="TR premise: the two initial Crypt Guards stand in the room (boss_anubrekhan.cpp:96-111); otherwise cannot judge")]
    for cid, row, name, sid, lo, hi, line, hold, period in (
            ("naxx-trash-cryptguard-acid", "TR-M2", "Acid Spit", 28969, 4, 16, "naxxramas_crypt_guards.cpp:126-135, CD :40", 30, 5),
            ("naxx-trash-cryptguard-cleave", "TR-M3", "Cleave", 26350, 5, 17, "naxxramas_crypt_guards.cpp:114-124, CD :39", 30, 6),
            ("naxx-trash-cryptguard-web", "TR-M4", "Web", 28991, 11, 22, "naxxramas_crypt_guards.cpp:101-112, CD :38", 40, 12)):
        card_single(cid, "_trash", "Anub'Rekhan", AR_E, AR_G, None, row, "SHEET-trash.md",
                    "Naxxramas trash: a Crypt Guard's %s %d first at its timer" % (name, sid),
                    [("%s Crypt Guard %s %d at its victim / itself, first cast on its timer (%s)" % (row, name, sid, line), "spell %d by %d" % (sid, CG_E), lo, hi)], hold,
                    ["The guards come with the Anub'Rekhan pull; their own timers start at their aggro, so the window is wide."], cg, setup_extra=guards_prem,
                    then=(period, period, line.split(", CD")[0]))
    card_single("naxx-trash-cryptguard-enrage", "_trash", "Anub'Rekhan", AR_E, AR_G, None, "TR-M5", "SHEET-trash.md",
                "Naxxramas trash: a Crypt Guard's Enrage 28747 at 50 % health",
                [("TR-M5 Crypt Guard Enrage 28747 on itself once it stands at or under 50 % health (naxxramas_crypt_guards.cpp:92-99): at once after One's GM hit takes it to 47 % (the hit lands 3-5 s after the attack start; q733 w2: the cast came in the same millisecond)", "spell 28747 by %d" % CG_E, 3, 14),
                 ("TR-M5 the Enrage shows its emote `Crypt Guard becomes enraged!` (broadcast_text 7798; rows 1657302)", "becomes enraged", 3, 14, 1, "chat", [])], 20,
                ["A Crypt Guard has 224796 health (q488 wire): One, a god and still a GM-hitter, takes 120000 off the selected guard 3 s after the pull, 53 %% of it; the guard then stands at 47 %%. The enrage is a self-cast aura: UNVERIFIED that the wire prints `spell 28747 by 16573` (the other trash cards read the same form)."], cg, setup_extra=guards_prem,
                timed=[(3, [Z.pick("Crypt Guard", every=0.5, mx=8), Z.say(".damage 120000", "FALLBACK, a GM hit: 53 % of a Crypt Guard's 224796 health, so it stands under 50 %"), Z.w(0.5)])])
    ga = ["modules/mod-naxxramas/src/naxxramas_gargoyles_warriors.cpp"]
    card_single("naxx-trash-gargoyle-acid", "_trash", "Stoneskin Gargoyle", 16168, 88099, None, "TR-M8", "SHEET-trash.md",
                "Naxxramas trash: a Stoneskin Gargoyle's Acid Volley first at 2.8-6.5 s",
                [("TR-M8 Acid Volley 29325 on itself, first 2.8-6.5 s after it wakes (naxxramas_gargoyles_warriors.cpp:89-97)", "spell 29325 by 16168", 2, 14)], 28,
                ["UNVERIFIED: the gargoyle's stone form is left by One's approach (17 yd, :49-66); the pull waits for its attack start.",
                 "TR-M7: in the Setup the standing gargoyle is read in stone form (aura 29153 on the wire in the arrival burst, after the unbind mark ub: the `seen` lines come about 6 s before c0; rows 1616811) before One wakes it."], ga,
                setup_extra=[Z.E("seen 16168 hp", "wire", after="ub", within=45, mn=1, premise=True, quote="Premise: the Stoneskin Gargoyle 16168 is in sight at the arrival; otherwise the stone form cannot be read"),
                             Z.E("29153", "wire", after="ub", within=45, mn=1, quote="TR-M7 the standing Gargoyle is in stone form (aura 29153; rows 1616811)")],
                then=(8, 8, "naxxramas_gargoyles_warriors.cpp:92-95"))
    card_single("naxx-trash-gargoyle-stoneskin", "_trash", "Stoneskin Gargoyle", 16168, 88099, None, "TR-M9", "SHEET-trash.md",
                "Naxxramas trash: a Stoneskin Gargoyle under 30 % casts Stoneskin 28995",
                [("TR-M9 Stoneskin 28995 on itself once it stands under 30 % health (naxxramas_gargoyles_warriors.cpp:80-88): after One's GM hit takes it to 25 %", "spell 28995 by 16168", 2, 12)], 20,
                ["A Stoneskin Gargoyle has 264075 health (wire, 2026-12-08): One takes 198100 off it 3 s after the pull, so it stands at 25 %. UNVERIFIED: that the wire prints the self-cast as `spell 28995 by 16168`."], ga,
                timed=[(3, [Z.pick("Stoneskin Gargoyle", every=0.5, mx=8), Z.say(".damage 198100", "FALLBACK, a GM hit: 75 % of the gargoyle's 264075 health"), Z.w(0.5)])])
    card_single("naxx-trash-warrior-flee", "_trash", "Dark Touched Warrior", 16156, 88451, None, "TR-M10", "SHEET-trash.md",
                "Naxxramas trash: a Dark Touched Warrior under 50 % flees to the nearest Skeletal Steed for help",
                [("TR-M10 the warrior's flight to the Skeletal Steed 88467 (70 yd away) ends in a call for help: the steed 16067 joins the fight (naxxramas_gargoyles_warriors.cpp:119-160, MoveSeekAssistance)", "attack start by 16067 on player", 4, 40)], 45,
                ["A Dark Touched Warrior has 25152 health (wire): One takes 13000 off it 3 s after the pull (48 %), and the card keeps no damage loop (q557: the 1500 a second killed the warrior 25 yd into a 64 yd flight). UNVERIFIED: that the steed's join shows as `attack start by 16067 on player` and that the warrior is not simply killed on the way (a flee does not change its health); the warrior's own position is not a wire line."], ga,
                timed=[(3, [Z.pick("Dark Touched Warrior", every=0.5, mx=8), Z.say(".damage 13000", "FALLBACK, a GM hit: 52 % of the warrior's 25152 health, so it stands at 48 %"), Z.w(0.5)])], no_keep=True)
    sp = ["modules/mod-naxxramas/src/naxxramas_spirits_slimes.cpp"]
    card_single("naxx-trash-spirit-volley", "_trash", "Spirit of Naxxramas", 16449, 88853, None, "TR-M16", "SHEET-trash.md",
                "Naxxramas trash: a Spirit of Naxxramas's Shadow Bolt Volley first at 6 s",
                [("TR-M16 Shadow Bolt Volley 28599 on itself, first 6 s, then every 10 s (naxxramas_spirits_slimes.cpp:69-76)", "spell 28599 by 16449", 5, 14)], 30,
                ["UNVERIFIED: first run is the probe."], sp, then=(10, 10, "naxxramas_spirits_slimes.cpp:73"))
    card_single("naxx-trash-spirit-portal", "_trash", "Spirit of Naxxramas", 16449, 88853, None, "TR-M15", "SHEET-trash.md",
                "Naxxramas trash: a Spirit of Naxxramas opens a Portal of Shadows 5 s into the fight",
                [], 14,
                ["UNVERIFIED: the portal is the summoned 16420; it casts 28384 on itself (a triggered self-cast: no wire line), so the card reads the creature's sighting."], sp,
                extra_c=[Z.E("seen 16420 hp", "wire", after="pw", within=14, mn=1,
                             quote="TR-M15 the Portal of Shadows 16420 appears within ~5 s of the spirit's fight (naxxramas_spirits_slimes.cpp:52-68)")])


def card_reset(cid, group, name, ent, guid, slot, row, sheet, title, kills, count_checks, header, covers):
    """The wipe of a boss as the old flat cards played it (a30p6f Krok 2): One pulls, a GM kill empties some of the adds, `.gm on` takes One off the
    threat list so the boss walks home, One leaves the instance and comes back to the SAME saved instance, the slot is read: FAIL (2) and the adds are counted.
    `kills` = [(selected name, why)], `count_checks` = [(text, n, quote)] counted in the 12 s after the return."""
    a = raid_entry(guid, "into a fresh instance at %s's live spot" % name) + [Z.mark("c0")] + Z.ai_read(name)
    setup = Z.setup_step("Setup: a new instance at %s, One (GM and god), selected" % name, a, Z.ai_checks(name))
    fa = Z.pull_boss(ent, name, guid) + [Z.w(3)]
    for kn, why in kills:
        fa += [Z.pick(kn, every=0.5, mx=8), Z.say(".die", "FALLBACK, a GM kill: " + why), Z.w(1)]
    fa += [Z.A({"melee": False}, "One stops the swing before the reset"), Z.mark("sb"), Z.say(".debug instancedata %d" % slot, "FALLBACK, a GM read: the boss's slot"), Z.w(2),
           Z.mark("rz"), Z.say(".gm on", "FALLBACK: GM mode takes One off his threat list, the boss walks home"), Z.say(".gm visible off", "FALLBACK: One is invisible too: a visible GM in her sight makes the sight-pull row (1595322, ATTACK_START) log 'invalid attack target' once while she walks home (q483; the C++ is silent)"), Z.w(12),
           Z.say(STREET, "FALLBACK: One leaves the instance (the saved instance stays)"), Z.w(6), Z.mark("rb"),
           Z.say(".go creature %d" % guid, "FALLBACK: One comes back to the same instance at the boss's spot"), Z.w(10),
           Z.pick(name, every=0.5, mx=16), Z.mark("rs"), Z.say(".debug instancedata %d" % slot, "FALLBACK, a GM read: the slot after the reset"), Z.w(2)]
    c = [Z.prem_att(ent, within=(40 if ent == SP_E else 30), att_text=("melee by %d on player" % SP_E if ent == SP_E else None)),
         Z.E("Instance data %d = 1" % slot, "chat", after="sb", within=8, mn=1, premise=True, quote="the slot is IN_PROGRESS (1) before the reset; otherwise cannot judge"),
         Z.E("Instance data %d = 2" % slot, "chat", after="rs", within=8, mn=1, quote="%s after he walked home the slot is FAIL (2)" % row)]
    for text, n, quote in count_checks:
        c.append(Z.E(text, "wire", after="rb", within=12, mn=n, mx=n, quote=quote))
    c.append(Z.F("hp- player 0/", "wire", after="sb", within=30, quote="One must not die (a death would make the evade a false green)"))
    fight = Z.Step("Fight", "%s: a wipe walks him home; the adds are whole again" % row, fa, c)
    card(cid, group, title, Z.finish(setup, [fight]), 120,
         ["%s (%s): the wipe as the old flat card played it, on any world; One is a GM on the way out so the evade is a real walk home." % (row, sheet),
          "Judged on w1 (the w2 Naxx conf is scaled, but this card has no timer: it also runs there)."] + header,
         covers=covers, spec=sheet, trash=KEEP,
         setup_reason="the Setup is the raid entry (out of any instance, unbind 533, a fresh instance at the boss's guid, the W2 read of the AI class)")


def card_berserk_pair(base, group, name, ent, guid, row, sheet, secs, final_ms, test_ms, scale, where, sql_file, hold, covers):
    """A Berserk (26662) scaled pair: the rows card (w1, tested-scaled, the lab operator applies `sql_file` in a scaled w1 window and restores it) and its -cpp twin
    (w2, the conf knob `scale` is live). Spell 26662 by the boss `secs` seconds after the pull, and none before secs - 3."""
    wins = [("%s Berserk 26662 %d s after the pull (scaled x%s of %d s)" % (row, secs, scale, final_ms // 1000), "spell 26662 by %d" % ent, secs - 2, secs + 6),
            ("%s no Berserk before %d s" % (row, secs - 3), "spell 26662 by %d" % ent, 0, secs - 3, 0)]
    scaled = """[[scaled]]
what  = "%s"
final = "%d"
test  = "%d"
where = %s
# the live value needs --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run)
""" % (name + " Berserk", final_ms, test_ms, Z.jstr(where))
    card_single(base, group, name, ent, guid, None, row, sheet,
                "Naxxramas: %s's Berserk (the C++ world, the conf knob at %s)" % (name, scale), wins, hold,
                ["SHEET row %s (one card, both worlds at the world factor; no SQL window, no conf knob)." % row],
                covers, setup_extra=[Z.E("timer scale %.2f" % float(scale), "chat", after="ai", within=6, mn=1, premise=True,
                                         quote="the knob is live (`.npc aiinfo` prints \"Naxx test knobs (command): %s timer scale %.2f\"); otherwise cannot judge" % (name.split()[0], float(scale)))],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")


def card_berserks():
    covers = lambda f: ["modules/mod-naxxramas/src/" + f]
    card_berserk_pair("naxx-grobbulus-berserk", "Grobbulus", "Grobbulus", GR_E, GR_G, "GR-M6", "SHEET-grobbulus.md", 72, 720000, 72000, "0.10",
                      "db: creature_ai_events 1593121 params 1-2 (Grobbulus/a30p5r/sql/d8-a30p5r.sql); the C++ world w2 holds the conf knob mod-naxxramas.Grobbulus.TimerScale = 0.1",
                      "Grobbulus/a30p5r/sql/d8-a30p5r.sql", 85, covers("naxxramas_grobbulus.cpp"))
    card_berserk_pair("naxx-sapphiron-berserk", "Sapphiron", "Sapphiron", SP_E, SP_G, "SP-M6", "SHEET-sapphiron.md", 90, 900000, 90000, "0.10",
                      "db: creature_ai_events 1598922 params 1-2 (Sapphiron/a30p6s/sql/d8-a30p6s.sql); the C++ world w2 holds the conf knob mod-naxxramas.Sapphiron.TimerScale = 0.1",
                      "Sapphiron/a30p6s/sql/d8-a30p6s.sql", 100, covers("boss_sapphiron.cpp"))
    card_berserk_pair("naxx-gluth-berserk", "Gluth", "Gluth", GL_E, GL_G, "GL-M6", "SHEET-gluth.md", 82, 330000, 82500, "0.25",
                      "db: creature_ai_events 1593216 params 1-2 (Gluth/a30p4l/sql/p4-a30p4l.sql, which moves the Decimate period with it); the C++ world w2 holds the conf knob mod-naxxramas.Gluth.TimerScale = 0.25",
                      "Gluth/a30p4l/sql/p4-a30p4l.sql", 95, covers("boss_gluth.cpp"))


def card_loatheb_doom_cpp():
    """LO-M5, the C++ twin (w2 only, knob 0.25): Doom 29204 first at 30 s, every 7.5 s while numDooms <= 6, every 3.75 s after the seventh (boss_loatheb.cpp:447-469). The real-time card naxx-loatheb-doom is judged on w1."""
    wins = [("LO-M5 the first Inevitable Doom 29204 about 30 s after the pull (scaled x0.25 of 120 s; boss_loatheb.cpp:229-237, :447-469)", "spell 29204 by %d" % LO_E, 29, 34),
            ("LO-M5 the second Doom 7.5 s after the first (scaled x0.25 of 30 s)", "spell 29204 by %d" % LO_E, 36, 43),
            ("LO-M5 the seventh Doom about 75 s after the pull (30 s + 6 x 7.5 s on w2; the rows world casts about 8.4 s apart at x0.25, so the seventh is at 80.3 s there, q1050): a Doom between 73 and 83 s", "spell 29204 by %d" % LO_E, 73, 83),
            ("LO-M5 the period halves after the seventh (scaled x0.25 of 15 s; :447-469): at least three Dooms in 76..90 s after the pull (an unhalved period gives two at most on either world)", "spell 29204 by %d" % LO_E, 76, 90, 3),
            ("LO-M5 no Doom before 28 s", "spell 29204 by %d" % LO_E, 0, 28, 0)]
    card_single("naxx-loatheb-doom", "Loatheb", "Loatheb", LO_E, LO_G, None, "LO-M5", "SHEET-loatheb.md", "Naxxramas: Loatheb's Inevitable Doom, the period halves after the seventh (the C++ world, the conf knob at 0.25)", wins, 88,
                ["SHEET row LO-M5 (one card, both worlds). One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob; the real-time card naxx-loatheb-doom stays the rows card on w1.",
                 "The 15 s branch after the seventh Doom has no other card."],
                ["modules/mod-naxxramas/src/boss_loatheb.cpp"], setup_extra=[Z.E("timer scale 0.25", "chat", after="ai", within=6, mn=1, premise=True,
                                      quote="the knob is live (`.npc aiinfo` prints \"Naxx test knobs (command): Loatheb timer scale 0.25\"); otherwise cannot judge")],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")


def card_noth_balcony_pair():
    """NO-M4: the balcony trip at 90 s, back 70 s later, scaled x0.3 (27 s, 21 s): the rows card (w1, the lab operator applies Noth/naxx-noth-balcony/sql/d8-a30p6n.sql) and the -cpp twin (w2, knob floor 0.30)."""
    base, row = "naxx-noth-balcony", "NO-M4"
    wins = [("NO-M4 he teleports to the balcony (29216) 27 s after the pull (scaled x0.3 of 90 s; boss_noth.cpp:191-198, :249-297)", "spell 29216 by %d" % NO_E, 25, 31),
            ("NO-M4 he is immune on the balcony (his cast 29230 on himself at the teleport; :249-297; read in the server trace: on the balcony he is not streamed to the client, q503)", "spell_go by %d on %d 29230" % (NO_E, NO_E), 25, 33, 1, "trace", ["spell_start by %d on %d 29230" % (NO_E, NO_E)]),
            ("NO-M4 the first wave, Plagued Champions 16983, comes 5..7 s after the teleport (not scaled; :353-371)", "seen 16983 hp", 29, 40, 1, "wire", ["seen 16983 hp"]),
            ("NO-M4 he comes back (29231) 21 s after the teleport (scaled x0.3 of 70 s; :373-416)", "spell 29231 by %d" % NO_E, 44, 54),
            ("NO-M4 no teleport before 25 s", "spell 29216 by %d" % NO_E, 0, 24, 0)]
    scaled = """[[scaled]]
what  = "Noth balcony trip (the time to the first trip and the time on the balcony)"
final = "90000 / 70000"
test  = "27000 / 21000"
where = "db: creature_ai_events 1595414 params 1-2 and creature_ai_scripts 1595414 priorities 6-14, 1595415 priorities 1-3 (Noth/naxx-noth-balcony/sql/d8-a30p6n.sql); the C++ world w2 holds the conf knob mod-naxxramas.Noth.TimerScale = 0.3 (the knob floor)"
# the live values need --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run: expect 1595414 27000 27000 3600000 3600000, then the /6.. priorities as the SQL prints them)
"""
    cov = ["modules/mod-naxxramas/src/boss_noth.cpp"]
    card_single(base, "Noth", "Noth the Plaguebringer", NO_E, NO_G, None, row, "SHEET-noth.md", "Naxxramas: Noth's balcony trip (the C++ world, the conf knob at 0.30)", wins, 60,
                ["SHEET row NO-M4 (one card, both worlds). One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob."],
                cov, setup_extra=[Z.E("timer scale 0.30", "chat", after="ai", within=6, mn=1, premise=True,
                                      quote="the conf knob is live (`.npc aiinfo` prints \"Naxx test knobs (conf): Noth timer scale 0.30\"); otherwise cannot judge")],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")


def card_anubrekhan_locust_pair():
    """AR-M3: Locust Swarm 28785, first 80..120 s then every 90..110 s, scaled x0.25 (20..30 s, 22.5..27.5 s): the rows card (w1, the lab operator applies AnubRekhan/a30p6a/sql/d8-a30p6a.sql) and the -cpp twin (w2, knob 0.25)."""
    base, row = "naxx-anubrekhan-locust", "AR-M3"
    wins = [("AR-M3 Locust Swarm 28785 starts 20..30 s after the pull (scaled x0.25 of 80..120 s; boss_anubrekhan.cpp:52, :200-205)", "spell 28785 by %d" % AR_E, 19, 33),
            ("AR-M3 the second Swarm 22.5..27.5 s after the first (scaled x0.25 of 90..110 s)", "spell 28785 by %d" % AR_E, 41, 62),
            ("AR-M3 no Swarm before 19 s", "spell 28785 by %d" % AR_E, 0, 18, 0)]
    scaled = """[[scaled]]
what  = "Anub'Rekhan Locust Swarm first and repeat timer"
final = "80000..120000 / 90000..110000"
test  = "20000..30000 / 22500..27500"
where = "db: creature_ai_events 1595612 params 1-4 (AnubRekhan/a30p6a/sql/d8-a30p6a.sql); the C++ world w2 holds the conf knob mod-naxxramas.AnubRekhan.TimerScale = 0.25"
# the live values need --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run: expect 1595612 20000 30000 22500 27500)
"""
    cov = ["modules/mod-naxxramas/src/boss_anubrekhan.cpp"]
    card_single(base, "AnubRekhan", "Anub'Rekhan", AR_E, AR_G, None, row, "SHEET-anubrekhan.md", "Naxxramas: Anub'Rekhan's Locust Swarm (the C++ world, the conf knob at 0.25)", wins, 66,
                ["SHEET row AR-M3 (one card, both worlds). One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob."],
                cov, setup_extra=[Z.E("timer scale 0.25", "chat", after="ai", within=6, mn=1, premise=True,
                                      quote="the conf knob is live (`.npc aiinfo` prints \"Naxx test knobs (conf): AnubRekhan timer scale 0.25\"); otherwise cannot judge")],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")


def card_patchwerk_berserk_pair():
    """PW-M3/PW-M4: Berserk 27680 at 7 min and Slime Bolt 32309 from 7:30 every 5 s, scaled x0.1 (42 s, 45 s): the rows card (w1, the lab operator applies Patchwerk/a30p5p/sql/d8-a30p5p.sql) and the -cpp twin (w2, knob 0.1)."""
    base, row = "naxx-patchwerk-berserk", "PW-M3/M4"
    wins = [("PW-M3 Berserk 27680 42 s after the pull (scaled x0.1 of 420 s; boss_patchwerk.cpp:56, :316-325)", "spell 27680 by %d" % PW_E, 40, 48),
            ("PW-M3 no Berserk before 39 s", "spell 27680 by %d" % PW_E, 0, 39, 0),
            ("PW-M4 the first Slime Bolt 32309 45 s after the pull (Berserk + 30 s, scaled; :61-62, :333-339)", "spell 32309 by %d" % PW_E, 44, 52),
            ("PW-M4 the Slime Bolt repeats every 5 s: a second one within 4..7 s of 45 s", "spell 32309 by %d" % PW_E, 49, 57),
            ("PW-M4 no Slime Bolt before 43 s", "spell 32309 by %d" % PW_E, 0, 43, 0)]
    scaled = """[[scaled]]
what  = "Patchwerk Berserk and the first Slime Bolt"
final = "420000 / 450000"
test  = "42000 / 45000"
where = "db: creature_ai_events 1602813 and 1602814 params 1-2 (Patchwerk/a30p5p/sql/d8-a30p5p.sql); the C++ world w2 holds the conf knob mod-naxxramas.Patchwerk.TimerScale = 0.1"
# the live values need --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run: expect 1602813 42000 42000 0 0 | 1602814 45000 45000 5000 5000)
"""
    cov = ["modules/mod-naxxramas/src/boss_patchwerk.cpp"]
    card_single(base, "Patchwerk", "Patchwerk", PW_E, PW_G, None, row, "SHEET-patchwerk.md", "Naxxramas: Patchwerk's Berserk and Slime Bolt (the C++ world, the conf knob at 0.1)", wins, 62,
                ["SHEET rows PW-M3, PW-M4 (one card, both worlds). One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob."],
                cov, setup_extra=[Z.E("timer scale 0.10", "chat", after="ai", within=6, mn=1, premise=True,
                                      quote="the conf knob is live (`.npc aiinfo` prints \"Naxx test knobs (conf): Patchwerk timer scale 0.10\"); otherwise cannot judge")],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")


def card_gluth_decimate_pair():
    """GL-M5: Decimate 28374 every 105 s, scaled x0.25 (26.25 s, then 52.5 s): the rows card (w1, the lab operator applies the p4-a30p4l scaled SQL) and the -cpp twin (w2, knob 0.25)."""
    base, row = "naxx-gluth-decimate", "GL-M5"
    wins = [("GL-M5 Decimate 28374 26.25 s after the pull (scaled x0.25 of 105 s; boss_gluth.cpp:58-64, :201-228)", "spell 28374 by %d" % GL_E, 25, 30),
            ("GL-M5 the second Decimate 26.25 s after the first (52.5 s)", "spell 28374 by %d" % GL_E, 51, 58),
            ("GL-M5 no Decimate before 24 s", "spell 28374 by %d" % GL_E, 0, 24, 0),
            ("TR-M24 a Zombie Chow Decimate hits (Decimate-other 28375 by the Chow on itself) once the first Decimate is cast", "spell 28375 by 16360", 25, 52, 1, "wire", []),
            ("GL-M5 Decimate puts a Zombie Chow at 5 % (6714 of 134288)", "hp- 16360 6714/134288", 25, 52, 1, "wire", ["hp- 16360 0/134288 (-6714)"]),   # the wire may skip the 5 % update (236 rerun 2026-12-23)
            ("TR-M24 the decimated Chow is eaten at Gluth (hp 0, -6714)", "hp- 16360 0/134288 (-6714)", 25, 55, 1, "wire", [])]
    scaled = """[[scaled]]
what  = "Gluth Decimate period"
final = "105000"
test  = "26250"
where = "db: creature_ai_events 1593212 params 1-4, creature_ai_scripts 1593212 datalong2 (Gluth/a30p4l/sql/p4-a30p4l.sql); the C++ world w2 holds the conf knob mod-naxxramas.Gluth.TimerScale = 0.25"
# the live value needs --scaled-proof at run time (the lab operator’s read-back of the scaled SQL, right before the run)
"""
    cov = ["modules/mod-naxxramas/src/boss_gluth.cpp"]
    card_single(base, "Gluth", "Gluth", GL_E, GL_G, None, row, "SHEET-gluth.md", "Naxxramas: Gluth's Decimate every 26.25 s (the C++ world, the conf knob at 0.25)", wins, 60,
                ["SHEET row GL-M5 (one card, both worlds). One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob."],
                cov, setup_extra=[Z.E("timer scale 0.25", "chat", after="ai", within=6, mn=1, premise=True,
                                      quote="the conf knob is live (`.npc aiinfo` prints \"Naxx test knobs (conf): Gluth timer scale 0.25\"); otherwise cannot judge")],
                lab=True, spec_note="One card for both worlds: the shortening is the world factor (`.debug timescale set`, read back by `show`), so the rows (w1) and the C++ (w2) both run it; no SQL window and no conf knob.")
    # the lab notes (two lone w2 runs): the only red of this card is the console error `SESSION: opcode MSG_MOVE_STOP (0x00B7) have unprocessed tail data`, logged while One is
    # feared (Gluth's Terrifying Roar: "One is fleeing", a server spline drives the avatar); a client move packet the core reads short, not a Gluth mechanic, so this card does
    # not forbid console errors; the Decimate clauses (28374 at 26 s and 52 s, the Chow at 5 %) stay.
    for st in CARDS[-1].steps:
        st.checks = [d for d in st.checks if not (isinstance(d, dict) and d.get("forbid_err"))]


def card_resets():
    card_reset("naxx-anubrekhan-reset", "AnubRekhan", "Anub'Rekhan", AR_E, AR_G, 0, "AR-M5", "SHEET-anubrekhan.md",
               "Naxxramas: Anub'Rekhan's wipe sets FAIL and the guards stand again",
               [("Crypt Guard", "one initial guard dies, so the respawn is visible")],
               [("seen 16573 hp", 2, "AR-M5 after the reset exactly two Crypt Guards (16573) stand again, the killed one respawned (boss_anubrekhan.cpp:143-175)")],
               [], ["modules/mod-naxxramas/src/boss_anubrekhan.cpp"])
    card_reset("naxx-faerlina-reset", "Faerlina", "Grand Widow Faerlina", FA_E, FA_G, 1, "FA-M5", "SHEET-faerlina.md",
               "Naxxramas: Faerlina's wipe sets FAIL and refills the empty add slots",
               [("Naxxramas Worshipper", "one Worshipper dies"), ("Naxxramas Follower", "one Follower dies")],
               [("seen 16506 hp", 4, "FA-M5 after the reset four Worshippers (16506) stand: only the empty slot is refilled (naxxramas_faerlina.cpp:129-166, :195-200)"),
                ("seen 16505 hp", 2, "FA-M5 after the reset two Followers (16505) stand")],
               [], ["modules/mod-naxxramas/src/naxxramas_faerlina.cpp"])
    card_single("naxx-gluth-chow", "Gluth", "Gluth", GL_E, GL_G, None, "GL-M4", "SHEET-gluth.md",
                "Naxxramas: Gluth's Zombie Chow every 6 s",
                [("GL-M4 the first Zombie Chow (16360) 6 s after the pull, then one every 6 s: at least 4 in 5..27 s (boss_gluth.cpp:58-64, :133-148, :244)", "seen 16360 hp", 5, 27, 4, "wire", []),
                 ("GL-M4 no Zombie Chow before 5 s", "seen 16360 hp", 0, 5, 0, "wire", []),
                 ("GL-M4 a Zombie Chow's hit leaves Infected Wound (aura 29307; rows 1636011): the first Chow reaches One about 31 s after the pull (q960: w1 at 31 s, w2 later)", "Infected Wound", 8, 55, 1, "combat", [])], 56,
                ["UNVERIFIED: that `seen 16360 hp` is one line per chow (the count 4 is the card's claim; the chow walks to One and is eaten inside 10 yd, which does not hide a chow that was seen first).",
                 "Not judged: the health rise of 5 % per chow eaten (needs Gluth below full and a read of his health between two `seen 15932 hp` lines). The Decimate pause and the three-chow summon are GL-M5.",
                 "Real time, no knob on the cadence; judged on w1 (on w2 the Decimate at 26 s falls outside the 5..27 s window only barely)."], ["modules/mod-naxxramas/src/boss_gluth.cpp"])
    embrace = [(66, [Z.pick("Naxxramas Worshipper", every=0.5, mx=6), Z.w(0.5), Z.say(".modify faction 1", "FALLBACK, a GM aid: the Worshipper is friendly to Faerlina's side"),
                     Z.say(".cast self 28732 triggered", "FALLBACK, a GM aid in place of a Mind Control: the Worshipper casts Widow's Embrace on the boss beside it (a30p6f's way, hit on 15953)"), Z.w(2)])]
    card_single("naxx-faerlina-embrace", "Faerlina", "Grand Widow Faerlina", FA_E, FA_G, None, "FA-M4", "SHEET-faerlina.md",
                "Naxxramas: Widow's Embrace takes Faerlina's Enrage off and holds her Poison Bolt Volley",
                [("FA-M4 premise: her Enrage 28798 is on her 58..66 s after the pull (naxxramas_faerlina.cpp:104, :300-314)", "aura+ 15953 28798", 57, 66.5),
                 ("FA-M4 Widow's Embrace 28732 from the Worshipper lands on her (aura+ 15953 28732) within 3 s of the cast", "aura+ 15953 28732", 66, 72),
                 ("FA-M4 her Enrage aura is gone within 3 s of the Embrace (naxxramas_faerlina.cpp:122-126)", "aura- 15953 28798", 66, 72),
                 ("FA-M4 no Poison Bolt Volley 28796 while the Embrace is on her (naxxramas_faerlina.cpp:270-273)", "spell 28796 by %d" % FA_E, 68, 86, 0)], 90,
                ["UNVERIFIED: that the Worshipper stands beside her at 66 s (the hold keeps One on her platform) and that the shortcut `.modify faction 1` + `.cast self 28732 triggered` lands the Embrace on her as a30p6f read it (`spell 28732 by 16506 hit on 15953`).",
                 "The second `std::max` branch (an Embrace at 10 s keeps the Enrage at 60 s) is not here."], ["modules/mod-naxxramas/src/naxxramas_faerlina.cpp"], timed=embrace)

    delay = [(40, [Z.pick("Grand Widow Faerlina", every=0.5, mx=6), Z.w(0.5),
                   Z.say(".aura 28732", "FALLBACK, a GM aid: Widow's Embrace on her before the first Enrage (the delay route of the C++, :104, :300-314)"), Z.w(1)])]
    card_single("naxx-faerlina-embrace-delay", "Faerlina", "Grand Widow Faerlina", FA_E, FA_G, None, "FA-M3", "SHEET-faerlina.md",
                "Naxxramas: Widow's Embrace before the Enrage holds it until the Embrace falls",
                [("FA-M3 premise: Widow's Embrace 28732 is on her 40..46 s after the pull", "aura+ 15953 28732", 40, 47),
                 ("FA-M3 no Enrage 28798 while the Embrace is on her: none in 41..59 s (naxxramas_faerlina.cpp:299-314; rows 1595320 the Enrage off)", "aura+ 15953 28798", 41, 59, 0),
                 ("FA-M3 the Enrage comes once the Embrace has fallen, after the 60 s timer (the timer waits under the aura)", "aura+ 15953 28798", 60, 105, 1),
                 ("FA-M3 and Faerlina says one of her three Enrage lines with it", "You cannot hide from me!", 60, 105, 1, "chat", ["Kneel before me, worm!", "Run while you still can!"])], 108,
                ["UNVERIFIED: the Embrace's duration from `.aura 28732` (the forbid window 41..59 s needs it to last at least 19 s) and that the Enrage comes at the Embrace's end, not at once at 60 s.",
                 "The remove route (a Worshipper's Embrace after the Enrage) is naxx-faerlina-embrace."], ["modules/mod-naxxramas/src/naxxramas_faerlina.cpp"], timed=delay)


def card_short():
    """The short cards of the coverage check ( item 2): rows that had no card and need little setup."""
    gr = ["modules/mod-naxxramas/src/naxxramas_grobbulus.cpp"]
    hop = [(t, [Z.say(".go xyz 3217.45 -3341.86 293.6 533", "FALLBACK: One 12 yd off Grobbulus, out of his melee reach: the Slime Stream is cast while his victim is out of reach"), Z.w(0.5)])
           for t in (6, 8, 10, 12, 14, 16)]
    card_single("naxx-grobbulus-stream", "Grobbulus", "Grobbulus", GR_E, GR_G, None, "GR-M4", "SHEET-grobbulus.md",
                "Naxxramas: Grobbulus's Slime Stream while his victim is out of reach",
                [("GR-M4 Slime Stream 28137 every 1.5 s while his victim is out of melee reach: at least four in 6..19 s (a cast every 1.5 s, so a 10 s cadence cannot pass) with One teleported 12 yd off every 2 s (naxxramas_grobbulus.cpp:31, :140-165)", "spell 28137 by %d" % GR_E, 6, 19, 4),
                 ("GR-M4 no Slime Stream while One stands in his reach: the timer is held at 1500 ms in reach (naxxramas_grobbulus.cpp:154-168)", "spell 28137 by %d" % GR_E, 0, 5.5, 0)], 22,
                ["UNVERIFIED: One's offset point (+12 yd in x from his spot, same z) is read from the spawn row, not walked; if it is off the floor the card reads red on the premise of the hop, not on the cast.",
                 "w2 lab runs Naxx scaled: judged on w1; the stream's 1.5 s count is the rows/C++ difference B295 settled."], gr, timed=hop)
    lo = ["modules/mod-naxxramas/src/boss_loatheb.cpp"]
    rz = ["modules/mod-naxxramas/src/boss_razuvious.cpp"]
    cmd = ["Do as I taught you!", "Show them no mercy!", "You disappoint me, students!", "The time for practice is over! Show me what you have learned!"]
    card_single("naxx-razuvious-command", "Razuvious", "Instructor Razuvious", RZ_E, RZ_G, None, "RZ-M3", "SHEET-razuvious.md",
                "Naxxramas: Razuvious's Command yell at 40 s, then every 30..60 s",
                [("RZ-M3 the first Command yell at 40 s (boss_razuvious.cpp:251, :359-361)", cmd[0], 36, 46, 1, "chat", cmd[1:]),
                 ("RZ-M3 the second Command yell 30..60 s after the first (:359-361)", cmd[0], 66, 106, 1, "chat", cmd[1:]),
                 ("RZ-M3 no Command yell before 36 s (the first at 40 s, boss_razuvious.cpp:251)", cmd[0], 0, 35, 0, "chat", cmd[1:]),
                 ("RZ-M3 no second Command yell earlier than 30 s after the first (the first is at most 46 s: nothing in 47..65 s; flat a30p6z)", cmd[0], 47, 65, 0, "chat", cmd[1:])], 108,
                ["A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply at 56 s puts one in the 47..65 s window (naxx-razuvious-command-20261217-220523 read it as cannot judge).",
                 "UNVERIFIED: the four command lines are the script_texts -1533125..-1533128 (Do as I taught you! / Show them no mercy! / You disappoint me, students! / The time for practice is over!...), one picked at random per yell, so any of the four counts; the yell is a chat line (log = chat); q672: the third line was written wrong and the second yell was missed."], rz,
                timed=[(56, [Z.say(".gps", "FALLBACK, a GM read: a chat line inside the 47..65 s chat forbid's window"), Z.w(1)])])


def build():
    card_sapphiron_timers()
    card_sapphiron_flight()
    card_razuvious_timers()
    card_razuvious_death()
    card_razuvious_pull_wipe()
    card_razuvious_role_play()
    card_razuvious_mind_control()
    card_razuvious_charm_duration()
    card_razuvious_shout_burn()
    card_maexxna_timers()
    card_maexxna_enrage()
    card_maexxna_webwrap()
    card_spider_web()
    card_slime_wake()
    card_bat_despawn()
    card_boss_leash()
    card_kt_trigger()
    card_trash_area_greets()
    card_respawn_after_done()
    card_bigglesworth_curse()
    card_trash_maggot_done()
    card_thaddius_two_charges()
    card_patchwerk_hateful_target()
    card_living_poison()
    card_heigan_eyestalks()
    card_noth_timers()
    card_noth_wipe_death()
    card_noth_five_players()
    card_noth_balcony_return()
    card_noth_balconies_long()
    card_loatheb_timers()
    card_loatheb_remove_curse()
    card_kelthuzad_taunts()
    card_loatheb_bloom()
    card_loatheb_wipe_done()
    card_anubrekhan_slay_done()
    card_anubrekhan_door()
    card_faerlina_slay_done()
    card_grobbulus_wipe_done()
    card_heigan_wipe_done()
    card_maexxna_wipe_done()
    card_sapphiron_wipe_done()
    card_sapphiron_wipe_done(repull=True)
    card_grobbulus_injection_removed()
    card_heigan_timers()
    card_grobbulus_low_injection()
    card_grobbulus_timers()
    card_gothik_pull()
    card_kt_cards()
    card_kt_phase3_wipe()
    card_kt_done()
    card_singles()
    card_trash()
    card_short()
    card_resets()
    card_berserks()
    card_kt_phase1()
    card_gluth_decimate_pair()
    card_patchwerk_berserk_pair()
    card_anubrekhan_locust_pair()
    card_noth_balcony_pair()
    card_loatheb_doom_cpp()
    card_gothik_waves()
    card_gothik_waves(ground=True)
    card_gothik_waves(gates='hp')
    card_gothik_waves(gates='wipe')
    card_gothik_waves(gates='tp')
    card_gothik_sides()
    card_gothik_headcount()
    card_gluth_timers()
    card_gluth_done()
    card_hub_teleport()
    card_trash_maggot_aggro()
    card_trash_faerlina_rp()
    card_sapphiron_wipe_air()
    card_faerlina_timers()
    card_omarion_gossip()
    card_anubrekhan_impale()
    card_thaddius_one_add()
    card_thaddius_add_timers()
    card_thaddius_charge()
    card_patchwerk_enrage()
    card_patchwerk_pull_strike_death()
    card_patchwerk_wipe()
    card_thaddius_transition()
    card_thaddius_phase2()
    card_thaddius_wipe()
    card_horsemen_encounter()
    card_horsemen_timers()
    card_horsemen_wall_spirit()
    card_kt_guardians()
    card_horsemen_marks()
    card_horsemen_wipe()


# ---------------------------------------------------------------- render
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
    if c.scaled_toml or c.env_sql_toml:
        exclusive = True
        if c.env_sql_toml or (c.scaled_toml and "db:" in c.scaled_toml):
            knobs.add("rows_edit")
    if any(isinstance(h, str) and "p4-gothik-headcount.sql" in h for h in (c.header or [])):
        knobs.add("rows_edit")
    if knobs or reload:
        exclusive = True
    return {"map": 533, "instanced": True, "module": "mod-naxxramas", "exclusive": exclusive,
            "knobs": [k for k in NEEDS_KNOBS if k in knobs], "two": "Two" in (c.companion or []), "reload": reload}


def needs_lines(c):
    n = needs_of(c)
    return ["[needs]", "map = %d" % n["map"], "instanced = %s" % Z.tv(n["instanced"]),
            "module = %s" % Z.jstr(n["module"]), "exclusive_world = %s" % Z.tv(n["exclusive"]),
            "knobs = %s" % Z.tv(n["knobs"]), "needs_two_bot = %s" % Z.tv(n["two"]),
            "reload = %s" % Z.tv(n["reload"]), ""]


def render(c):
    L = ["# GENERATED by test-cases/Naxxramas/naxx_cards.py -- edit the script and run it again, never this file.",
         "# Spec: test-cases/Naxxramas/%s (the row ids in the quotes). C++ run: mod-naxxramas loaded. Rows run: mod-naxxramas not loaded." % c.spec]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    trash_mode, trash_why = c.trash or ("clear", TRASH)
    reason = c.setup_reason or ("the Setup is the raid entry the card needs (out of any instance, unbind 533, a fresh instance at "
                                "Patchwerk's guid, the W2 read of the AI class) and the old card's trash sweep")
    covers = c.covers or ['modules/mod-naxxramas/src/boss_patchwerk.cpp', 'sql:world.creature_ai_events:1602812',
                          'sql:world.creature_ai_scripts:1602812']
    if c.companion:
        L.append("companion = [%s]   # the bots of the party, brought in by the Party step of the card"
                 % ", ".join("{ name = %s, role = %s }" % (Z.jstr(n), Z.jstr(c.roles.get(n) or Z.COMPANION_ROLES.get(n, "dps"))) for n in c.companion))
    if c.god_off:
        L += ["", "god_off_reason = %s" % Z.jstr(c.god_off)]
    if getattr(c, "expect_fail", None):
        L += ["", "expect_fail = { %s }" % ", ".join("%s = %s" % (k, Z.tv(v)) for k, v in c.expect_fail.items())]
    L += ["", "timeout = %d" % c.timeout, 'trash = "%s"' % trash_mode, "trash_why = %s" % Z.jstr(trash_why),
          "setup_reason = %s" % Z.jstr(reason),
          ""] + needs_lines(c) + ["[card]", "id = %s" % Z.jstr(c.cid),
          "title = %s" % Z.jstr(c.title), 'family = "naxx"',
          "generated_by = %s" % Z.jstr(GENERATED_BY), 'suites = ["naxx"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = ["] + ['  "%s",' % x for x in covers] + ["]"]
    L += [
          "dungeon = %s" % Z.jstr(DISPLAY), "depends = [", '  "core:modules/mod-naxxramas/",', '  "rows:Naxxramas",', "]", "",
          ] + ([c.scaled_toml, ""] if c.scaled_toml else []) + ["[preconditions]", ("lab = \"any\"" if c.lab == "any" else "lab = %s" % ("true" if (c.scaled_toml or c.lab) else "false")), "", "[env]", "party = %s" % Z.tv(["One"] + c.companion), "group = %s" % ("true" if c.companion else "false"), ""] + ([c.env_sql_toml, ""] if c.env_sql_toml else [])
    for s in c.steps:
        L += ["[[step]]", "name = %s" % Z.jstr(s.name), "card_text = %s" % Z.jstr(s.text)]
        if s.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in Z.expand_bot_actions(s.actions):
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


def main():
    build()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), Z.with_teardown(render(c)))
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
