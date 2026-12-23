# Moonglade card review (tc/mg-review from 0b8a442e8, builder commit ab17fbb85), 2026-11-16

Scope: the four cards `test-cases/Moonglade/mg_cards.py` builds:
- mg-bear: Setup, Hello, Chain, Again, Horde;
- mg-legends: Setup, Stag, Accept, Lake, Dialog, Home, Turn-in;
- mg-nightmare: Setup, Accept, Point 1, Stand, Rift, House (now with wave 1), Waves, Landing, Fight 1, Heal, Fight 2, Redemption, Outro;
- mg-remulos-fail: Setup, Death, Lost.

One (Alliance) plays every card alone. The cards were checked against:
- SHEET.md (the M rows, R1, DECISIONS 1-7, the module defects of 8.2, the open checks);
- the module on fork/1181dev (`modules/mod-zone-moonglade`, "mg" below) and the core it calls: `ScriptedEscortAI.cpp` ("esc":
  `JustRespawned`, the lost check, `ResetEscort`), `Commands.cpp` (`.quest add`, `.quest status`, `.npc info`, `.die`), `Unit.cpp`;
  `script_waypoint` 11832, `creature_template`, `quest_template` and `broadcast_text` in `sql/base` and the dated updates;
- `mangosd.conf.dist` (ListenRange: say 40, text emote 40, yell 300);
- the runner (`timeline.rs` `reaches_of` / `cover_until`, the judge's premises and expected fails) and `test-cases/README.md`;
- the floor data (`vmapfloor batch`) for Tyrande's spawn and for the ground around Eranikus's hover point.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.
The SHEET was not edited; its corrections are listed at the end.

Tool checks, after the fixes:
- `mg_cards.py`, then `mg_cards.py --check`: up to date, 4 cards. The generator, `mg_floor.tsv` and the cards are LF only.
- `lint-cards test-cases/Moonglade`: 4 cards, 4 clean, 0 errors, window-owner-maybe 0, lua-syntax 0; teleport-floor: 10 points checked.
- `play --dry` (the dist release 0.2.1-787508e4-b15a05c378): all four say "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| mg-bear | NO-GO: the quest-log reads of 5929 / 5930 were left out | **GO** |
| mg-legends | NO-GO: the dialog's clock windows and `ord a` judged a random line; the 41342 turn-in clicked the first active quest | **GO** |
| mg-nightmare | NO-GO: the escort probe called a running escort "off" (every later step cannot-judge on C++); wave 1 read before it was armed; the fight's says out of range; item 3 read after its window; the outro's gone checks lost to the Redemption's hold | **GO** |
| mg-remulos-fail | NO-GO: the same escort probe ended Death's follow at once on C++; item 9 read where the respawn hides it; dead code | **GO** |

## Findings and fixes

### All Remulos cards
1. **The quest titles.** "Nightmare Manifests" is wrong: quest_template 8736 is "The Nightmare Manifests". The titles are now
   taken from the fork's quest rows: 8447 "Waking Legends", 8736 "The Nightmare Manifests", 5929 / 5930 "Great Bear Spirit" (one
   title for both halves), 41342 "The White Stag".
2. **A click on a Remulos who is not in the database.** `ensure_rem` may `.npc summon 11832` a temporary Remulos, who has no
   database guid, and the dialog then clicked guid 42340 and stopped the run. `dialog_open` now clicks Remulos by his exact name.

### mg-bear
3. **The quest-log reads restored.** Hello has a premise read of "Great Bear Spirit" open in the log; Chain judges it complete
   after the last page (GB4 / GB5), next to `.quest status`.
4. **5930 on an Alliance character** (DECISIONS 1): `.quest add` refuses only quests that an item starts (`Commands.cpp:4130-4150`),
   then `CanAddQuest`, which checks neither class nor race; the bear's hello reads the quest status, not the faction (`mg:50-60`).
   The gates read right: RequiredClasses 1024 (druid) and the race masks bind the accept, not `.quest add`.

### mg-legends
5. **Stag (QR1).** The turn-in clicked "the first active quest" (`turnin_acts("")`); it now names "The White Stag". A premise read
   that 41342 is complete in the log before it, and a judged read that it left the log after. 30226 is a say (broadcast chat type
   0), not a yell: the quote and the step text are fixed.
6. **Dialog: `ord a` dropped.** Today 10873 (Malfurion) or 10874 (Remulos) fires at random (the doubled timer-5 block,
   `mg:906-931`), so `ord a` (10873 only) was red half the time on a correct C++ world. `ord b` (all ten lines, the fixed order) stays
   as item 2's clause; `w5` records which of the two was said.
7. **Dialog: clock windows replaced by chain windows.** 10868-10872 stay windows from 10867 (t+18, 21, 29, 42, 58 from
   `mg:836-905`, all inside their windows). The rest hang on the line before: 10876 from 10872 (8-45 s: 16-20 s today, about 36 s
   fixed), 10878 from 10876 (14-32: 21 s), 10877 from 10878 (8-18: 12 s), 10879 from 10877 (6-14: 9 s). The follow ends on 10878
   and 10877 heard (marks m5, dd), not on t+105 / t+135. 10878 is Malfurion's line, not Remulos's: the quote is fixed.
8. **Dialog: `gone 15362`** now counts from m5 (10878) within 20 s: Malfurion despawns at t+111, 12-16 s after 10878.
9. **Home: `gone 11832`** within 70 s of 10879 (was 150): the credit comes about 40 s after 10879 (7+1+8+7+6+11 s of the walk
   timers, `mg:970-1015`), then `ForcedDespawn` and `Respawn`.
10. **Item 7 is met by item 2's fix.** One block per line (10873 at 10 s, then 10874, then 10876) pushes Malfurion's 10878 to about
    t+115, after his despawn at t+111: the dialog stalls on him (or, with item 7's fix, skips the line). `ord b` needs all ten
    lines, so the fix must keep Malfurion's lines inside his 96 s. Said in the clause's quote and the card's prose.

### mg-nightmare
11. **The escort probe (critical).** `esc_probe("em", 6)` read Remulos's place at acc+6, but `script_waypoint` 11832 points 0 and 1
    are both at his spawn with waits of 15 s and 5 s: he first moves at acc+20. On a C++ world trtEscOff became true and every step
    after Accept went cannot-judge. The probe is now point 0's 11282 heard by acc+6 (`esc_probe(..., line="11282")`); on rows no
    11282 comes, so the premises still say cannot-judge there.
12. **House and Wave 1 merged.** Wave 1 comes 5 s after 11302 (`m_uiShadesummonTimer = 5000` at point 30, `mg:491-497`), but the
    Wave 1 step began about 13 s after it, so `seen 15629` and `attack start` from its mark missed the wave. House now judges
    `seen 15629` (min 4) within 12 s of h (11302) and `attack start by 15629` within 14 s, and reads 11304 at h+10. The house's
    windows are chained: 11301 20-60 s from 11300 (167 yd at 5.5 yd/s, about 30 s), 11299 4-10 s from 11301, 11302 2-8 s from 11299.
    The Waves mark wv0 now falls about 4 s before wave 2 (h+20).
13. **Waves.** `seen 15629` from wv0 is min 36 (waves 2-9: 4+5 per pair, `mg:576-640`): wave 10 comes only about 4 s before the
    landing and spots 4 and 5 lie 96 and 137 yd from the stand. `seen 15495` is min 2: the two defenders per wave appear at the
    wave's random spot and do not run in, so 18 cannot be promised in view (the count is recorded). The landing window is 210-320 s
    from 11304: wave 2 at 15 s, eight gaps of 25-35 s (`urand`), then his flight of about 24 yd: 218-300 s.
14. **The rift's text emotes.** 11296 (the laugh) and 11298 (the roar) are text emotes (`broadcast_text` type 2, 40 yd). The
    floor data has no ground within 39.9 yd of Eranikus's hover point (7881.72, -2651.23, 493.29): the area between is lake, and the
    stand is a platform at z 492.45. No player can hear them; they leave the judged order and windows and are recorded (`r4`).
15. **Tyrande's hop spot.** The guessed (7950, -2400) is replaced by her spawn from the module, `aTyrandeLocations[0]` (7955.83,
    -2369.38, 486.54); the floor there is 486.5368. The 83 % priestesses appear within 10 yd of it.
16. **The fight stand (critical).** After the hop the lead went back to One's house stand, which is 38.5 yd from the heal spot, 52 yd
    from Tyrande's place beside Eranikus and 56.7 yd from the redeemed point: 11312, 11317, 11319 (an emote, 40 yd), 11323, 11324,
    11326 and 11327 were out of range (says 40 yd per the conf, 25 yd by the core default). The lead now goes on to shade spot 3
    (7888.32, -2566.25), 13.5 yd from Tyrande's place, 18.3 yd from the redeemed point, 10.9 yd from Remulos's point 31, and stays
    there to the end.
17. **Item 3 moved into Fight 2.** The `<error>` world text comes at rd+5 (11316 at rd; the event timer's phase 0, `mg:1290-1300`),
    before the Redemption step's start, so the Redemption's forbid never saw it. Fight 2 now holds to rd+8, reads 11313 heard
    (`mg said11313=yes`) and forbids `<error>` in chat from rd to a `.gps` probe (`gp` / `gpe`). The fixed text (DECISIONS 3: a zone
    emote) is what the record can hear; a system line never reaches the monster-say record.
18. **Redemption and Outro.** Redemption's `within` 100 / 110 from e12 held it past the outro, so the Outro's `gone 11832` from e13
    missed (red on C++). Redemption now ends on 11327 (polled every 0.5 s) with `start 25846` within 30 s of e12 (the cast is about
    rd+16, e12 about rd+11). The gone checks moved to Outro, from e13 (about 11327+4): `gone 15491` within 12 (he leaves 9 s after
    11327: phase 7 at +7, his despawn 2 s later), `gone 15633` within 22 (16 s: `ForcedDespawn(9000)` set 7 s after 11327), `gone
    11832` within 25 (with 11329 at about +23). 11303 is a window 6-16 s from 11327 (about 10 s).

### mg-remulos-fail
19. **The escort probe** (as finding 11): Death's `esc_probe("em", 6)` called the C++ escort off and ended the follow at once; Death
    then went red. It now uses 11282.
20. **Item 9 read on the corpse.** `JustRespawned` resets the faction to the template's (`esc:192`), so after `.respawn` both the
    bug and the fix read 635 and the old clause could never be red. Death now reads `.npc info` on the corpse right after `.die`
    (`nd`, Remulos still selected): today 996 (`mg:401`), fixed 635. After the respawn only the `npcFlags: 2.` premise stays.
21. **Dead code removed:** `say(".die", "") if False else w(0.5)` and the `E(... escort=on ...) if False else` in the checks.

## The module fixes (SHEET 8.2), and the steps that judge them

Judged as FIXED, red on the C++ worlds until the fix lands, named as open fixes in each card's prose, no `expect_fail` on C++:
- **item 2** (10873 and 10874 both): mg-legends Dialog, `mg ord b=ok`.
- **item 3** (the 11313 world text): mg-nightmare Fight 2, `mg said11313=yes` and the forbid of `<error>` in chat from rd to gpe.
- **item 9** (faction 996, not 635): mg-remulos-fail Death, `Faction: 635.` after nd (the corpse).

The rest, for a one-lead player step:
- item 1 (one quest id shared by every Remulos accept): no. Remulos has no quest giver flag while an escort runs and there is one
  spawn, so a second accept needs a second player.
- item 4 (a C-style cast): crash-class, no step.
- item 5 (a group's quest stays open): needs a group; no.
- item 6 (an evade above 20 %): no player way. A `.damage` blow's threat could set it off: if Eranikus vanishes between the blows,
  Fight 2 goes red, which the lab reads as item 6.
- item 7 (a Malfurion line with Malfurion gone): reached by item 2's fix itself (finding 10); `ord b` covers it.
- item 10 (a one-tick kill from 20 % or more): avoided by the second blow's 18.9 %; no step.
- item 11 (the quest id never cleared after 8736): nothing a player sees; prose only.

The rows equal the C++ through R1 (not written); every open D on each card (legends D7, D8, D11, D12; nightmare D4, D6, D13, D16,
D17; fail D4, D7) is called open, never accepted. No card carries a `rows:` depend yet, which is right until R1 lands.

## Expected fails on the rows worlds

Only i3 / w1 carry `expect_fail`. Each declared step fails outright on rows and carries no premise that fails there:
- mg-bear Hello, Chain, Again, Horde: the new quest-log premise reads a quest put on by `.quest add`, which the rows world holds
  too; the gossip clauses fail.
- mg-legends Stag (no 30226: no `CompleteScript`, D8) and Accept (`npcFlags: 0.` and 10866 fail; its premise, 8447 INCOMPLETE,
  holds on rows). Lake to Home go cannot-judge by the escort premise; Turn-in by its "Rewarded" premise.
- mg-nightmare Accept (the flag and 11282 fail; 8736 INCOMPLETE holds). Every later step has the escort premise (no 11282: off).
- mg-remulos-fail Death (11283 and `[FAILED]` fail; the respawn premise holds on rows) and Lost (10866 and the lost check fail).

## Window check (by hand, every step)

Every `after` / `before` mark is set inside its own step; every lua read sits between its own mark and end mark, so a read
printed after a closing mark falls outside. The chat forbids have a chat line inside: Setup's (the reads), Fight 2's `<error>`
(the `.quest status` reply and a `.gps` probe). No `wait_for` is used: every wait is an `until` with a maximum, so a line one mode
never produces ends it by the maximum or by `trtEscOff`. The lead never swings, so no melee hold is needed; `.god on` stays on.
Every hop is `.gm on`, the hop, then `.gm off`, `.gm visible on` and 2 s before a read. The arrivals at the lake, the stand, the
house and home are `.gps` reads, not clocks. The remaining clock windows are the ones a timer causes: the dialog's first lines from
10867, the rift's lines from 11290, the landing from 11304 (random gaps), the fight lines from the blows, the redemption from 11316.
`cover_until` holds: Dialog to m5+20, House to h+14, Redemption to e12+30 (ends before 11327, about rd+47 or later), Outro to e13+25.

## The builder's open points

- The widened windows: replaced by chain windows from the module's timers (findings 7, 12, 13, 18); 11300 at about e+57 is right
  (`mg:442-480`, the point waits), so the SHEET's e+60..e+90 stays widened.
- The wave counts and `.aoedamage`: findings 12, 13. `.aoedamage` without a target hits units the lead can attack; Remulos (635 /
  1254 / 996) is Cenarion Circle (faction 609), neutral by reputation, spared unless One is at war with it (a lab check); Tyrande
  and the priestesses are friendly; Malfurion is gone by then. Eranikus carries the spawning flag while he hovers; no blow is made
  after the landing.
- The quest titles and the 5929 / 41342 reads: findings 1, 3, 5.
- WL10 (the "Waypoint out of order" console line, item 8): not judged, accepted; Home's `forbid_err` ends at b.
- WL8's wire `gone 11832` replaced by a Lua read after the hop back: accepted (220 yd is out of view; the lost check's
  `DisappearAndDie` is read as "not selectable at the shrine").
- Tyrande's hop spot: finding 15.
- The `.die` / `.respawn` / `.npc summon` order: accepted. `.die` makes the target deal itself damage, so `JustDied` runs and fails
  8736 (`mg:382-403`); run order legends, nightmare, fail: mg-nightmare leaves Remulos despawned for 600 s, mg-remulos-fail's Setup
  `.respawn`s him (a temporary `.npc summon` only if that fails, now clickable by name). mg-bear can run anytime.
- 5930 by `.quest add`: finding 4.
- The texts: every text is a tolerant substring of `broadcast_text` from the monster-say record, recorded; unverified until a run.
- `quests_rewarded`: legends 8446, 41340, 41341 (8447's prev 8446; 41342's prev 41341 whose prev is 41340); nightmare 8735
  (8736's prev, set by the 20260516 update; 8735's chain 8734, 8733, 8555 is not needed for 8736 itself); fail 8735, 8446; bear
  none (`.quest add`; 5929 prev 5921, 5930 prev 5922 do not gate `.quest add`). Proven from the quest rows.

## Lab lessons applied

`.quest status` / `.npc info` formats read from `Commands.cpp` and the selection set before each read (the corpse read keeps
Remulos selected); deaths counted by "dies" lines in the wave record; `GetGossipActiveQuests` / `GetGossipAvailableQuests` read as
two values per quest; no melee swing; no strike on a friendly in Nighthaven (`.aoedamage` only on waves, never after the landing);
`.aoedamage` named with recorded counts where a wave could stall.

## Lab checks left

1. One's Cenarion Circle standing: not at war, so `.aoedamage` spares Remulos.
2. Eranikus's threat and evade after the `.damage` blows (item 6 risk).
3. Phantasms and defenders in view at spots 4 and 5 (the counts are minimums for that).
4. `gone` / `seen 11832` after `ForcedDespawn` + `Respawn` at home (legends Home).
5. Every text substring (first run).
6. `.respawn` of a despawned Remulos, and the lost check's `DisappearAndDie` (fail Lost).
7. The says of the fight's end heard at shade spot 3.
8. The fixed 11313 delivered as a monster emote (when the fix lands).
9. Whether the wardens join the wave fights (they could take phantasm kills, recorded).

## SHEET corrections left for its owner

- NM7: 11296 and 11298 are text emotes (40 yd) out of every player's range; a card can only record them.
- NM10 / NM11: wave 1 comes 5 s after point 30 and the defenders do not run in; "18 in view" is not promised.
- ER9 is U, but item 3's fix is judged in mg-nightmare Fight 2.
- The QR1 row says "yells 30226"; broadcast 30226 is a say.
- 8.2 item 9: "nothing sees it" holds for players; a GM `.npc info` on the corpse sees it, and the card judges it there.
