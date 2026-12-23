# Blackrock Depths cards: review (Opus, 2026-11-09)

Scope: the 28 brd-* cards of `brd_cards.py` against SHEET.md, fork/1181dev 97d425a1b (`modules/mod-blackrock-depths`,
REVIEW-brd2.md, `sql/d6/blackrock_depths_as_rows.sql`; the module and the rows are unchanged since 06a4cfca5, which the
cards cite), `test-cases/README.md` and the gaps checklist.

## Verdict

GO for the first runs on both modes (C++: module on; rows: i3, w1). One expect_fail (brd-emperor, "Pull, solo (Hand)",
rows worlds i3 and w1, D26: the module is wrong). Gates: `--check` clean, `lint-cards` 28 cards / 0 errors, `play --dry`
ok on all 28, 0 CR bytes, the diff touches only `test-cases/`.

## Fixed

- Card bugs: brd-jail-fail's fail steps (a12j Krok 5-6) called trtaccept / trtstay / ... defined only in Krok 1: the
  helpers are now prepended. brd-flamelash and brd-theldren called undefined `trtsee` / `trttarget`: inlined. EM3's forbid
  "hit on player" also matched Two (`player-<guid>` on the wire, trt wire.rs `who`): now "hit on player [" (One) beside an
  expect "hit on player-" (Two); PL2 and PL5 the same. A literal "%%" in seven unformatted quotes is now "%".
- Setup: Mining 230 is `.learn 2575` then `.setskill 186 230 300` with no selection (ClearTarget first): `.setskill`
  refuses a skill One lacks and a creature selection (Commands.cpp:498-545).
- PL6 cannot be produced (Pick Pocket needs a stealthed rogue; `.cast 921 triggered` does not reach SpellHit): the scene is
  removed, PL6 is E in the SHEET. In its place brd-plugger kills a Grim Patron and reads PT3 (the patrons faction 54).
- brd-vault: no expect_fail; DG2 reads the heal on Doomgrip (`hp+ 9476`).
- JB10 back as M in brd-jail-fail: a guardsman 8891 summoned beside the escort, one of Windsor's three aggro lines in 20 s.
  JB1's "offered again" read: neither mode gates the offer (C++ gates the escort start, `bd:1804-1821`; the rows
  quest_start terminates, `rows:1397`), so the card records the offer and asserts data 38 stays 2 with no restart line.
- Grebmar's three spell windows 0..22.5 s (generic_spell_ai: first cast at once, then every 10-20 s).
- Row ids added to eight unmapped jail checks (JB_MAP: the cell 35810, the supply door, the crate, data 38, Tobias' cell).
- RETIRED holds the 34 removed ids, so MAP.tsv and INDEX.md drop them; the header says 28 cards.

## Old cards carried (34 removed in one commit)

| Old card(s) | New card | Carried; added in the review |
|---|---|---|
| b289o, b289oc | brd-load | IN5, IN6; added the bar door 15298 state 0 after the absence (`inst:404-409`, `rows:2364`); the tomb exit is brd-tomb TS11, arena gate 3 brd-ring |
| b289r, b289rc | brd-ring | Krok 1-4 whole (inlined); RL3 count added; the rows-only W2 pair replaced by the both-mode W2 |
| b289rw, b289rwc | brd-ring-wipe | Krok 1-3 whole (inlined); slot 52 (rows-only) dropped |
| b289rt, b289rtc | brd-theldren | the banner flow; added the banner 399068 "Not spawned" premise |
| a12g | brd-guzzler, brd-plugger | Krok 1-3 whole in guzzler, Krok 4 whole in plugger (inlined); PL6's scene removed (E) |
| b289p, b289pc | brd-plugger | PT3 (a patron killed: Guzzling and Hammered Patrons faction 54, `inst:567-582`, rows 2300058); slot 47 rows-only, not asserted |
| b289t, b289tc | brd-tomb | TS3, TS11; added Seeth'rel faction 734 30 s after Anger'rel (`t7:215-228`, `rows:906`) |
| a12 | brd-tomb-gloomrel, brd-tomb, brd-vault, brd-kharan | TS2, TS3-TS6, VA1, VA2; added Kharan without the quest (no "All is not lost", no princess line; quests 4342, 4001 absent) |
| b289l, b289lc | brd-lyceum | LY1, LY2; added the doors shut after the first use and no Magmus yell between the uses |
| b289i, b289ic | brd-magmus | MA5; added the rest read (data 5 = 0, three doors shut), the doors shut at the pull (MA1) and open at the evade (MA4) |
| b289q, b289qc | brd-emperor | EM6; added the run without 4362 / 4003: Magmus dead, no swap (8929 stays, no 10076, `inst:702-725`) |
| b289s, b289sc | brd-senators | SE1 |
| b289d, b289dc | brd-vault | CO1, CO2, DG1, DG4; DG2 on Doomgrip |
| ar02k8, ar02k8b101 | brd-hurley | HU1, HU5; added no Drunken Rage 14872 by Hurley during the pull |
| b289x, b289xc | brd-ribbly, brd-argelmach | RI1, AR1 |
| b289f, b289fc | brd-flamelash | FL1, FL2, FL4; "see Burning Spirit" premise before the forbid |
| a12j, a12jp | brd-jail | Krok 1-6 whole (inlined), JB1-JB8 |
| a12j5, a12j6 | brd-jail-fail | JB1, JB9 with the helpers defined; JB10 new |

## Unverified items

Resolved (22): Kharan's race, W2 class (npc_kharan_mighthammer: no GetAI, aiinfo prints the ScriptName) and options; the
patrons' death on both modes; the Iron Hall doors (`inst:806-825`, rows 993821-993823 on 43001); the bar door on load; EM6
without the quest; the tomb calls 30 s apart on both modes; Windsor's aggro lines on both modes; JB1's semantics; the Mining
setup; "Smelt Dark Iron" is both 14891 and 14894 (read by name); `.npc summon` exists (a temp summon at the GM); Pyron's
spells (90260, 13341 at 0, then 6-12 s; map 0 only); Grebmar's timings; Moira's heal needs the Emperor under 100 % (the card
pushes him to 90 %); Two's wire name; `.gobject info`'s reply ("GO State: N", "Object is spawned." / "Not spawned"); the
tomb gossip labels on both modes; Argelmach's protectors (six static spawns within 80 yd, 6-73 yd; 47256 at 81.6 out; mn 3
kept as the floor); RL7's yells (-1000011/12/15 are Grimstone's WP0/1/4 says, `bd:247-270`, read where the old card read
them); the row-id maps (every replayed check checked against its old quote); the chance lines (mn 0, recorded: a hold
cannot redden them); the tomb's "attack start" (no such clause in brd-tomb).

Left unasserted, each named in its card header (14): PL6 (class); GZ2's emote 7797 (client emote line); TS8's FAIL 2
between 1 and 0; TH3 / TH9 Two's distance; TH1's no-ring-boss half; RL4's kind (chance); the Phalanx patrol's other two
spawns; Kharan's menu text ids (recorded); the coffer counts and slot 46 (C++ member vs rows slot); slot 47 (rows only);
RK1's emote; the ale count (C++ member `inst:750-752`, rows slot 44); RK2's walk; RK3's WP0 jump.

## Plays like a player

Every forbid has a window inside its step (`lint-cards` window-bound 0) and reads a chat or wire line; every `eyes` has
its shot in the step; no `wait_for` waits in a fight without a melee hold (the fight wait_fors are the pull's own
"attack start", before the swing). Est changed for brd-magmus (200), brd-plugger (1110), brd-emperor (600) and
brd-jail-fail (+JB10); every timeout is `timeout_of(est)`, and each card's sum of fixed waits is far under it.
brd-tomb-teach stays a card: its One needs 4083 rewarded, brd-tomb-gloomrel's needs it absent, and [setup] is per card;
SHEET 5 lists it.

## Gaps checklist

1. Falsifiable: each clause names a line a broken world would lack or show; the decoration (W3's AIName, the menu texts,
   the offer) is recorded, not asserted.
2. GM-set: Mining 230, the quests (Setup), the ring boss on demand (brd-ring-bosses summons), JB10's guardsman, the pushes
   to a health (`.damage`); played: gossip, clicks, uses, the pulls, the escorts.
3. Teleports: `.go` to the subject's spot (the Setup's one hop); the Tomb, the vault doors and the jail cells are used
   from beside them.
4. World: W2 per card (the AI class names C++ or CreatureEventAI); the d6 package version is the run's, not the card's.
5. Shortcuts: kills by `.damage` / `.aoedamage` after the measured phase; each fight step reads its phases first.
6. Anchors: windows open on marks and `attack start` anchors; the hard-counted ones (tomb 30 s, Grebmar, Pyron) carry
   their source's timer plus a margin.
7. Scaled: none.
8. Not seen: emotes, walks and paths (RK1-RK3, RK7, FL3 eyes); the shots are the owner’s.
9. Console: `forbid_err` on every card, no `allow`.
10. Staleness: the header names fork/1181dev 06a4cfca5 (unchanged at 97d425a1b); a module or rows change makes them stale.
11. Setup: the server's scene (one instance, one hop, the trash within r yd despawned), the world proof, nothing more.
