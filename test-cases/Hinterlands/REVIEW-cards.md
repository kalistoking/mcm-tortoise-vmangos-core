# The Hinterlands card review (tc/cards-new-way at 483d72a3c), 2026-11-15

Scope: the five cards built by `test-cases/Hinterlands/hl_cards.py`:
- hl-rinji (Orko): Setup, Accept, Walk, Ambush 1, Ambush 2, Post, End, Turn-in;
- hl-rinji-lost (Orko): Setup, Accept, Away, Back;
- hl-basket (Orko): Setup, Gate, Take, Open, Repeat (new), Fight, Close, Turn-in;
- hl-crystal (One): Setup, Gate, Take, Show, Fight, Credit, Out, Again;
- hl-crystal-group (One + Two grouped): Setup, Take, Show, Fight, Credit.

They were checked against:
- SHEET.md, all sections: the M rows (RJ, LB, CC), the windows, the modes, the party, the DECISIONS, D1-D13 and the open checks;
- the decisions in force for this review:
  - the module is fixed and the rows copy the fix for items 1-8;
  - items 9-14 stay notes;
  - D7 (the lost check's shape) stays open;
  - D11 (the crystal's client notifications) is not copied until the core has a notification command, so CC1 / CC19 / CC20 are recorded on C++ only;
- the module, `fork/1181dev:modules/mod-zone-hinterlands/` (its C++, README and loader): Rin'ji's escort, Lard's basket and the kidnappers, the crystal, Kheyna, Chromie, the drakonids and Antnormi;
- the core at fork/1181dev:
  - `Commands.cpp`: `.quest status` (the main line "Quest ID: %u - [%s] - Rewarded: %s" and the chain lines), `.quest add` (CanAddQuest checks the log and the source item only), `.god`, `.npc info` (the strings 539 and 542);
  - `Player.cpp`: KilledMonster, the group credit at reward distance;
- the runner (dist `trt-0.2.1-787508e4-b15a05c378` sources):
  - `timeline.rs`: `click`'s verdicts (no service, out of range and not streamed stop the run), the melee hold;
  - `judge.rs`: windows cut at the step's end, premises, `expect_fail`, a forbid with no line in its window;
- the Duskwood, Alah'thalas and Tanaris reviews, `tn_cards.py`, `bp_cards.py` (94d4df4c4: FOLLOW_END, SWING_WAIT, MELEE_OFF, the blocked-follow hop, the arrival read through a fight) and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `hl_cards.py`, then `hl_cards.py --check`: up to date, 5 cards. The generator is LF (0 CR).
- `lint-cards test-cases/Hinterlands`: 5 cards, 5 clean, 0 errors.
- `play --dry`: all five resolve ("self-contained").

| card | as built | after the fixes |
|---|---|---|
| hl-rinji | **NO-GO**. F3: the End step's `gone 7780` window hung on the Turn-in step's mark, so it could never be judged. F4: the escort held melee on the walk, had no end of the follow before a fight, no blocked-follow hop, a partial-name target and a death window shorter than the cap. | **GO**, with the lab points of section 4. C++: green expected. Rows: Accept declared (R1); the rest cannot judge by premise. |
| hl-rinji-lost | **GO** (shares F4's helper; nothing blocks). | **GO**. C++: green expected. Rows: Accept declared; Away and Back cannot judge. |
| hl-basket | **NO-GO**. F1: the Fight's three name clicks on corpses: the second finds the emptied corpse and "nothing to do" stops the run on C++. F2: item 7 was judged inside the Open step, mixed with LB2 / LB4, and the Close step did not account for the rearmed timer. | **GO**, with the lab points of section 4. C++: Repeat and Close red until the module's guard lands (item 7); the rest green expected. Rows: Gate / Open declared; Fight's click aborts after the premise (cannot judge). |
| hl-crystal | **NO-GO**. F5: CC16's `gone 81265` and CC17's new rift come at about y .. y+1, before the Credit step started, so they were red on C++. Combat forbids in Credit and Out had no combat line in their windows (cannot judge). | **GO**, with the lab points of section 4. C++: Out's Kheyna teleport red until item 5's fix lands; the rest green expected. Rows: Gate and Show declared; the rest cannot judge. |
| hl-crystal-group | **NO-GO**. F5 as hl-crystal. F6: One's late `.quest status` reply could land in Two's window. | **GO**. C++: Credit's Two clause red until item 6's fix lands; the rest green expected. Rows: Show declared; the rest cannot judge. |

## 1. Findings and fixes

### F1 (blocker, hl-basket Fight). The second corpse click stops the run
The Fight step clicked the kidnappers' corpses by name three times. All three corpses share a name, the client picks the nearest, and the second click takes the corpse already emptied by the first: the click verdict is "nothing to do: no service", and `timeline.rs` stops the run on it. The corpses also despawn about 15 s after death (TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT 15 s), so later clicks race the despawn.

Fix: one corpse click, `trtloot`, then CloseLoot. 19034 drops at -100 from each kidnapper, so one corpse gives the item. On rows today the click finds no kidnapper and aborts after the premise read: cannot judge, the same as the accepted Alah'thalas precedent.

### F2 (hl-basket, new step Repeat). Item 7 is judged on its own
Item 7 (a repeat click on the open basket stacks kidnappers) was judged inside the Open step with a count clause, among LB2 and LB4, and the Open step clicked twice.

Fix:
- Open clicks once; LB4's `seen` is per unit; the item-7 count clause left Open.
- A new step Repeat: at c+9, 7840 still INCOMPLETE, the player clicks the open basket again; the premise is the first set (`seen 14748` in c .. c+4); the clause is a forbid on `seen 14748` from the second click for 8 s. Open fix, never accepted: red on C++ until the guard lands.
- The Close step's quote says it is red too until the guard lands: today's second click calls SetData(1) again and rearms the 60 s timer, so the basket shuts at about c+69, not c+60.
- Both clicks' Opening casts are recorded from the client's SPELLCAST_START / STOP / FAILED / INTERRUPTED (`trtcs`, `trtcsr`): the second click may be interrupted in combat (lab point).
- The Fight fights until no kidnapper is alive within 28 yd, so an unfixed second set is fought too.

### F3 (blocker, hl-rinji End). The despawn window hung on the next step
`gone 7780` was `after = "s7+4"`, the Turn-in step's start: a window never leaves the step its mark belongs to, so it was cut to nothing (cannot judge, on a clause that is green on C++). Fix: `after = "s6+4"`, the End step's own start.

### F4 (hl-rinji, hl-rinji-lost). The escort follows the 94d4df4c4 patterns
- The follow held melee on the walk, and the follow turned the lead away from foes (facing refusals). Fix: no melee during the follow; FOLLOW_END (a walk of 1) before the melee hold; SWING_WAIT (trtSwT = GetTime() - 1.5) and MELEE_OFF around each ambush fight.
- The fight picked by TargetNearestEnemy (a partial pick). Fix: `trtfg` by full names, `{'Highvale Ranger', 'Highvale Outrunner'}`.
- No hop when the lead's follow is blocked. Fix: `trtkf()` counts the ticks the lead is more than the follow distance away; at 5 it hops `.gm on`, `.go creature 93194`, `.gm off`, `.gm visible on` (FALLBACK, named, count recorded). hl-rinji-lost sets no hop: its lead runs away on purpose.
- Ambush `seen 2691` per unit; the death window 60 s was shorter than the fight's 70 s cap: 72 s, the FALLBACK's kills included.
- Post: the arrival is read by Rin'ji's text 3790 (it survives a fight, unlike a position read); Rin'ji is picked again before the `.gps` read.

### F5 (blocker, hl-crystal, hl-crystal-group Fight / Credit). The despawn and the rift came before their window
Tick 12 yells -1780407 and despawns Antnormi in the same update (within 30 yd of her portal); tick 14, about 1 s later, says -1780408, summons the rift 81048 and gives the credit. The Fight step ended 0.5 s after the yell and the Credit step waited for -1780408 first, so `gone 81265` and `seen 81048` (windows from the Credit step's start) were missed: red on C++.

Fix:
- the Fight step holds after letting go until -1780408 + 1.5 s (at most y+15); `gone 81265` and (hl-crystal) `seen 81048` are judged from f to the Fight's end;
- the Fight arms SWING_WAIT's clock (`trtSwT`);
- Credit reads the quest from e+1.5, `.quest status` at about e+2 with a 2 s window, and ends at e+4, before tick 15 (about e+5), so Out's teleport windows (e+4 .. e+32) keep their casts;
- the "Antnormi dies." forbids in Credit and Out had no combat line in their windows (cannot judge): removed; the Fight's forbid stays (the fight's own lines are inside it).

### F6 (hl-crystal-group Credit). Two's read is apart from One's
One's `.quest status 80411` reply could arrive late and fall into Two's window, where it reads the same text. Fix: a 1.5 s gap before `two_status`. `.quest status 80411 Two` takes the player name (ExtractPlayerTarget), so it reads Two's state, not One's; `.quest add 80411 Two` works without the earlier quests (CanAddQuest checks only the log and the source item).

### F7 (all, the header prose). The open fixes are named with their steps or the reason no card meets them
The prose said items 3 and 4 were "met by the windows of the show (a second show must start clean)"; no card runs a second show. Fix, the header and every card's copy:
- item 3: the Show step's CC4 window (Kheyna's line in c+2 .. c+15: tick 0 must advance);
- item 4: not judged: its failure paths need a summon gone mid-show; the drakonids, Chromie and Kheyna are immune to a player from tick 6, so only the crash paths of items 1 and 2 reach them, and tick 0's own reset path already stops;
- item 1: a player's way exists (log out, hearth or die within about 5 s of the click), but it crashes an unfixed shared lab world: its card waits for the fix;
- item 2: no player's way (the drakonids are summoned and immune to a player);
- item 7: the Repeat and Close steps; item 5: Out; item 6: hl-crystal-group's Credit, Two's clause;
- item 8: not judged: the Setup clear leaves no foe that reliably reaches Rin'ji in h .. h+7.5.

## 2. The builder's open points: accepted or fixed

- hl-crystal-group as One + Two grouped (`companion = [{ name = "Two", role = "dps" }]`, `group = true`), since the lint refuses Pali after the lead: **accepted**; the group credit reads Two's quest state (F6).
- Out, Credit (group) and Gate red on C++ until the fix lands: **accepted for Out (item 5) and hl-crystal-group's Credit (item 6)**, both named as open fixes, never accepted. Gate is not a module fix: it reads CC1 ("GO State: 1") and is green on C++; on rows it is declared (D13).
- The escort's arrival reads, no swing on a walk, the hop: **fixed** (F4).
- The basket's repeat click (item 7) by a player's way: **fixed** (F2: a player's second click on the open goober). The reset (item 4): no player's way (F7).
- Partial names: **fixed** (F4); the basket's kidnappers and the crystal's Antnormi were already by full name.
- The notifications (CC1, CC19, CC20) recorded on C++ only: **accepted** (D11).
- Benilla text stems unverified: **accepted**, the monster-say record matches a plain word of each text (lab point).

## 3. Checked and sound

- No window opens on a negative mark offset; every start and end mark is in its own step (after F3 and F5).
- Every chat forbid has a `.gps` reply in its window (gps_probe: select the player, then a plain wait); the Again step's CC20 forbid included.
- No wait_for stands on a line a rows world never says; the texts are read from the monster-say record against their clocks.
- The long fight waits have `{ melee = true }` before them and `.god on` stays on; a swing starts only within 9.9 yd, after facing, restarted while no blow is read for 4 s.
- The FALLBACKs are named with counts: `.aoedamage 30000 15` once at f+40 (crystal), `.aoedamage` in the basket fight, the hop (escort).
- Deaths are counted by "X dies." lines only, the FALLBACK's kills included.
- `.npc info` and `.quest status` formats match the core strings; the right unit is selected before each read (SELF before One's, Two by name).
- benilla's GetGossipActiveQuests / GetGossipAvailableQuests are read as 2 values per quest.
- R1: on rows every step either carries an `expect_fail` on i3 / w1 (the first step reading the subject) or fails its premise (cannot judge); the Take steps are green on both worlds (equal data). No `expect_fail` on a C++ world.
- Lead faction lines match the content: Orko (Horde) for 2742 and 7840, One (Alliance) for 80411.
- No `rows:` depends yet: correct until the rows land.
- No task ids or tool names in the prose or comments.

## 4. Left open for the first runs (lab points)

- hl-basket: whether the second click's Opening is interrupted in combat (the cast record), and the kidnappers' corpse despawn against the single loot click.
- hl-rinji: whether End's `gone 7780` comes from DisappearAndDie or from range (the lead follows at 7 yd/s, Rin'ji walks at 8); the Highvale and owlbeast respawn (350 s) against the run's length; whether an uncleared owlbeast 93467 reaches Rin'ji past point 17 (a card for item 8 then).
- hl-crystal: if Antnormi is pulled more than 30 yd from her portal, her despawn waits for her return (the hold's y+15 cap); the Unit Flags reads ("Unit Flags: 4352." / "4864.") on the first run.
- All: the benilla text stems (66156, 66157, the literal lines) on the first run.
- Item 1's card once the module fix is on the lab world.
