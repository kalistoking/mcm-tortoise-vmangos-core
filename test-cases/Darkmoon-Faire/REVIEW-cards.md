# Darkmoon Faire card review (tc/df-cards at d260aa38b, on tc/cards-new-way c4a5403b6), 2026-11-23

Scope: the six cards built by `test-cases/Darkmoon-Faire/df_cards.py`: df-week (`_events`, One), df-elwynn, df-sayge, df-tonk,
df-jubjub (`Elwynn`, One) and df-mulgore (`Mulgore`, Orko).

It was checked against:
- SHEET.md, all sections, and `agent-wiki/gaps-checklist.md`, every question for every card (below);
- the siblings' generators and reviews: Fireworks-Show (`fx_cards.py`, its REVIEW-cards.md), Scourge-Invasion, Ostarius;
- the core at fork/1181dev 9f351f570: `DarkmoonFaire` in `HardcodedEvents.cpp` (still the core's: it runs on every world, its
  `Enable()` / `Disable()` empty); `GameEventMgr::EnableEvent` (a no-op when the flag already holds; inactive: the flag only;
  active and hardcoded: the empty `Enable()` / `Disable()`; active, not hardcoded: a stop); the `.event` commands (start refuses an
  active event, 587, and a disabled one, 1600; stop refuses only an inactive one, 588); `.event <id>`'s reply 586 and, since
  aaf3ad732, its `Driven by: <owner>; ...` line (`<core>`, a module's name, or `window/schedule`); the replies 1600-1603;
  `.quest remove` (473, the selection or self, the rewarded flag reset), `.unaura` (the selection, a creature too),
  `.cast self <id> triggered`, `.cooldown`, `.additem <id> -N`;
- the module at fork/1181dev (afe976da7): `mod-event-darkmoon-faire` registers `go_darkmoon_faire_music`, `npc_tonk_mine`,
  `npc_tonk_mortar`, `npc_steam_tonk` and `npc_sayge`; its conf has `Enable` only (no scheduler knob);
- the spell rows (`spell_template`): 24731 (triggered, visual 0), 24742, 24832 / 24743, 24933 (TARGET_ENUM_UNITS_SCRIPT_IN_CONE_60,
  its script target only 15328), 25003 (caster front), 25024 (caster's dest), 25026 / 25027 (1 s periodic trigger auras on the
  tonk), 27747 (the passive's regeneration), 24934 / 24936 (visual 0), 24935 (visual 0, root aura 26 on the player), 24937 (visual
  7330, the aura on the tonk), 23852 (Jubling Cooldown: visual 0, no aura, category 1071 for 7 days), 23851 (Hatch Egg), the eight
  Sayge buffs and their gossip menus (7363's answer 1 is intellect 23766);
- the quests 7905 / 7926 (the barkers to Gelvas), 7899 (Yebb, repeatable), 7946 (Morja) and the carnies' broadcast texts (four per
  text id, 7354 and 7382);
- the runner: the wire tap forms (`seen`, `gone`, `aura+` / `aura-`, `spell <id> by <who> hit on <target>`, `start <id> by <who>`
  for a non-triggered cast only, `sound object <id> at <name>`, `hp- <who> a/b`), the judge (`any`, `when`, premises, the
  window-clipped rule), `until`, `wait_for`, `expect_fail` (a declared step that passes changes nothing).

## Tool checks after the fixes

- `python -I test-cases/Darkmoon-Faire/df_cards.py`: wrote 6 cards; `--check`: up to date.
- `trt-0.2.1-0df1e971e-b383b27b03\trt.exe lint-cards test-cases/Darkmoon-Faire`: 6 cards, 6 clean, 0 errors, 0 in every rule
  (15 hop points checked against the spawn dumps, 9 moving creatures not checked).
- `trt.exe play <folder> --dry` on all six: "ok: the card resolves and is self-contained".
- LF only, no task ids in the generator or the cards.

## Verdict

| card | verdict |
|---|---|
| df-week | **GO** after the fixes below |
| df-elwynn | **GO** after the fixes below |
| df-sayge | **GO** after the fixes below |
| df-tonk | **GO** after the fixes below |
| df-jubjub | **GO** after the fixes below |
| df-mulgore | **GO** after the fixes below |

All six were **NO-GO as built**: the site cards rested on a conf knob that does not exist (finding 1), so on any world the next
scheduler pass undid their starts and stops; df-tonk and df-jubjub judged lines the wire never carries (findings 6, 9).

## Findings and fixes

1. **The knob does not exist (all five site cards).** The cards assumed `mod-event-darkmoon-faire.Scheduler` = 0 on the lab
   overlay; the module has `Enable` only and the scheduler is still the core's on every world, rows worlds too. Fix: the
   mode-agnostic freeze. The Setup heals a leftover freeze (`.event enable 4`), reads `.event 4`, and only while its
   `Driven by:` line names a driver (a build without the line: the core's) says `.event disable 4`; it then records the four
   events as found, stops the unwanted and starts the wanted one (4 frozen: `.event enable 4`, `.event start 4`, `.event disable
   4`, since a disabled event refuses a start and an inactive one only flips its flag). The Restore stops every active one,
   undoes the freeze, starts what the Setup found and compares (`df same ok`, and 4 no longer disabled). Mid-card starts of 4
   (df-elwynn Faire, df-mulgore Music) go through the same `trtgo`. One world config for all six.
2. **The Restore left the world changed.** It stopped what was active and let "the queue's last card or df-week" put the world
   back. Fix: finding 1's Restore puts back exactly what the Setup found.
3. **df-week judged a scheduler that may be frozen, and expected a fail that is not real.** A broken site card leaves 4 disabled,
   and df-week would read a stopped scheduler as red; its i3 `expect_fail` (D1) names a difference that holds only after the
   move (the core's scheduler runs on i3 today). Fix: its Setup heals the freeze and, after a heal, waits up to 130 s for a pass;
   the `expect_fail` is gone (the header says when it returns); W1 is now `.event 4`'s `Driven by:` line, recorded, with a
   forbid on `window/schedule` (nobody drives the faire), in place of a console "Darkmoon" line nobody prints.
4. **Reruns could not take the quests again.** 7905, 7926 and 7946 are not repeatable; a second run met no offer. Fix:
   `.quest remove` of each in the Setup (the lead selected); df-jubjub also takes a past run's eggs (19462 is unique) in the
   Setup and the Restore.
5. **The carnie texts were half the set.** 7354 and 7382 each draw one of four broadcast texts; the cards accepted two, so a fair
   draw failed half the runs. Fix: all four of each (`trtgx` takes any number of phrases).
6. **The cannon's Fire Cannon is never on the wire.** 24731 is triggered with no visual, so `start 24731` could not be seen.
   Fix (both cannons): Cannon Prep's aura on the lead (or its cast), the wings 24742 on the lead (the trigger's hit read through
   them), the trigger's cast of 24742 recorded.
7. **df-sayge's ninth answer and its leftovers.** The intellect buff has two paths (7341 answer 2, 7363 answer 1); 7363 was never
   walked. Fix: path 9 (4, 1), with `.unaura 23766` first so its buff is seen arriving. The Setup clears cooldowns (a run within
   2 h of the last met 7393); the Restore takes the eight buffs off and clears the cooldowns.
8. **df-tonk read what the 1.12 client cannot give, and depended on a random draw.** `GetPetActionInfo` gives names, not ids;
   the mine and the drain were judged only "when drawn"; T5 shot at nothing. Fix: the bar is read by name (Cannon, Mortar,
   Nitrous Boost, one of Activate MG Turret / Flamethrower / Shield Generator / Drop Mine); T1 by 24935's root and `seen 15328`
   (24934 / 24936 have no visual); T2 by 24937 on the tonk; the Cannon is pressed and 24933 recorded (its targets are only
   another Steam Tonk in the front cone: SHEET section 3); Mortar by `seen` / `spell 27745` / `gone` of 16121 and the forbid on
   One; the Mine and the Drain press the drawn slot or, when the bar lacks it, have the selected tonk cast 25024 / 25027 itself
   (`.cast self <id> triggered`, FALLBACK): the mine drops under the tonk and blows on it, the drain empties its 100 mana in
   about 15 s and drops; the release is `.unaura 24937` on the tonk, judged as T4 (27771, 9179, 24935 gone) and, in its own
   step, T3 (the tonk dead within 5 s); Reuse proves the console again and releases the second tonk.
9. **df-jubjub judged an aura that does not exist.** 23852 is a 7-day category cooldown with no aura and no visual. Fix: J4 is
   the egg used at once and still unhatched (`df kept 1 hatched 0`); J1 takes the mug's cast as `start` or `spell` and Morja's
   23845 likewise.
10. **Two windows.** df-tonk's T3 counted from a mark of the step before (window-clipped); df-week's heal record had no bound.
    Fix: T3 counts from its own step's start (the release is about 2 s before it); the record has `within = 40`.
11. **`depends`** named `mod-miscellaneous`. Fix: `mod-event-darkmoon-faire`, `HardcodedEvents.cpp`, `GameEventMgr.cpp`, trt.

## The builder's seven doubts

1. **Pet bar names:** Cannon (24933), Mortar (25003), Nitrous Boost (27746), and slot 4 one of Activate MG Turret (25026),
   Flamethrower (25027), Shield Generator (27759), Drop Mine (25024). The cards match the exact name.
2. **df-tonk's gaps:** the Cannon needs no aim but has no target alone (T5 recorded, section 3 of the SHEET); the mine and the
   drain are deterministic by the GM `.cast self` fallback; the release split into T4 and T3; the one console and Reuse kept.
3. **The knob:** none exists. The freeze gated on `Driven by:` (finding 1); df-week never freezes.
4. **Restore and global state:** the Restore puts back what the Setup found and undoes the freeze. The global state is
   game_event 4 / 5 / 23 / 24 and the freeze (a DB write stopping the scheduler for every player): "alone on its world" is the
   rule's own case.
5. **Quests and 23852:** 7905, 7926, 7899, 7946 and their givers are right; 23852 is the cooldown, not an aura (finding 9); the
   non-repeatable ones need `.quest remove` for a rerun (finding 4).
6. **`expect_fail` on i3:** Sayge (D3, D4: every step), the two Music steps (D5), and df-tonk's Mortar, Mine, Tonk gone (D6) are
   real; df-week's (D1) is not today and is removed.
7. **Wire forms:** `seen <who> `, `gone <who> `, `aura+ <who> <id> `, `spell <id> by <who> hit on <target>`, `start <id> by <who>`,
   `sound object <id> at <name>`, `hp- <who> a/b` are the tap's; `start` is printed only for a non-triggered cast, and a triggered
   cast without a visual is never on the wire (24731, 24934, 24936, 23852).

## The checklist, per card

| # | df-week | df-elwynn | df-sayge | df-tonk | df-jubjub | df-mulgore |
|---|---|---|---|---|---|---|
| 1 can it fall | a frozen or missing scheduler, a wrong week | a missing spawn, text, ticket, wing or sound | no fortune / buff on rows (D3, D4) | a tonk not summoned, a mortar or mine inert (D6) | no cast, no walk, a hatching egg | as df-elwynn |
| 2 GM-set | the stop / start it measures | the events, `.additem` of Yebb's items | `.cooldown`, `.unaura` | the mine / drain when undrawn, the release | `.additem` of the mug | the events |
| 3 places | none | one hop per spawn | one hop | one hop | one hop | the bluff's cannon by a hop (the lift not walked) |
| 4 world | `Driven by:` recorded | Setup's `Driven by:` | `.npc aiinfo` on Sayge (W2) | the Setup's `Driven by:` | the Setup's `Driven by:` | the Setup's `Driven by:` |
| 5 shortcuts | none | no fight | no fight | no fight | no fight | no fight |
| 6 anchors | the `.event` replies, polled | `seen` / `go+` / the chat | the gossip reads | the casts and auras | `move 14867`, the chat line | as df-elwynn |
| 7 scaled | no | no | no | no | no | no |
| 8 not seen | none | the flight arc, loudness | the fortune card's text | the tonk's driving | Jubjub's look | as df-elwynn |
| 9 console | `forbid_err` per step | per step | per step | per step | per step | per step |
| 10 stale | `depends` the module, `HardcodedEvents.cpp`, `GameEventMgr.cpp` | same | same | same | same | same |
| 11 Setup | the heal only | hop, freeze, quests cleared | hop, freeze, cooldowns | hop, freeze | hop, freeze, quest and eggs | hop, freeze, quest |
| 12 faction | One (no faction content) | One | One | One | One | Orko |

## Windows by hand

- **Setup (site cards):** `d4..d4e` 1.5 s around `.event 4` (586 and `Driven by:`); `fz` + 5 s the freeze decision; `f*` and `v*`
  1.5 s each around one reply; `ai..aie` (df-sayge) the `.npc aiinfo` wait.
- **df-elwynn / df-mulgore:** each judged step counts from its own start; the Faire checks from `a1` (the start) 12 s; Silas 160 s
  and Music 310 s are `wait_for` lines with the same windows.
- **df-tonk:** Console 12-14 s from the use (the summon 2 s after the root); Mortar 12 s (1.5 s cast, 5 s summon); Mine 12 s (3 s
  arm); Drain: the aura 6 s, its drop 60 s (about 15 s nominal); Release 6 s from `rel`; Tonk gone 10 s from its own start (5 s
  after the release); Reuse 18 s.
- **df-jubjub:** Flag gone waits on the Lua clock started at the mug (125 s), then reads; the egg 30 s.
- **df-week:** each `.event` read is its own window; the pass waits are 700 s (open check 6.1).
- **Restore:** `q*` and `r*` reads, `df same ok` after `z`.

## Rows

- `expect_fail` on i3: df-elwynn Music (D5), df-mulgore Music (D5), df-sayge every step (D3, D4), df-tonk Mortar, Mine, Tonk gone
  (D6). The rest is rows or core on both modes and is judged green on i3.
- df-week: none today (the core's scheduler drives i3 too); after the move a module-off world prints `window/schedule`, W1's
  forbid falls, and the three steps get an `expect_fail` naming D1 (until C1).
- The freeze is the same recipe on both: a world nobody drives is not frozen.

## Setup and Restore

- Setup: `.gm on`, the Lua, `.god on`, one hop far from the grounds, the heal, the freeze (gated), the four recorded, the
  unwanted stopped, the wanted started, the four read, the card's own clears (quests, eggs, cooldowns), `.gm off`.
- Restore: the card's own clears (buffs, eggs, cooldowns), the four stopped, the freeze undone, the found ones started, compared.
  A broken run's freeze is undone by the next Setup (`Event 4 is enabled!` in its log).

## RUN WITH / NOT WITH

Each card **alone on its world** for game_event 4, 5, 23, 24 and the scheduler (the freeze is a DB write that stops it for every
player). The six are not with each other, nor with any card that starts or stops those events. Lab worlds only (i1 C++, i2 its
spare, i3 rows), one after another in any order, no conf change between them.

## Points a lab run must prove first (the lab, read-only)

1. Whether the lab builds print `Driven by:` (aaf3ad732 or later); without it the site cards freeze anyway and W1 is empty.
2. `game_event` 4, 5, 23, 24: `disabled` 0 on i1, i2, i3 before the first run; i3's `mod-event-darkmoon-faire.Enable`.
3. The host's time zone and the pass cadence (SHEET 6.1).
4. The wire prints `sound object 8440` for the doodad (SHEET 6.6).
5. `.cooldown`, `.cast self <id> triggered`, `.quest remove` work on the lab account (SEC_DEVELOPER).
6. `CastPetAction` presses a pet-bar slot under benilla's protected-call gate (no green card uses it yet).
7. The spawn counts (SHEET 6.4).
