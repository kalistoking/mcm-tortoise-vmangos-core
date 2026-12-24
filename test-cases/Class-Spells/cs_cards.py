#!/usr/bin/env python3
"""Class spell cards: one card per behaviour of a class spell script.

The expectation of every card is the Tortoise behaviour, read from the Tortoise core (`src/...` paths below are that
tree) and its world data (`spell_template`), never from the reference core. One card plays C++ and rows worlds alike.

A card is played by the spell's own class, and every spell under test is a real cast (`CastSpellByName`): its cost,
cooldown, stance, range and facing apply, and a miss or resist is tried again. No card says `.cast`. The GM lines are
aids for the preparation only (learning the spell, clearing a cooldown, filling rage or mana, the target's health).
The casters' own characters (Arkano, Morta, Warlo, Shamo) are seeded by trt's `scripts/lab_seed_chars.py`.

    python test-cases/Class-Spells/cs_cards.py            # writes the cards
    python test-cases/Class-Spells/cs_cards.py --check    # fails when a card differs from what the script writes
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = "core:test-cases/Class-Spells/cs_cards.py"
FLOOR = ".go xyz -11885 -1236 85.39 0"
# The unit the spells are cast at: a plain hostile melee beast (creature 681, level 30) with no script, AI or spell
# list. The engineering Target Dummy does not serve: its script kills it after 15 s and it never swings.
DUMMY = "Young Stranglethorn Tiger"


def q(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def say(cmd, why):
    return "{ say = %s },   # FALLBACK, %s" % (q(cmd), why)


def lua(code, why=""):
    return "{ lua = %s },%s" % (q(code), "   # " + why if why else "")


def until(code, every, mx, why="", face=False):
    return "{ until = %s, every = %s, max = %d%s },%s" % (q(code), every, mx, ", face = true" if face else "",
                                                          "   # " + why if why else "")


def wait(seconds):
    return "{ wait = %s }," % seconds


def mark(name):
    return "{ mark = %s }," % q(name)


# ---- client-side helpers --------------------------------------------------------------------------------------------

HELPERS = (
    "trtL = {} "
    "if not trtF then trtF = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_SPELL_SELF_DAMAGE', 'CHAT_MSG_SPELL_SELF_BUFF', "
    "'CHAT_MSG_SPELL_PERIODIC_CREATURE_DAMAGE', 'CHAT_MSG_SPELL_PERIODIC_SELF_BUFFS' }) do trtF:RegisterEvent(e) end "
    "trtF:RegisterEvent('PLAYER_ENTER_COMBAT') trtF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtF:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false else table.insert(trtL, tostring(arg1)) end end) end "
    # every number captured by pattern p in the lines since the last trtclear()
    "function trtclear() trtL = {} return 'clear' end "
    "function trtall(p) local r = {} for i = 1, table.getn(trtL) do local _, _, n = string.find(trtL[i], p) "
    "if n then table.insert(r, tonumber(n)) end end return r end "
    "function trtfirst(p) return trtall(p)[1] end "
    "function trtcount(p) local c = 0 for i = 1, table.getn(trtL) do if string.find(trtL[i], p) then c = c + 1 end end "
    "return c end "
    # the `.list auras` answer since the last trtclear(): stacks of spell id, -1 when absent, -2 when no answer
    "function trtau(id) if trtcount('auras:') == 0 then return -2 end for i = 1, table.getn(trtL) do "
    "if string.find(trtL[i], 'id: ' .. id .. ' eff: ') then local _, _, s = string.find(trtL[i], 'stacks: (%d+)') "
    "return tonumber(s) or 0 end end return -1 end "
    "function trtequip(id) local worn = GetInventoryItemLink('player', 16) "
    "if worn and string.find(worn, 'item:' .. id .. ':') then return true end "
    "for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':') then UseContainerItem(b, s) return false end end end return false end "
    # puts a carried item on; true once none of it is left in the bags
    "function trtwear(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':') then UseContainerItem(b, s) return false end end end return true end "
    "function trtap() local b, p, n = UnitAttackPower('player') return b + p + n, b end "
    "return 'helpers'"
)


def base_setup(dummy):
    acts = [
        mark("s0"),
        say(".gm on", "setup: GM for the hops and the reads"),
        wait(1),
        say(".god on", "setup: the fights are read, not survived"),
        wait(1),
        say(".gm visible on", "setup: visible (the lab account logs in GM-invisible)"),
        wait(0.5),
        lua(HELPERS, "the card's Lua helpers"),
    ]
    if dummy:
        acts += [
            say(FLOOR, "setup: outdoors on the old ZG exit floor"),
            wait(5),
            until("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') ClearTarget() return false end "
                  "TargetByName('%s', true) return false" % (DUMMY, DUMMY), 0.5, 30, "leftover dummies are deleted"),
            say(".npc add 681", "setup: the target (creature 681, level 30) where the character stands"),
            wait(1.5),
            lua("ClearTarget() return 'clear'"),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true"
                  % (DUMMY, DUMMY), 0.5, 20),
            say(".npc movetype idle", "setup: the target does not wander"),
            wait(0.5),
            say(".modify hp 100000", "setup: the target survives every hit of the card"),
            wait(1),
            "{ step_back = 3 },   # the player steps off the target, so that it can be faced",
            '{ face = "target" },',
        ]
    acts.append(mark("su"))
    return acts


SEL_SELF = lua("TargetUnit('player') return 'self'")
SEL_DUMMY = until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true"
                  % (DUMMY, DUMMY), 0.5, 20, "the target is picked")
GM_OFF = [say(".gm off", "a player for the hit (GM mode is friendly to the target and skipped by harmful spells)"), wait(0.5)]
GM_ON = [say(".gm on", "GM again"), wait(0.5)]


def cast(spell_name):
    """A real cast by the character, on its current target (or itself, for a self spell)."""
    return lua("CastSpellByName('%s') return 'cast'" % spell_name, "a real cast: " + spell_name)


def ready(*learn, mana=False):
    """Preparation on the character itself: the spells are learnt, cooldowns of an earlier run are cleared."""
    acts = [SEL_SELF]
    for entry in learn:
        acts += [say(".learn %d" % entry, "a GM aid: the character has the spell"), wait(0.5)]
    acts += [say(".cooldown", "a GM aid: no cooldown left from an earlier run"), wait(0.5)]
    if mana:
        acts += [say(".modify mana 5000", "a GM aid: mana for every try, each cast still pays its cost"), wait(0.5)]
    return acts


def auras(who_select, tag):
    """`.list auras` of the unit `who_select` picks, collected afresh."""
    return [who_select, wait(0.3), lua("return trtclear()"), say(".list auras", "a GM read: the unit's auras as the server holds them"),
            wait(1.5)]


def equip(item):
    return [SEL_SELF, say(".additem %d" % item, "a GM aid: the weapon of the card"), wait(1),
            until("return trtequip(%d)" % item, 1, 6, "the weapon is in the main hand")]


def verdict(expr, tag):
    """A Lua line `<tag> ok ...` or `<tag> bad ...`, the values named either way."""
    return lua(expr, "the verdict line of " + tag)


def expect(tag, after, text, premise=False, within=5):
    extra = "premise = true, " if premise else ""
    label = "Premise: " if premise else "Expected: "
    return ('{ expect = %s, log = "lua", after = %s, within = %s, min = 1, %squote = %s },'
            % (q(tag + " ok"), q(after), within, extra, q(label + text)))


NOERR = '{ forbid_err = true, log = "console", quote = "Must not: a console error while the card plays" },'


def cleanup(dummy, extra=()):
    acts = [mark("e0")] + GM_ON + [SEL_SELF]
    acts += list(extra)
    if dummy:
        acts += [
            say(FLOOR, "End: back at the target"),
            wait(3),
            lua("ClearTarget() return 'clear'"),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true"
                  % (DUMMY, DUMMY), 0.5, 12),
            say(".npc delete", "End: the target goes"),
            wait(1),
        ]
    return acts


class Card:
    def __init__(self, cid, title, lead, dummy, header, covers, module, steps, end=(), duration="s", timeout=300):
        self.cid, self.title, self.lead, self.dummy = cid, title, lead, dummy
        self.header, self.covers, self.module, self.steps = header, covers, module, steps
        self.end, self.duration, self.timeout = list(end), duration, timeout

    def text(self):
        out = io.StringIO()
        w = lambda s="": out.write(s + "\n")
        w("# GENERATED by test-cases/Class-Spells/cs_cards.py -- edit the script and run it again, never this file.")
        w("# Expectation = the Tortoise behaviour (paths are the Tortoise core tree; rows are its spell_template).")
        for line in self.header:
            w("# " + line)
        w("# Lead faction: %s, %s (%s); the spell needs no faction content beyond what the steps name."
          % (self.lead, CLASSES[self.lead][0], CLASSES[self.lead][1]))
        w()
        w("timeout = %d" % self.timeout)
        w('trash = "keep"')
        w('trash_why = "the card kills nothing; the only unit near is the one it adds and removes"')
        w('setup_reason = "the Setup is the hop to the floor and the spawn of the unit the spell needs"')
        w()
        w("[needs]")
        w("map = 0")
        w("instanced = false")
        w("exclusive_world = false")
        w("knobs = []")
        w("needs_two_bot = false")
        w("reload = false")
        w()
        w("[card]")
        w("id = %s" % q(self.cid))
        w("title = %s" % q(self.title))
        w('family = "cls"')
        w("generated_by = %s" % q(GEN))
        w('suites = ["Class-Spells"]')
        w("duration = %s" % q(self.duration))
        w("covers = [")
        for c in self.covers:
            w("  %s," % q(c))
        if self.module:
            w("  %s," % q("modules/%s/src/%s.cpp" % (self.module, self.module.replace("-", "_"))))
        w("]")
        w('dungeon = "Class spells"')
        if self.module:
            w("depends = [")
            w("  %s," % q("core:modules/" + self.module))
            w("]")
        w()
        w("[preconditions]")
        w('lab = "any"')
        w()
        w("[env]")
        w("party = [%s]" % q(self.lead))
        w("group = false")
        self._step(w, "Setup", "Setup: GM, helpers" + (", the target at the character's feet" if self.dummy else ""),
                   base_setup(self.dummy), [NOERR], control=True)
        for name, card_text, actions, checks in self.steps:
            self._step(w, name, card_text, actions, checks + [NOERR])
        self._step(w, "End", "End: GM on, what the card added is removed",
                   cleanup(self.dummy, self.end), [NOERR], control=True)
        return out.getvalue()

    @staticmethod
    def _step(w, name, card_text, actions, checks, control=False):
        w()
        w("[[step]]")
        w("name = %s" % q(name))
        w("card_text = %s" % q(card_text))
        if control:
            w("control = true")
        w("actions = [")
        for a in actions:
            w("  " + a)
        w("]")
        w("checks = [")
        for c in checks:
            w("  " + c)
        w("]")


CLASSES = {
    "One": ("Human Warrior", "Alliance"), "Orko": ("Orc Warrior", "Horde"), "Pali": ("Human Paladin", "Alliance"),
    "Arkano": ("Human Mage", "Alliance"), "Morta": ("Undead Priest", "Horde"), "Warlo": ("Human Warlock", "Alliance"),
    "Shamo": ("Orc Shaman", "Horde"),
}


def spell(entry):
    return "sql:world.spell_template:entry=%d" % entry


# ---- warrior --------------------------------------------------------------------------------------------------------

def execute_prep():
    """Battle Stance, Execute rank 1; the dagger One wears is the melee weapon."""
    return ready(5308) + [cast("Battle Stance"), wait(1.5)]


def execute_loop(rage):
    """The target at 15 %, then sets `rage` and casts Execute until one plain hit is read; reads the rage left."""
    return [
        lua("trtclear() trtE = 0 trtR = nil return 'loop'"),
    ] + GM_OFF + [
        SEL_DUMMY,
        say(".modify hp 100000", "a GM aid: full health first"),
        say(".damage 85000", "a GM aid: the target drops below the 20 % Execute asks for (GM off, or it evades and heals)"),
        wait(2),
        until("if trtfirst('Execute hits %s for (%%d+)') then trtR = UnitMana('player') return true end "
              "trtE = trtE + 1 local ph = math.mod(trtE, 5) "
              "if ph == 1 then TargetUnit('player') SendChatMessage('.modify rage %d', 'SAY') "
              "elseif ph == 2 then TargetByName('%s', true) CastSpellByName('Execute(Rank 1)') end "
              "return false" % (DUMMY, rage, DUMMY), 0.4, 90, "rage is set, then Execute is cast, until a plain hit shows",
              face=True),
    ] + GM_ON


def execute_verdict(tag, low, high):
    return verdict("local d = trtfirst('Execute hits %s for (%%d+)') or -1 "
                   "return '%s' .. ((d >= %d and d <= %d) and ' ok' or ' bad') .. ' damage ' .. d" % (DUMMY, tag, low, high), tag)


def card_exec_rage():
    return Card(
        "cls-exec-rage", "Class spells / warrior Execute: the hit grows by 3 damage per rage point left", "One", True,
        ["Script names: spell_warrior_execute / spell_warrior_execute_trigger (reference: spell_warrior_execute_dummy, _damage).",
         "src/scripts/spells/spell_warrior.cpp:234 spell_warrior_execute: damage = effect 1 value + rage(x10) * DmgMultiplier1,",
         "cast as 20647. spell_template 5308: basePoints 124 (125), dmgMultiplier 0.3, i.e. 3 damage per rage point; cost 15",
         "rage, taken before the effect runs (src/game/Spells/Spell.cpp cast: TakePower before handle_immediate).",
         "So: 20 rage gives 125 + 5 x 3 = 140, 100 rage gives 125 + 85 x 3 = 380. Bounds allow for the target's armor."],
        [spell(5308), spell(20647)], "mod-spells-warrior",
        [("Low", "Execute with 20 rage on the target below 20 % health",
          execute_prep() + execute_loop(20) + [mark("lo"), execute_verdict("cls-low", 95, 165)],
          [expect("cls-low", "lo", "with 5 rage left over the plain hit is about 140 (rank 1)")]),
         ("High", "Execute with 100 rage",
          execute_loop(100) + [mark("hi"), execute_verdict("cls-high", 270, 420)],
          [expect("cls-high", "hi", "with 100 rage the plain hit is about 380 (125 + 85 x 3)")])])


def card_exec_spend():
    return Card(
        "cls-exec-spend", "Class spells / warrior Execute: all rage left is spent by the hit", "One", True,
        ["Script name: spell_warrior_execute_trigger (reference: spell_warrior_execute_damage).",
         "src/scripts/spells/spell_warrior.cpp:225: 20647's damage calculation sets the caster's rage to 0.",
         "The cast itself costs 15 of the 80; the other 65 are gone only through the script (rage from the target's",
         "own hits stays far below the bound)."],
        [spell(5308), spell(20647)], "mod-spells-warrior",
        [("Spend", "Execute with 80 rage, the rage is read right after the hit",
          execute_prep() + execute_loop(80) + [mark("sp"), verdict(
              "local r = trtR or -1 return 'cls-spent' .. ((r >= 0 and r < 20) and ' ok' or ' bad') .. ' rage ' .. r", "spent")],
          [expect("cls-spent", "sp", "after Execute the rage bar is (near) empty, not the 65 left after the cost")])])


# Battlegear of Wrath: bracers, belt, legs, helm, gauntlets (set 218; ItemSet.dbc gives 21890 at five pieces).
WRATH = (16959, 16960, 16962, 16963, 16964)


def card_wrath():
    wear = [SEL_SELF, say(".learn 750", "a GM aid: plate mail"), wait(0.5)]
    for item in WRATH:
        wear += [say(".additem %d" % item, "a GM aid: a piece of the set"), wait(0.5),
                 until("return trtwear(%d)" % item, 1, 6, "the piece is put on")]
    swing = until(
        "if trtcount('You gain Warrior') >= 1 then return true end trtE = trtE + 1 local ph = math.mod(trtE, 4) "
        "if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
        "if ph == 1 then TargetUnit('player') SendChatMessage('.modify rage 100', 'SAY') TargetByName('%s', true) "
        "elseif ph == 2 then CastSpellByName('Heroic Strike') if not trtSwing then AttackTarget() end end "
        "return false" % (DUMMY, DUMMY, DUMMY), 0.5, 240, "Heroic Strike on every swing until the set's proc", face=True)
    return Card(
        "cls-wrath", "Class spells / warrior's Wrath: the five-piece Wrath proc grants the rage-discount buff 21887", "One", True,
        ["Script name: spell_warrior_warriors_wrath on 21977 (reference: spell_warrior_wrath).",
         "src/scripts/spells/spell_warrior.cpp:255: 21977's dummy effect casts 21887. The five-piece bonus of Battlegear",
         "of Wrath (set 218) is 21890, spell_template: 20 % proc chance, triggers 21977; 21887 is a flat cost modifier",
         "(-5 rage, 1 charge). The player wears the pieces and uses his own ability."],
        [spell(21890), spell(21977), spell(21887)], "mod-spells-warrior",
        [("Wear", "One puts on five pieces of Battlegear of Wrath; the set aura is read",
          wear + [wait(1)] + auras(SEL_SELF, "s") + [mark("se"), verdict(
              "local s = trtau(21890) return 'cls-set' .. ((s >= 0) and ' ok' or ' bad') .. ' aura ' .. s", "set")],
          [expect("cls-set", "se", "the five-piece aura 21890 is on One", premise=True)]),
         ("Proc", "One fights the target with Heroic Strike until the buff shows",
          GM_OFF + [SEL_DUMMY] + [lua("trtclear() trtE = 0 return 'loop'"), swing] + GM_ON +
          [mark("wr"), verdict("local c = trtcount('You gain Warrior') return 'cls-wrath' .. ((c >= 1) and ' ok' or ' bad') .. ' ' .. c", "wrath")],
          [expect("cls-wrath", "wr", "the ability's proc gives the buff (21887)")])],
        end=[say(".additem %d -1" % item, "End: the set piece goes") for item in WRATH], duration="m")


def card_bloodfury():
    fury = ready() + [say(".unaura 23234", "setup: no old buff"), wait(1),
            lua("local t, b = trtap() trtA0 = t trtB0 = b return 'ap before ' .. t .. ' base ' .. b"),
            cast("Blood Fury"), wait(2),
            lua("local t = trtap() trtA1 = t return 'ap after ' .. t")]
    return Card(
        "cls-bloodfury", "Class spells / orc Blood Fury: attack power +60 % of base, healing debuff, no penalty after", "Orko", False,
        ["Script name: none in Tortoise (reference: spell_warrior_blood_fury on 23234); the core does it.",
         "src/game/Spells/SpellEffects.cpp:864 (20572): casts 23230, then 23234 with value = 60 % of the base attack power",
         "(value of 20572 at level 60 = 60). 23234 lasts 15 s; Tortoise has no code at its removal.",
         "The tooltip promises a level-scaled bonus and spell damage; the code gives neither (spell damage effect is 0)."],
        [spell(20572), spell(23234), spell(23230)], "",
        [("Fury", "Orko casts Blood Fury; attack power and auras are read",
          fury + [mark("bf"), verdict(
              "local d = trtA1 - trtA0 local w = math.floor(trtB0 * 0.6) "
              "return 'cls-ap' .. ((math.abs(d - w) <= 2) and ' ok' or ' bad') .. ' gain ' .. d .. ' wanted ' .. w", "ap")]
          + auras(SEL_SELF, "bf") + [mark("bfa"), verdict(
              "local a, b = trtau(23234), trtau(23230) "
              "return 'cls-auras' .. ((a >= 0 and b >= 0) and ' ok' or ' bad') .. ' ' .. a .. ' ' .. b", "auras")],
          [expect("cls-ap", "bf", "attack power rises by 60 % of the base attack power"),
           expect("cls-auras", "bfa", "both 23234 and the healing debuff 23230 are on Orko")]),
         ("Expired", "After the buff ran out the attack power is what it was",
          [wait(16), lua("local t = trtap() trtA2 = t return 'ap later ' .. t"), mark("ex"), verdict(
              "local d = trtA2 - trtA0 return 'cls-after' .. ((math.abs(d) <= 2) and ' ok' or ' bad') .. ' diff ' .. d", "after")],
          [expect("cls-after", "ex", "no attack power is taken away when the buff expires")])],
        end=[say(".unaura 23230", "End: the debuff goes")])


# ---- warlock --------------------------------------------------------------------------------------------------------

def card_agony():
    return Card(
        "cls-agony-ramp", "Class spells / Curse of Agony: eight ticks at full value, the last four at one and a half", "Warlo", True,
        ["Script name: spell_warlock_curse_of_agony (no reference twin: the reference's spell_warlock_curse_of_agony_dummy",
         "is the test spell 18280, which Tortoise has no script for).",
         "src/scripts/spells/spell_warlock.cpp:513: bonus = (-1 + (tick-1)/4) * base/2, added only when positive: ticks 1-8",
         "are the base value, ticks 9-12 base x 1.5. spell_template 11713: 87 a tick, every 2 s, 24 s.",
         "The vanilla ramp (half, full, one and a half) does NOT happen in this code, although the tooltip says the damage",
         "starts slowly: a red here on a half-value first tick means the world follows the vanilla ramp."],
        [spell(11713)], "mod-spells-warlock",
        [("Ticks", "The curse on the target, all twelve ticks read",
          ready(11713, mana=True) + GM_OFF + [SEL_DUMMY] + [
              lua("trtclear() trtE = 0 return 'loop'"),
              until("if trtcount('from your Curse of Agony') >= 1 then return true end trtE = trtE + 1 "
                    "if math.mod(trtE, 8) == 1 then CastSpellByName('Curse of Agony(Rank 6)') end return false",
                    0.5, 40, "the curse is cast until its first tick shows", face=True),
              wait(24)] + GM_ON + [mark("tk"), verdict(
              "local t = trtall('suffers (%d+) Shadow damage from your Curse of Agony') local n = table.getn(t) local good = n == 12 "
              "for i = 1, n do if i <= 8 then good = good and t[i] >= 86 and t[i] <= 88 else good = good and t[i] >= 129 and t[i] <= 132 end end "
              "return 'cls-ticks' .. (good and ' ok' or ' bad') .. ' ' .. n .. ' : ' .. table.concat(t, ' ')", "ticks")],
          [expect("cls-ticks", "tk", "12 ticks: eight of 87, then four of about 130")])],
        duration="m")


# ---- paladin --------------------------------------------------------------------------------------------------------

def card_forbear_self():
    return Card(
        "cls-forbear-self", "Class spells / Divine Shield puts Forbearance (25771) on the paladin", "Pali", False,
        ["Script name: spell_paladin_invulnerability_forbearance (reference: spell_paladin_bubble).",
         "src/scripts/spells/spell_paladin.cpp:213: the cast adds 25771 as a pre-cast spell on its targets.",
         "Pali casts the rank a level 60 paladin has (1020)."],
        [spell(1020), spell(25771)], "mod-spells-paladin",
        [("Shield", "Pali casts Divine Shield; the auras are read",
          ready(1020) + [say(".unaura 25771", "setup: no old Forbearance"), say(".unaura 1020", "setup: no old shield"), wait(1),
                         cast("Divine Shield"), wait(1.5)] + auras(SEL_SELF, "f") +
          [mark("fb"), verdict("local s = trtau(25771) return 'cls-forbear' .. ((s >= 0) and ' ok' or ' bad') .. ' aura ' .. s", "forbearance")],
          [expect("cls-forbear", "fb", "Forbearance 25771 is on Pali together with the shield")])],
        end=[say(".unaura 1020", "End: the shield goes"), say(".unaura 25771", "End: Forbearance goes")])


def card_forbear_bop():
    npc = "Topper McNabb"
    sel = until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (npc, npc), 0.5, 20)
    return Card(
        "cls-forbear-bop", "Class spells / Blessing of Protection puts Forbearance on the protected unit, not on the paladin", "Pali", False,
        ["Script name: spell_paladin_invulnerability_forbearance (reference: spell_paladin_bubble).",
         "src/scripts/spells/spell_paladin.cpp:213: 25771 is a pre-cast spell of every unit the blessing hits.",
         "The protected unit is Topper McNabb (creature 1402, Stormwind), friendly to the Alliance."],
        [spell(10278), spell(25771)], "mod-spells-paladin",
        [("Blessing", "Pali blesses Topper; his auras and Pali's are read",
          ready(10278) + [say(".go xyz -8791.5 673.5 102.0 0", "setup: beside Topper in Stormwind"), wait(5), sel,
                          say(".unaura 25771", "setup: no old Forbearance"), say(".unaura 10278", "setup: no old blessing"), wait(1),
                          ] + GM_OFF + [lua("ClearTarget() return 'clear'"), sel, '{ face = "target" },',
                                        cast("Hand of Protection"), wait(1.5)] + GM_ON +
          auras(sel, "t") + [lua("trtT = trtau(25771) return 'topper ' .. trtT")] + auras(SEL_SELF, "p") +
          [mark("bop"), verdict("local s = trtau(25771) return 'cls-bop' .. ((trtT >= 0 and s == -1) and ' ok' or ' bad') "
                                ".. ' target ' .. trtT .. ' paladin ' .. s", "bop")],
          [expect("cls-bop", "bop", "Forbearance is on the blessed unit and not on Pali")])],
        end=[sel, say(".unaura 10278", "End: the blessing goes"), say(".unaura 25771", "End: Forbearance goes")])


def card_joc():
    def loop(cycle, stun, mx):
        return until(
            "if trtfirst('Judgement of Command hits %s for (%%d+)') then return true end "
            "trtE = trtE + 1 local ph = math.mod(trtE, %d) "
            "if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "if ph == 1 then CastSpellByName('Seal of Command(Rank 5)') %s"
            "elseif ph == 9 then CastSpellByName('Judgement') end return false"
            % (DUMMY, cycle, DUMMY, DUMMY, "elseif ph == 5 then CastSpellByName('Hammer of Justice') " if stun else ""),
            0.5, mx, "seal, %sjudgement, again until a plain hit shows" % ("stun, " if stun else ""), face=True)
    return Card(
        "cls-joc-stun", "Class spells / Judgement of Command: half damage unless the target is stunned", "Pali", True,
        ["Script name: spell_paladin_judgement_of_command (reference: spell_paladin_judgement_of_command_damage).",
         "src/scripts/spells/spell_paladin.cpp:236: damage x 0.5 when the target is not stunned, then the spell bonuses.",
         "spell_template 20966 (the judgement of seal rank 5, 20920): 339 to 373 at level 60. Bounds of the ratio allow the",
         "spread and the paladin's spell power (added after the halving). Seal of Command is a talent, hence .learn."],
        [spell(20920), spell(20966)], "mod-spells-paladin",
        [("Plain", "Seal of Command and Judgement on the target that is not stunned",
          ready(20920, mana=True) + GM_OFF + [SEL_DUMMY] + [lua("trtclear() trtE = 0 return 'loop'"),
                                                            loop(22, False, 120),
                                                            lua("trtD1 = trtfirst('Judgement of Command hits %s for (%%d+)') return 'plain ' .. trtD1" % DUMMY)],
          []),
         ("Stunned", "Hammer of Justice stuns the target, the same judgement again",
          ready(mana=True) + [SEL_DUMMY, lua("trtclear() trtE = 0 return 'loop'"), loop(130, True, 300)] + GM_ON +
          [mark("jc"), verdict(
              "local a = trtD1 local b = trtfirst('Judgement of Command hits %s for (%%d+)') local r = b / a "
              "return 'cls-joc' .. ((r >= 1.6 and r <= 2.3 and a >= 160) and ' ok' or ' bad') .. ' plain ' .. a .. ' stunned ' .. b" % DUMMY, "joc")],
          [expect("cls-joc", "jc", "the stunned hit is about twice the plain one (plain about 170-190, stunned about 340-375)")])],
        duration="m")


def jol_loop():
    """Seal of Light rank 4 and Judgement on the target, Pali swinging, until a heal of Judgement of Light is read."""
    return until(
        "if trtfirst('Judgement of Light heals you for (%%d+)') then return true end "
        "trtE = trtE + 1 if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
        "local ph = math.mod(trtE, 22) "
        "if ph == 1 then CastSpellByName('Seal of Light(Rank 4)') elseif ph == 5 then CastSpellByName('Judgement') end "
        "if math.mod(trtE, 4) == 2 and not trtSwing then AttackTarget() end "
        "return false" % (DUMMY, DUMMY), 0.5, 160, "the judgement stays on the target while Pali swings", face=True)


def jol_fight(store):
    return ready(20349, mana=True) + GM_OFF + [SEL_DUMMY] + [
        lua("trtclear() trtE = 0 return 'loop'"), jol_loop(),
        lua("%s = trtfirst('Judgement of Light heals you for (%%d+)') return 'heal ' .. %s" % (store, store)),
        lua("if trtSwing then AttackTarget() end return 'stop'")] + GM_ON


def card_jol_heal():
    return Card(
        "cls-jol-heal", "Class spells / Judgement of Light rank 4: hitting the judged target heals the attacker for 61", "Pali", True,
        ["Script name: spell_paladin_judgement_of_light_wisdom (reference: spell_paladin_judgement_of_light_proc_aura, _heal).",
         "src/scripts/spells/spell_paladin.cpp:753: on a melee hit taken (50 %), the attacker casts the rank's heal on",
         "itself: 20185->20267, 20344->20341, 20345->20342, 20346->20343. spell_template 20343: 61.",
         "Premise: Pali wears no +healing gear (the bounds allow a little)."],
        [spell(20346), spell(20343)], "mod-spells-paladin",
        [("Judge", "Judgement of Light on the target, Pali hits it until the heal shows",
          jol_fight("trtH") + [mark("jl"), verdict(
              "return 'cls-jol' .. ((trtH >= 58 and trtH <= 80) and ' ok' or ' bad') .. ' heal ' .. trtH", "jol")],
          [expect("cls-jol", "jl", "the attacker is healed for 61 (rank 4, not rank 1's 25)")])],
        duration="m")


def card_jol_t3():
    return Card(
        "cls-jol-t3", "Class spells / Judgement of Light with the flat-heal set aura 28775: the heal does not change", "Pali", True,
        ["Script name: spell_paladin_judgement_of_light_wisdom (reference: spell_paladin_judgement_of_light_heal).",
         "src/scripts/spells/spell_paladin.cpp:779 writes the 28775 bonus into the current base points inside",
         "OnEffectExecute; src/game/Spells/Spell.cpp HandleEffects has computed the effect value before that call, so the",
         "heal keeps its value. Read from the code, not played. The set's tooltip says +20: the reference core adds it,",
         "so a red 'diff 20' here is a world that follows the reference, not Tortoise."],
        [spell(20346), spell(20343), spell(28775)], "mod-spells-paladin",
        [("Bare", "The heal of rank 4 without the set aura",
          [SEL_SELF, say(".unaura 28775", "setup: no set aura")] + jol_fight("trtH1"), []),
         ("Set", "The same with the set aura on Pali",
          [SEL_SELF, say(".aura 28775", "a GM aid: the set's aura"), wait(1)] + jol_fight("trtH2") + [mark("t3"), verdict(
              "local d = trtH2 - trtH1 return 'cls-t3' .. ((d == 0 and trtH1 >= 58 and trtH1 <= 80) and ' ok' or ' bad') "
              ".. ' without ' .. trtH1 .. ' with ' .. trtH2", "t3")],
          [expect("cls-t3", "t3", "the heal with 28775 equals the heal without it (Tortoise as read)")])],
        end=[say(".unaura 28775", "End: the set aura goes")], duration="m")


# ---- mage -----------------------------------------------------------------------------------------------------------

def comb_start():
    return ready(11129, 10207, mana=True) + [
        say(".unaura 11129", "setup: no old Combustion"), say(".unaura 28682", "setup: no old stacks"), wait(1),
        cast("Combustion"), wait(1)]


def fire_until(cond, why):
    """Scorch rank 7 on the target, one cast every 2.5 s, until `cond`."""
    return until("if %s then return true end trtE = trtE + 1 if math.mod(trtE, 5) == 1 then CastSpellByName('Scorch(Rank 7)') end "
                 "return false" % cond, 0.5, 200, why, face=True)


HITS = "trtcount('Your Scorch hits') + trtcount('Your Scorch crits')"

COMB_HEAD = ["Script name: spell_mage_combustion (reference: spell_mage_combustion_proc on 11129, spell_mage_combustion_buff",
             "on 28682). src/scripts/spells/spell_mage.cpp:345; spell_template 11129 (3 charges, triggers 28682 on cast),",
             "28682 (+10 % fire crit a stack); spell_proc_event 11129: fire school. The charges are used by crits only.",
             "Arkano casts Combustion (a talent, hence .learn) and Scorch 10207."]


def card_comb_stacks():
    return Card(
        "cls-comb-stacks", "Class spells / Combustion: every fire hit adds a stack of the crit buff", "Arkano", True, COMB_HEAD,
        [spell(11129), spell(28682)], "mod-spells-mage",
        [("Start", "Combustion on: one stack",
          comb_start() + auras(SEL_SELF, "c") + [mark("c1"), verdict(
              "local a, b = trtau(11129), trtau(28682) return 'cls-one' .. ((a >= 0 and b == 1) and ' ok' or ' bad') .. ' ' .. a .. ' ' .. b", "one")],
          [expect("cls-one", "c1", "11129 and one stack of 28682 after the cast")]),
         ("Two hits", "Two fire hits on the target",
          GM_OFF + [SEL_DUMMY] + [lua("trtclear() trtE = 0 return 'loop'"), fire_until(HITS + " >= 2", "two landed fire spells"),
                                  lua("trtN = " + HITS + " return 'hits ' .. trtN")] + GM_ON + auras(SEL_SELF, "c") +
          [mark("c2"), verdict("local b = trtau(28682) return 'cls-stacks' .. ((b == 1 + trtN) and ' ok' or ' bad') .. ' stacks ' .. b .. ' hits ' .. trtN", "stacks")],
          [expect("cls-stacks", "c2", "the buff has one stack more for each fire hit (3 after two)")])],
        end=[say(".unaura 11129", "End: Combustion goes"), say(".unaura 28682", "End: the stacks go")])


def card_comb_crits():
    crits = "trtcount('Your Scorch crits')"
    return Card(
        "cls-comb-crits", "Class spells / Combustion: the third crit ends it and its buff", "Arkano", True, COMB_HEAD,
        [spell(11129), spell(28682)], "mod-spells-mage",
        [("Crits", "Fire spells on the target until three crits",
          comb_start() + GM_OFF + [SEL_DUMMY] + [lua("trtclear() trtE = 0 return 'loop'"),
                                                 fire_until(crits + " >= 3", "three crits"),
                                                 lua("trtN = " + crits + " return 'crits ' .. trtN")] + GM_ON + [wait(1)] +
          auras(SEL_SELF, "c") + [mark("c3"), verdict(
              "local a, b = trtau(11129), trtau(28682) return 'cls-ended' .. ((trtN == 3 and a == -1 and b == -1) and ' ok' or ' bad') "
              ".. ' crits ' .. trtN .. ' auras ' .. a .. ' ' .. b", "ended")],
          [expect("cls-ended", "c3", "after the third crit neither 11129 nor 28682 is on Arkano")])],
        end=[say(".unaura 11129", "End: Combustion goes"), say(".unaura 28682", "End: the stacks go")], duration="m")


def card_comb_cancel():
    read = lambda tag, good, label: verdict(
        "local a, b = trtau(11129), trtau(28682) return '%s' .. ((%s) and ' ok' or ' bad') .. ' ' .. a .. ' ' .. b" % (tag, good), label)
    return Card(
        "cls-comb-cancel", "Class spells / Combustion: cancelling the buff leaves 11129 until the next fire hit", "Arkano", True,
        COMB_HEAD + ["Tortoise has no code at the removal of 28682: 11129 is removed by the next fire hit that finds no buff.",
                     "The reference core removes 11129 at once; a red on the first read with '-1 -1' is a world that follows it."],
        [spell(11129), spell(28682)], "mod-spells-mage",
        [("Cancel", "The buff is removed by hand",
          comb_start() + [SEL_SELF, say(".unaura 28682", "a GM aid: the buff is cancelled"), wait(1)] + auras(SEL_SELF, "c") +
          [mark("k1"), read("cls-kept", "a >= 0 and b == -1", "kept")],
          [expect("cls-kept", "k1", "11129 is still on Arkano, the buff is gone")]),
         ("Next hit", "One fire hit",
          GM_OFF + [SEL_DUMMY] + [lua("trtclear() trtE = 0 return 'loop'"), fire_until(HITS + " >= 1", "a landed fire spell")] +
          GM_ON + auras(SEL_SELF, "c") + [mark("k2"), read("cls-gone", "a == -1 and b == -1", "gone")],
          [expect("cls-gone", "k2", "11129 goes with that hit and no buff comes back")])],
        end=[say(".unaura 11129", "End: Combustion goes"), say(".unaura 28682", "End: the stacks go")])


# ---- priest ---------------------------------------------------------------------------------------------------------

def card_tow():
    hit = "Touch of Weakness hits %s for (%%d+)" % DUMMY
    return Card(
        "cls-tow", "Class spells / Touch of Weakness rank 6: the melee attacker takes the rank's damage (64)", "Morta", True,
        ["Script name: spell_priest_touch_of_weakness_trigger (reference: spell_priest_touch_of_weakness).",
         "src/scripts/spells/spell_priest.cpp:548: the proc of 2652/19261-19266 casts 2943/19249/19251-19254 by rank.",
         "spell_template 19266 (1 charge, procs on a hit taken), 19254: 64 Shadow. An Undead priest's racial spell",
         "(skill_line_ability race mask 16), hence the lead."],
        [spell(19266), spell(28598), spell(19254)], "mod-spells-priest",
        [("Weakness", "Morta casts the ward; the target hits Morta",
          ready(19266, mana=True) + GM_OFF + [SEL_DUMMY] + [
              say(".damage 1", "a GM aid: the target is in the fight"),
              lua("trtclear() trtE = 0 return 'loop'"),
              until("if trtfirst('%s') then return true end trtE = trtE + 1 if math.mod(trtE, 12) == 1 then "
                    "CastSpellByName('Touch of Weakness(Rank 6)') end return false" % hit,
                    0.5, 90, "the ward is renewed until a hit on the priest sets it off")] + GM_ON +
          [mark("tw"), verdict("local d = trtfirst('%s') return 'cls-tow' .. ((d == 64) and ' ok' or ' bad') .. ' damage ' .. d" % hit, "tow")],
          [expect("cls-tow", "tw", "the attacker takes 64 Shadow damage, the rank 6 value")])],
        end=[say(".unaura 19266", "End: the ward goes")], duration="m")


# ---- shaman ---------------------------------------------------------------------------------------------------------

def card_flametongue():
    hit = "Flametongue Attack hits %s for (%%d+)" % DUMMY
    proc = until("if trtfirst('%s') then return true end trtE = trtE + 1 "
                 "if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                 "if math.mod(trtE, 4) == 2 and not trtSwing then AttackTarget() end return false" % (hit, DUMMY, DUMMY),
                 0.5, 120, "Shamo swings until the imbue's hit shows", face=True)

    def one(item, store, add):
        take = equip(item) if add else [SEL_SELF, until("return trtequip(%d)" % item, 1, 6, "the weapon is in the main hand")]
        return take + ready(16342, mana=True) + [
            cast("Flametongue Weapon(Rank 6)"), wait(2)] + GM_OFF + [SEL_DUMMY] + [
            lua("trtclear() trtE = 0 return 'loop'"), proc,
            lua("%s = trtfirst('%s') return 'hit ' .. %s" % (store, hit, store)),
            lua("if trtSwing then AttackTarget() end return 'stop'")] + GM_ON
    return Card(
        "cls-flametongue", "Class spells / Flametongue Weapon rank 6 proc: damage follows the weapon's speed", "Shamo", True,
        ["Script name: spell_shaman_flametongue_proc (reference: spell_shaman_flametongue_proc_dummy).",
         "src/scripts/spells/spell_shaman.cpp:1418: damage = (value + 3.85 x spell damage) x 0.01 x weapon delay in s.",
         "16342 imbues the weapon (enchant 1666, SpellItemEnchantment.dbc: proc 16344); spell_template 16344 at level 60:",
         "2810. Crooked Staff 1388 (3.3 s) gives 92, Worn Mace 36 (1.9 s) 53. Shamo wears no spell damage."],
        [spell(16342), spell(16344), spell(10444)], "mod-spells-shaman",
        [("Slow", "The imbue on the 3.3 s staff", one(1388, "trtF1", False), []),
         ("Fast", "The imbue on the 1.9 s mace",
          one(36, "trtF2", True) + [mark("ft"), verdict(
              "local a, b = trtF1, trtF2 return 'cls-ft' .. ((a >= 90 and a <= 95 and b >= 51 and b <= 56) and ' ok' or ' bad') "
              ".. ' slow ' .. a .. ' fast ' .. b", "ft")],
          [expect("cls-ft", "ft", "about 92 with the 3.3 s staff and 53 with the 1.9 s mace")])],
        end=[say(".additem 36 -1", "End: the added mace goes")], duration="m")


CARDS = [card_exec_rage, card_exec_spend, card_wrath, card_bloodfury, card_agony, card_forbear_self, card_forbear_bop,
         card_joc, card_jol_heal, card_jol_t3, card_comb_stacks, card_comb_crits, card_comb_cancel, card_tow,
         card_flametongue]


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for make in CARDS:
        card = make()
        path = os.path.join(HERE, card.cid, "card.toml")
        text = card.text()
        if check:
            old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
            if old != text:
                stale.append(card.cid)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as out:
            out.write(text)
        print(card.cid)
    if stale:
        sys.exit("stale: " + " ".join(stale))


if __name__ == "__main__":
    main()
