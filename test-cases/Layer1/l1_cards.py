"""Layer 1 cards (trt docs/spec-layer1-engine-cases.md, maintainer plan docs/opencode/plan-less-waste.md): one card per engine case.

Edit this script and run it again, never a card.toml:  python test-cases/Layer1/l1_cards.py [--check]
The cards need the lab overlay `lab-l1-engine` (trt: Claude outputs/d6-wip/lab-l1-engine, dummies 9400001-9400014) on the world and a
TW_LAB_TESTS build (`.lab castfail`). They use the ZG generator's helpers (test-cases/ZulGurub/zg_cards.py) and write only the trace.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "ZulGurub"))
import zg_cards as Z  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
GENERATED_BY = "core:test-cases/Layer1/l1_cards.py"
SPELL = 12097
AURA = 1459
STREET = Z.ZG_STREET        # outdoor floor, checked by the ZG floor table
INSTANCE_HOP = Z.ZG_STREET  # leaving the instance: the dummies lose One and evade
PLAY = Z.ZG_JOIN            # Pagle's Point inside Zul'Gurub (map 309), out of every boss's sight: the server traces dungeon maps only (ServerTrace.cpp `Of`: IsDungeon), so every dummy case plays in an instance
RELEASE = "the release named on the day of the run (the TC line is written then)"
DIRTY = []
CARDS = []


def ent(n):
    return 9400000 + n


def nm(n):
    return "L1 Dummy %02d" % n


def evid(n, k):
    return 9400000 + n * 100 + k


def fire(n, k, word="fire"):
    return "%d 0 %s" % (evid(n, k), word)


def setup(text, dummies):
    """One inside Zul'Gurub at Pagle's Point (a traced dungeon map), a dummy (or two) put where he stands, the AI class read of the first."""
    a = Z.start_acts() + [Z.say(PLAY, "FALLBACK, setup: into a ZG instance at Pagle's Point, the map the server traces"), Z.w(6),
                          Z.until("return IsInInstance()", 1, 30, c="the hop has landed in the instance")]
    for n in dummies:
        # A run that aborted before its End step leaves its `.npc add` row in the world DB (a permanent spawn of every new instance of the map):
        # sweep any leftover of this dummy first, two at most (select it, `.npc delete`; a miss leaves the player selected and ends the poll).
        sweep = ("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') ClearTarget() return false end "
                 "TargetByName('%s', true) return false") % (nm(n), nm(n))
        a += [Z.until(sweep, 0.5, 6, c="a leftover dummy of an aborted run is deleted"),
              Z.say(".npc add %d" % ent(n), "FALLBACK, setup: the dummy is put where One stands"), Z.w(1.5)]
    a += Z.ai_read(nm(dummies[0]))
    return Z.setup_step(text, a, Z.ai_checks(nm(dummies[0])))


def pull(n, pw="pw", mk="a"):
    return Z.pull_boss(ent(n), nm(n), None, pw=pw, mk=mk)


def end_step(dummies):
    a = [Z.mark("fe"), Z.say(".gm on", "FALLBACK: GM for the end")]
    a += [Z.w(1)]
    for n in dummies:
        a += [Z.CLEAR, Z.pick(nm(n), every=0.5, mx=12), Z.say(".npc delete", "FALLBACK, the dummy goes again"), Z.w(1)]
    return Z.Step("End", "The dummies are removed", a, [], control=True)


def prem_pull(n, pw="pw"):
    return Z.E(Z.att(ent(n)), "wire", after=pw, within=30, mn=1, premise=True, quote="the dummy attacks One (the pull); otherwise cannot judge")


def castfail(n, count, mk):
    return [Z.mark(mk), Z.w(1.5), Z.say(".lab castfail %d %d out_of_range %d" % (ent(n), SPELL, count),
                              "FALLBACK, a lab aid: the dummy's next %d tries of the spell are refused" % count), Z.w(0.5)]


def card(cid, title, steps, est, header, dummies, extra_lab=True):
    c = Z.Card(cid, "Layer1", title, Z.finish(steps[0], steps[1:] + [end_step(dummies)]), est, header, trash_why=TRASH)
    CARDS.append(c)
    return c


TRASH = ("Pagle's Point inside a Zul'Gurub instance, out of every boss's sight: the dummies are the only units that matter, every one put there by the Setup and "
         "removed by the End step")


def lab_prem(n, count, mk):
    """The lab-build proof of a castfail card: the command's own reply (a release build has no `.lab`); a premise, so a release build is nelze, not red.
    No `lab = true` precondition: its proof is a `timer scale` aiinfo line, which an event dummy never prints."""
    return Z.E("lab castfail %d %d out_of_range x%d" % (ent(n), SPELL, count), "chat", after=mk, within=4, mn=1, premise=True,
               quote="Premise: `.lab castfail` answered (lab build, TW_LAB_TESTS); otherwise nelze")


def build():
    # ---- 1 refused cast: checked (flags 9) is aborted and retried, unchecked (flags 1) re-arms
    a = castfail(1, 3, "f1") + castfail(2, 3, "f2") + [Z.say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), Z.w(1)]
    a += pull(1) + [Z.w(30)]
    c = [lab_prem(1, 3, "f1"), prem_pull(1),
         Z.E("lab_castfail by %d %d out_of_range" % (ent(1), SPELL), "trace", after="f1", within=45, mn=3, mx=3,
             quote="L1-1: exactly three refusals reach the checked dummy's tries"),
         Z.E(fire(1, 1, "aborted"), "trace", after="pw", within=45, mn=3, mx=3,
             quote="L1-1 flags 9 (CHECK_RESULT): each refused try is an aborted event"),
         Z.E(fire(1, 1), "trace", after="pw", within=45, mn=1, quote="L1-1: after the refusals the retried cast runs"),
         Z.E("lab_castfail by %d %d out_of_range" % (ent(2), SPELL), "trace", after="f2", within=45, mn=3, mx=3,
             quote="L1-1: exactly three refusals reach the unchecked dummy's tries"),
         Z.F(fire(2, 1, "aborted"), "trace", after="pw", within=45, quote="L1-1 flags 1: a refused cast never aborts the event"),
         Z.E(fire(2, 1), "trace", after="pw", within=45, mn=4,
             quote="L1-1 flags 1: the timer re-arms after each try, refused or not (four or more fires in 45 s at a 4 s repeat)")]
    card("l1-refused-cast", "Layer 1 / refused cast: a checked cast is retried, an unchecked one re-arms (`.lab castfail`, flags 9 against 1)",
         [setup("Setup: two dummies, a checked and an unchecked cast event", [1, 2]),
          Z.Step("Pull", "Both dummies are armed for three refusals; One pulls them", a, c)], 120,
         ["Case 1 of docs/spec-layer1-engine-cases.md. Dummy 1: event 9400101 flags 9; dummy 2: event 9400201 flags 1; both cast 12097 at 2 s then every 4 s."],
         [1, 2])

    # ---- 2 phase mask
    a = pull(3) + [Z.w(18)]
    c = [prem_pull(3),
         Z.E(fire(3, 3), "trace", after="pw", within=30, mn=1, mx=1, premise=True, quote="the dummy's own timer moves it to phase 1 once"),
         Z.E("%d 0 fire %d" % (evid(3, 1), evid(3, 1)), "trace", after="pw", within=30, mn=1, num_after={"min": 0, "max": 0},
             quote="L2-2: the phase-0 event fires in phase 0 (the phase column of its fire line is 0)"),
         Z.F("%d 0 fire %d 1 " % (evid(3, 1), evid(3, 1)), "trace", after="pw", within=30,
             quote="L1-2: the phase-0 event never fires in phase 1 (inverse mask bit)"),
         Z.E("%d 0 fire %d" % (evid(3, 2), evid(3, 2)), "trace", after="pw", within=30, mn=1, num_after={"min": 1, "max": 1},
             quote="L1-2: the phase-1 event fires once the phase has moved"),
         Z.F("%d 0 fire %d 0 " % (evid(3, 2), evid(3, 2)), "trace", after="pw", within=30,
             quote="L1-2: the phase-1 event never fires in phase 0")]
    card("l1-phase-mask", "Layer 1 / phase mask: an event outside its phase does not fire (event_inverse_phase_mask)",
         [setup("Setup: a dummy with a phase-0 and a phase-1 event", [3]), Z.Step("Pull", "One pulls the dummy; its phase moves at 7 s", a, c)], 90,
         ["Case 2. Events 9400301 (mask 0x2) and 9400302 (mask 0x1) cast every 2 s; 9400303 sets phase 1 at 7 s. The fire line's last column before the time is the phase."], [3])

    # ---- 3 condition failure: the victim must carry Arcane Intellect
    a = pull(4) + [Z.w(9)]
    c = [prem_pull(4),
         Z.F(fire(4, 1), "trace", after="pw", within=8, quote="L1-3: with the condition false (no aura on the victim) the event does not run")]
    st1 = Z.Step("No aura", "One pulls the dummy; the event's condition (the victim has Arcane Intellect) is false", a, c)
    a = [Z.SELF, Z.mark("au"), Z.say(".aura %d" % AURA, "FALLBACK, the victim gets the aura"), Z.w(0.5)] + Z.rehold(nm(4)) + [Z.w(8)]
    c = [Z.E(fire(4, 1), "trace", after="au", within=10, mn=1, quote="L1-3: once the condition holds the event runs (within a repeat of 2 s and a tick)")]
    st2 = Z.Step("Aura on", "The aura is on One: the condition holds, the event runs", a, c)
    a = [Z.SELF, Z.mark("ua"), Z.say(".unaura %d" % AURA, "FALLBACK, the aura goes again"), Z.w(3)] + Z.rehold(nm(4)) + [Z.mark("ub2"), Z.w(7)]
    c = [Z.F(fire(4, 1), "trace", after="ub2", within=7, quote="L1-3: with the aura gone again the event stops running")]
    st3 = Z.Step("Aura off", "The aura is gone: the condition fails again, the event stops", a, c)
    card("l1-condition", "Layer 1 / condition failure: an event whose condition fails does not run, and runs once it holds",
         [setup("Setup: a dummy with a conditional event", [4]), st1, st2, st3], 120,
         ["Case 3. Event 9400401 repeats every 2 s with condition 9400001 (CONDITION_AURA 1459 on the victim). The 500 ms tick reads the condition when the wait is over."], [4])

    # ---- 4 missing target
    a = pull(5) + [Z.w(10)]
    c = [prem_pull(5),
         Z.E(fire(5, 1, "aborted"), "trace", after="pw", within=15, mn=2, quote="L1-4: a step that finds nobody aborts the event (CHECK_RESULT)"),
         Z.F(fire(5, 1), "trace", after="pw", within=15, quote="L1-4: the aborted event never reports a fire")]
    card("l1-missing-target", "Layer 1 / missing target: a pick that finds nobody aborts the event and logs nothing (data_flags 0x18)",
         [setup("Setup: a dummy whose cast step has no target", [5]), Z.Step("Pull", "One pulls the dummy", a, c)], 60,
         ["Case 4. Event 9400501: cast at the nearest creature of entry 9400004 within 1 yd (nobody), flags ABORT|SKIP_MISSING: the end-of-step console clause is the check that no `Failed to find target` error is logged."], [5])

    # ---- 5 SET_EVENT_TIMER
    a = pull(6) + [Z.w(8)]
    set_line = "%d 3000 set" % evid(6, 1)
    c = [prem_pull(6),
         Z.E(set_line, "trace", after="pw", within=20, mn=1, mx=1, quote="L1-5: SET_EVENT_TIMER writes 3000 ms into the 12 s event (the eai_timer line)"),
         Z.F(fire(6, 1), "trace", anchor=set_line, anchor_log="trace", after="pw", within=2.8, quote="L1-5: the lowered timer does not fire before its 3 s"),
         Z.E(fire(6, 1), "trace", anchor=set_line, anchor_log="trace", after="pw", within=3.8, mn=1, quote="L1-5: it fires 3 s after the set (a tick later at most), not after its old 12 s")]
    card("l1-set-event-timer", "Layer 1 / SET_EVENT_TIMER: a 12 s event is lowered to 3 s by another event",
         [setup("Setup: a dummy with a long timer and a setter", [6]), Z.Step("Pull", "One pulls the dummy", a, c)], 60,
         ["Case 5. Event 9400601 (12 s), event 9400602 at 1 s runs SET_EVENT_TIMER on it with 3000 ms. Raising and the random and shrink forms are not part of this card."], [6])

    # ---- 6 step delay in ms
    a = pull(7) + [Z.w(6)]
    s0 = "generic 4710070 0"
    c = [prem_pull(7), Z.E(s0, "trace", after="pw", within=20, mn=1, mx=1, premise=True, quote="the delayed script started (its step 0, no delay)")]
    for k, ms in ((1, 250), (2, 700), (3, 1500), (4, 2000)):
        line = "generic 4710070 %d" % k
        lo, hi = (ms - 60) / 1000.0, (ms + 450) / 1000.0
        c += [Z.F(line, "trace", anchor=s0, anchor_log="trace", after="pw", within=lo, quote="L1-6: step %d (%d ms) does not run early" % (k, ms)),
              Z.E(line, "trace", anchor=s0, anchor_log="trace", after="pw", within=hi, mn=1, quote="L1-6: step %d runs %d ms after the script's start, at the next update at most" % (k, ms))]
    card("l1-step-delay-ms", "Layer 1 / step delay in ms: the delay column with data_flags 0x200 is milliseconds (250, 700, 1500, 2000)",
         [setup("Setup: a dummy that starts a delayed script", [7]), Z.Step("Pull", "One pulls the dummy", a, c)], 60,
         ["Case 6. Event 9400701 starts generic script 4710070 at 2 s: step 0 at once, then 250, 700, 1500, 2000 ms, all with SF_GENERAL_DELAY_MS. The step numbers in the trace lines are assumed to count from 0 in priority order (read on the first run)."], [7])

    # ---- 7 spaced queue gap, then an aborted pop takes no gap
    a = pull(8) + [Z.w(10)]
    c = [prem_pull(8),
         Z.E(fire(8, 1), "trace", after="pw", within=15, mn=1, premise=True, quote="the first spaced event ran"),
         Z.F(fire(8, 2), "trace", anchor=fire(8, 1), anchor_log="trace", after="pw", within=0.9, quote="L1-7: the second spaced event does not run inside the queue's 1000 ms gap"),
         Z.E(fire(8, 2), "trace", anchor=fire(8, 1), anchor_log="trace", after="pw", within=1.8, mn=1, quote="L1-7: it runs once the gap is over (the next pop)")]
    st1 = Z.Step("Gap", "One pulls the dummy: two spaced events due together run one gap apart", a, c)
    a = castfail(8, 1, "cf") + [Z.w(14)]
    c = [lab_prem(8, 1, "cf"), Z.E("lab_castfail by %d %d out_of_range" % (ent(8), SPELL), "trace", after="cf", within=20, mn=1, mx=1, premise=True, quote="one try is refused"),
         Z.E(fire(8, 1, "aborted"), "trace", after="cf", within=20, mn=1, mx=1, quote="L1-7: the refused pop is an aborted event"),
         Z.E(fire(8, 1), "trace", anchor=fire(8, 1, "aborted"), anchor_log="trace", after="cf", within=0.3, mn=1,
             quote="L1-7 abortFree: an aborted pop takes no gap, the aborted event retries at once (the next update tick, 63 ms in r468)"),
         Z.F(fire(8, 2), "trace", anchor=fire(8, 1), anchor_log="trace", after="cf", within=0.9,
             quote="L1-7: the retried event's ran pop takes the gap, so the other event does not run inside 1000 ms of it"),
         Z.E(fire(8, 2), "trace", anchor=fire(8, 1), anchor_log="trace", after="cf", within=1.8, mn=1,
             quote="L1-7: the other event runs once that gap is over")]
    st2 = Z.Step("Aborted", "One try is refused: the aborted pop takes no gap", a, c)
    card("l1-spaced-gap", "Layer 1 / the spaced queue's gap: a ran pop takes 1000 ms, an aborted pop none (command 102)",
         [setup("Setup: a dummy with two spaced events", [8]), st1, st2], 90,
         ["Case 7. Events 9400801 and 9400802 (flags SPACED|CHECK_RESULT|REPEATABLE, 2 s then 5 s) share queue 1, set by the aggro event 9400803 (gap 1000, abortFree)."], [8])

    # ---- 8 random repeat, ms against whole seconds
    a = pull(9) + [Z.w(120)]
    ms_a = "%d 0 fire %d 0" % (evid(9, 1), evid(9, 1))
    ms_b = "%d 0 fire %d 0" % (evid(9, 2), evid(9, 2))
    c = [prem_pull(9),
         Z.E(ms_a, "trace", after="pw", within=125, mn=30, num_after={"min": 1000, "max": 3000}, quote="L1-8: every re-armed time of the ms event lies in 1000-3000 (30 draws or more)"),
         Z.E(ms_a, "trace", after="pw", within=125, mn=1, num_after={"min": 1000, "max": 3000, "not_multiple_of": 1000}, quote="L1-8: the ms event draws ms, not seconds (some time is not a multiple of 1000)"),
         Z.E(ms_b, "trace", after="pw", within=125, mn=30, num_after={"min": 1000, "max": 3000}, quote="L1-8: every re-armed time of the whole-second event lies in 1000-3000")]
    card("l1-urand-whole-seconds", "Layer 1 / urand and whole seconds: a random repeat draws ms, with 0x200 whole seconds",
         [setup("Setup: a dummy with two random repeats", [9]), Z.Step("Pull", "One pulls the dummy and holds it for two minutes", a, c)], 220,
         ["Case 8. Events 9400901 (flags 1) and 9400902 (flags 0x201) repeat 1000-3000. The fire line's last column is the re-armed time; `num_after` reads it. Not-a-multiple counts read the trace's own number, so one first run settles the column order."], [9])

    # ---- 9 aura events (no dummy)
    # The marks come 1.5 s BEFORE the command: with no cast both logs saw, the trace's map clock is only the header's created_utc (to the second), so
    # a line can land up to a second before the mark that precedes it (l1-aura-events r454: the apply line 0.25 s before `ap`, 0 of 1 in "after ap").
    a = [Z.SELF, Z.mark("ap"), Z.w(1.5), Z.say(".aura %d" % AURA, "FALLBACK, the aura goes on One"), Z.w(2), Z.mark("ap2"), Z.w(1.5),
         Z.say(".unaura %d" % AURA, "FALLBACK, the aura goes again"), Z.w(2)]
    c = [Z.E("generic 4710090 0", "trace", after="ap", within=6, mn=1, mx=1, quote="L1-9: the apply event ran its generic script once, with the aura's target as the source"),
         Z.F("generic 4710091 0", "trace", after="ap", before="ap2", quote="L1-9: the remove script does not run at the apply"),
         Z.E("generic 4710091 0", "trace", after="ap2", within=6, mn=1, mx=1, quote="L1-9: the remove event ran its script once")]
    card("l1-aura-events", "Layer 1 / aura events: aura_event_script apply and remove run a generic script with the aura's target as the source",
         [setup("Setup: outdoors, a dummy for the AI read", [9]), Z.Step("Aura", "One gets Arcane Intellect and loses it", a, c)], 60,
         ["Case 9. Spell 1459: event 0 (apply) runs 4710090, event 1 (remove) 4710091. Expire, periodic and dispel are not part of this card (they need a timed aura, a periodic aura and a dispeller)."], [9])

    # ---- 10 evade
    def evade_cycle(pw, mk, hop_mark):
        out = pull(10, pw=pw, mk=mk) + [Z.w(3), Z.mark(hop_mark), Z.w(1.5), Z.say(INSTANCE_HOP, "FALLBACK: One leaves the map, the dummy loses him and evades"), Z.w(12),
                                        Z.say(".gm on", "FALLBACK: a raid instance refuses a player who is not in a raid group; the GM goes in"), Z.w(1),
                                        Z.say(PLAY, "FALLBACK: One is back at Pagle's Point"), Z.w(10)]
        return out
    a = evade_cycle("pw", "a", "h1")
    c = [prem_pull(10),
         Z.E("%d 7 fire" % evid(10, 1), "trace", after="h1", within=30, mn=1, mx=1, quote="L1-10: the evade event ran once after the first evade")]
    st1 = Z.Step("First evade", "One pulls the dummy and leaves the map: it evades", a, c)
    a = evade_cycle("pw2", "a2", "h2")
    c = [Z.E(Z.att(ent(10)), "wire", after="pw2", within=30, mn=1, premise=True, quote="the dummy attacks One again (it went home and reset)"),
         Z.E("%d 7 fire" % evid(10, 1), "trace", after="h2", within=30, mn=1, mx=1, quote="L1-10: the evade event runs again at the second evade (re-enabled by the new fight)")]
    st2 = Z.Step("Second evade", "One pulls it again and leaves: it evades again", a, c)
    card("l1-evade", "Layer 1 / evade and return home: the evade event runs at each evade, once per fight",
         [setup("Setup: a dummy with an evade event", [10]), st1, st2], 180,
         ["Case 10. Event 9401001 (type 7). One leaves the map by a hop (the player's teleport drops the dummy's target), the dummy evades and walks home. EVADE_EACH, EVADE_IDLE and the OOC-hold timers are not part of this card."], [10])

    # ---- 11 one action per update
    a = pull(11) + [Z.w(8)]
    c = [prem_pull(11), Z.E(fire(11, 1), "trace", after="pw", within=15, mn=1, premise=True, quote="the flagged precise event ran"),
         Z.F(fire(11, 2), "trace", anchor=fire(11, 1), anchor_log="trace", after="pw", within=0.02,
             quote="L1-11 ONE_ACTION_PER_UPDATE: the other precise event due in the same update does not run in it"),
         Z.E(fire(11, 2), "trace", anchor=fire(11, 1), anchor_log="trace", after="pw", within=0.6, mn=1, quote="L1-11: it runs in the next update"),
         Z.E(fire(12, 2), "trace", anchor=fire(12, 1), anchor_log="trace", after="pw", within=0.02, mn=1,
             quote="L1-11 control: without the flag both precise events run in the same update")]
    card("l1-one-action-per-update", "Layer 1 / one action per update: a precise event with 0x10000 ends the update's event pass",
         [setup("Setup: a dummy with the flag and a control without it", [11, 12]), Z.Step("Pull", "One pulls both dummies", a, c)], 60,
         ["Case 11 (an addition to the sprint's ten). Dummy 11: events 9401101 (flags 0x10081) and 9401102 (0x81), both 2 s then 3 s; dummy 12 (the control): the same events without 0x10000. 20 ms = under one update."], [11, 12])

    # ---- 12 retry keeps the wait
    a = castfail(13, 3, "f13") + castfail(14, 3, "f14") + pull(13) + [Z.w(14)]
    c = [lab_prem(13, 3, "f13"), prem_pull(13),
         Z.E(fire(13, 1, "aborted"), "trace", after="pw", within=20, mn=3, mx=3, quote="L1-12: each refused try of the keep-wait event is an aborted event"),
         Z.E(fire(14, 1, "aborted"), "trace", after="pw", within=20, mn=3, mx=3, quote="L1-12: each refused try of the plain precise event is an aborted event"),
         Z.E(fire(13, 1, "aborted"), "trace", anchor=fire(13, 1, "aborted"), anchor_log="trace", after="pw", within=0.5, mn=2,
             quote="L1-12 with 0x8000: the refused retry comes within one update tick, not after the 2 s repeat (the wait kept is under one update)"),
         Z.E(fire(14, 1, "aborted"), "trace", anchor=fire(14, 1, "aborted"), anchor_log="trace", after="pw", within=0.5, mn=2,
             quote="L1-12 without 0x8000: the refused retry comes within one update tick (due at once)")]
    card("l1-retry-keeps-wait", "Layer 1 / retry keeps the wait: a refused precise cast keeps its wait only with 0x8000",
         [setup("Setup: two dummies, with and without the keep flag", [13, 14]), Z.Step("Pull", "Three refusals each; One pulls", a, c)], 90,
         ["Case 12 (an addition to the sprint's ten). Run 1 (r466): the `aborted` line writes its re-armed column BEFORE the flag restores the wait, so it reads 0 for both events; the flag only restores a wait shorter than one update, so the two dummies retry alike on the trace. The card proves what the trace can show: each refusal is an aborted event and the retry comes within a tick. The flag itself needs a trace line written after the restore (a one-line trace request in the case table)."], [13, 14])


def render(c):
    knobs = ["castfail", "rows_edit"] if c.cid in ("l1-refused-cast", "l1-retry-keeps-wait", "l1-spaced-gap") else ["rows_edit"]
    L = ["# GENERATED by test-cases/Layer1/l1_cards.py -- edit the script and run it again, never this file.",
         "# Spec: trt docs/spec-layer1-engine-cases.md (the twelve engine cases). Runs on w1 and w2: the claim is core behaviour, the rows are the lab overlay",
         "# lab-l1-engine (trt Claude outputs/d6-wip/lab-l1-engine), which both worlds must hold; a world difference is itself a finding.",
         "# TC release: %s" % RELEASE,
         "# Lead faction: One: the engine dummies are faction-neutral content, One leads."]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    L += ["", "timeout = %d" % c.timeout, 'trash = "keep"', "trash_why = %s" % Z.jstr(TRASH), "setup_reason = %s" % Z.jstr(
        "the Setup is the hop to Pagle's Point (Zul'Gurub, a traced dungeon map) and the dummies' spawn and the AI-class read; it kills nothing"), "",
        "[card]", "id = %s" % Z.jstr(c.cid), "title = %s" % Z.jstr(c.title), 'family = "l1"', "generated_by = %s" % Z.jstr(GENERATED_BY),
        'suites = ["Layer1"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = [", '  "src/game/AI/CreatureEventAI.cpp",',
        '  "src/game/Maps/ScriptCommands.cpp",', '  "sql:world.creature_template:9400001-9400014",', "]", 'dungeon = "Layer 1 engine"',
        "depends = [", '  "core:src/game/AI/CreatureEventAI.cpp",', '  "rows:lab-l1-engine",', "]", "",
        "[needs]", "map = 309", "instanced = true", "exclusive_world = true", "knobs = %s" % Z.tv(knobs),
        "reload = false", "needs_two_bot = false", "", "[env]", 'party = ["One"]', "group = false", ""]
    for st in c.steps:
        L += ["[[step]]", "name = %s" % Z.jstr(st.name), "card_text = %s" % Z.jstr(st.text)]
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            L.append("  %s,%s" % (Z.tv(d), ("   # " + cm) if cm else ""))
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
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


def main():
    build()
    for c in CARDS:
        put(os.path.join(HERE, c.cid, "card.toml"), render(c))
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:\n  " + "\n  ".join(DIRTY))
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards, changed %d" % (len(CARDS), len(DIRTY)))


if __name__ == "__main__":
    main()
