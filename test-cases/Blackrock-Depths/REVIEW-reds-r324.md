# Review: the card fixes after the first rows runs r322-r324 (dim-*, brd-*)

Opus review, 2026-11-09, of `17f04ce90..143c60f86` (c7a2e9515 Dire Maul, f3167e70d Blackrock Depths, merge 143c60f86) on
`tc/dim-reds`. Evidence: `Claude outputs/dim-brd-r322-r324-reds.md` and the run folders w1-20261109-023545, i3-20261109-023749,
w1-20261109-025840, i3-20261109-025904. C++ and rows read on `fork/1181dev` (8df04cdb1). Line cites are in the generators as they
stand after this review (`dim` = `Dire-Maul/dim_cards.py`, `brd` = `Blackrock-Depths/brd_cards.py`).

## Verdict

**GO with the fixes below.** The fix commits cured most first causes, but nine cards still had a defect: a cure that could not
work (AL9, trap, immolthar, gloomrel), a wrong measure (IB1, IB2), a weak or missing measure (GE2), a hop that missed (senators,
base walkers) or a first cause left in place (vault). All fixed here. Gates: both `--check` up to date; `lint-cards` 0 errors
on dim-*/brd-* (only b53 and b296j are left, out of scope); `play --dry` ok on the 15 changed cards; 0 CR bytes.

## Dire Maul

| Card | Verdict | Why (cite) |
|---|---|---|
| dim-alzzin | fixed | AL9: a GM already sees the unspawned shards, so no `go+` came after the kill. r322 logged them at the `.gm on` (02:38:51) and not after the 02:38:57 kill. The kill now runs with GM off (`dim:1316-1319`). AL2's fix is OK (the run's `auras 11492: 22128 22660` fall in the pull). |
| dim-trap | fixed | The core has no `.quest reward` command (`Chat.cpp:524-529`), so 5518 is now turned in to Knot as a player, and `Rewarded: Yes` is a premise (`dim:1751-1770`). The `.additem 18258` is gone: it is in no condition (C++ `inst:1099-1101`; rows 429084-429086). A clear round the trap and Knot now removes the warlocks behind r322's `cast failed 6478 0x23`. Slip'kik stays: a single spawn counts as a boss (`dim:1732-1740`). |
| dim-immolthar | fixed | The fix added a GM-off `UnitCanAttack` read on his live spot. That makes him aggro before the pull's mark, so the pull's `attack start` wait would abort (the same failure as west-trash). The read is removed. Freedom is now shown by the slot premise and the live hop's pick, which fails while he is NOT_SELECTABLE (`dim:1446-1452`). |
| dim-zevrim | fixed | IB1: the gossip frame opens on both worlds (`GossipHello_npc_ecorcefer` returns false while he lives; rows read `frame=yes`), so the card now checks that the door option is absent (`dim:1193-1202`). IB2: the client name is stale (`NO MATCH`), so the card picks him by either name and reads `.npc info` `Entry: 14241.` (`dim:1216-1225`). IB2's yell in the Death window: OK. |
| dim-ritual | fixed (limit) | The Mend round aborted on an up node: `no service on gameobject 99787`. Which node breaks is chance, and a card cannot branch on it. DR2 moved to E in the SHEET; the step keeps DR4 (`dim:1599-1606`). |
| dim-tendris | OK | Two-space text, per_caster. `mn=6` is fragile: the 8 Protectors spawn 170-290 yd off and move along waypoints. |
| dim-crystals, dim-pusillin, dim-kromcrush, dim-brute, dim-ritual-second, dim-king, dim-west-trash, dim-tortheldrin | OK | Entry instead of guid; w(11) before the hops; the two-pick gossip; Ferra's live hop; DR8 since n2; Two at the entrance; the live hop. |

## Blackrock Depths

| Card | Verdict | Why (cite) |
|---|---|---|
| brd-gerstahn | fixed | Mana Burn picks a random attacker every 10 s on both worlds, and the cast fails on a Warrior (`ge:76-83`, rows 901802 target type 4). The cast stays recorded (`st`, `mn 0 mx 3`). Forbids now judge the deterministic part: no start off the 14/24/34 s grid, and never one at One (`brd:1232-1240`). SHEET GE2 is "M (part E)" and appears in the Chance line. |
| brd-base-fire, brd-base-rest | fixed | `hop_creature` came before the 7 s world proof, so Roccor/Fineous walked off before the level read. The hop now sits right before the read (`brd:1113-1118`). |
| brd-senators | fixed | The hop's z was -91.9 (the scene's floor). The living senators 90617-90619 stand at z -85.07, so the hop now uses that z (`brd:1545-1546`). It is in the judged kill step, as setup before d3. |
| brd-vault | fixed | VA1's first cause was not fixed. At the `.gm off`, Stilgiss, Verek and four trash at the vault's mouth attacked, and 6477 failed. Now the trash is removed by a clear that never reaches the dormant constructs (Stoned 10255), and the warders are killed by gated kills in the Setup (`brd:1580-1595`). |
| brd-tomb-gloomrel | fixed (limit) | The base chalice 252540 already stands (spawntimesecs 25). Both worlds respawn it only if it is not spawned (`ScriptedInstance.cpp:44-45`, rows command 9), so the tribute changes nothing that can be seen, and the old "Not spawned" read at +300 s would be red on both. The chalice reads are dropped and TS2's menu stays (`brd:4122-4136`). This is a base-data question for the owner. |
| brd-phalanx | fixed | `.go creature 47703` snapped One 0.1 yd under the floor, and he fell 470 yd. The hop is now `.go xyz` 0.5 yd above Plugger's spawn (`brd:4307-4310`). Unverified until a run. |
| brd-theldren | fixed (guard) | Two now stands as a player beside the summoned Theldren. A premise forbid catches Theldren attacking anyone before the pull (`brd:4440-4447`). |
| brd-plugger | OK | The Setup-window Demon Armor clause is legal: the window belongs to the step whose mark opens it (`judge.rs` `owner_span`). The stale comment on the party read is fixed (`brd:4242`). Two cannot hit Plugger before the pull, because Plugger is not hostile until engaged. |
| brd-emperor | OK | The dais hop sits in the Setup and the control Scene steps. gm_on in `_scene_acts` only touches control steps; `engage_here` turns GM off at the pull. |
| brd-argelmach, brd-hurley, brd-magmus, brd-ribbly, brd-bridge, brd-kharan, brd-lyceum, brd-load, brd-tomb, brd-tomb-teach | OK | per_caster; `st()` (the logs start at +5.1 s); dist=3 and SELF_PICK; walk_to 691; the mark before the helpers; the barrier; the Magmus hop. |

## Unjudged, and why

- DR2 (a player's mend, dim-ritual): chance, and a card cannot branch on it. Now E.
- TS2's chalice (brd-tomb-gloomrel): the base spawn masks the script on both worlds. Part E, waiting on the owner’s call on the data.
- GE2's cast itself (brd-gerstahn): a random pick of One or Two. Recorded, not judged. Whether Two is on the threat list is unproven.
- Not verified by any run yet: dim-zevrim's Pod (PD1, "not streamed"), the phalanx floor hop, the theldren pre-pull premise, the
  trap turn-in through the gossip frame, and the vault clear's reach. Doomgrip's d=18.7 is still unread.
