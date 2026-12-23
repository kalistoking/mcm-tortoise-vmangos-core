# Ashenvale, round 1: the reds, their causes and the fixes

Runs (rows world i3 / C++ world i1, batch folders under `tortoise-runs/`):
av-feero-lost i3-20261114-175453 / i1-20261114-175454; av-feero i3-20261114-180408 / i1-20261114-180453;
av-vorsha-lost i3-20261114-181237 / i1-20261114-181335 (green, reference); av-vorsha i3-20261114-182451 / i1-20261114-182612;
av-ruul i3-20261114-183202 / i1-20261114-183329; av-torek i3-20261114-184036 / i1-20261114-184246;
av-foulweald i3-20261114-184553 / i1-20261114-184818.

Every red below is the same on both modes, and the rows world ran the rows package (`.npc aiinfo`: `AIName: EventAI ... ScriptName: ...`,
faction and npc flags set at the accept), so no red is a module or a rows defect: all are **card** faults. All are fixed in `av_cards.py`.

## Shared causes (several cards)

- **A kill counted twice.** The death count read every `CHAT_MSG_COMBAT_HOSTILE_DEATH` line with the name, and a kill of the lead's prints two:
  combat log i1-20261114-180453 `18:08:50.451 You have slain Dark Strand Assassin!` and `18:08:50.453 Dark Strand Assassin dies.` So every fight
  ended at half its deaths (feero, vorsha, ruul). Fix: only the "dies" line counts.
- **The escort unguarded.** With the fight ended early, the ambush killed the escort: wire i1-20261114-180453 `18:09:02.550 hp- 4484 0/532`, rows
  `18:07:56.240`; Muglash at `hp- 12717 97/847` by 18:32:53. Fix: the escort's guard (the Westfall model): the hits on the escort are summed from
  the creature-vs-creature melee and spell lines, and at 30 % of his health a FALLBACK `.aoedamage 20000 40` ends the fight around him, at most
  once in 5 s. Each step after a fight now takes "the escort's quest has not failed" as its premise, and each fight step forbids the escort's
  `hp- <entry> 0/`, so a lost escort is one red in its own step, not a cascade.
- **A far target.** The fight tick's `TargetNearestEnemy()` / `TargetByName` had no range: i1-20261114-183329 k2 took a static Thistlefur Totemic
  far off the ambush (the `.aoedamage` at 18:39:01.925 hit nothing of the ambush). Fix: a target counts only within the client's range 4 (28 yd).
- **Facing.** Fights and defences now turn to the target on every tick (`until` with `face = true`).

## av-feero-lost

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Away | the forbid "[COMPLETE]" matched the `.quest status 976` reply's own line `1. [Prevent] Quest ID: 973 - [COMPLETE]` (chat i3 18:02:54, i1 18:03:27) | card | the forbid is "Quest ID: 976 - [COMPLETE]" |
| both | Back | the fail came on the way (i1 `Supplies to Auberdine failed.` 18:03:17.149, `gone 4484` 18:03:19.159, `seen 4484 hp 532/532 at 3176.7 188.2` 18:03:27.094; i3 18:02:39.7 / 18:02:41.731 / 18:02:49.078), so Feero was back before Back's window (step start .. f+41) opened | card | the gone and the respawn are read in Away: `gone 4484 ` in the step, and `seen 4484 hp 532/532 at 3176.7 188.2` anchored on it at gone + 4..16 s; Away holds to fail + 20 s; Back keeps the faction and flags reads |

## av-feero

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Ambush1 | `attack start by 3879 on player` was `per_unit`, which groups by the line's last guid (the player's): four lines at 18:08:35.521 (i1) counted one | card | `per_caster` (the assassin's guid) |
| both | Ambush1 (cont.) | the doubled count ended the fight after two of four assassins (k1 18:09:01.265); the other two killed Feero (`hp- 4484 0/532` 18:09:02.550, `Supplies to Auberdine failed.`) | card | "dies" only; the escort's guard |
| both | Ambush2, Final, End | cascade: Feero dead, no 1373, 1374, gone | card | as above; the escort premise per step and the forbid of his death |

## av-vorsha

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Brazier | the use is a 4.6 s cast of 6477: i1 `start 6477 by player` 18:31:38.269, `spell 6477 by player hit on 178247` 18:31:42.901, `go~ 178247 state 1 -> 0` 18:31:42.927, 8410 at 18:31:42.899 (i3 18:30:01.777 / 18:30:06.448 / .474); the card read the state at click + 1.2 s and 8410 in click..+3 | card | a `wait_for` the wire's cast hit on 178247 (12 s), the use's clock from the hit; the hit is the step's premise |
| both | Waves | the doubled count: k1 at 18:32:11 after two of three deaths, k2 and kv at once (18:32:25 / 18:32:27); Vorsha never came while the card stood; Muglash fell to 97/847 | card | "dies" only; the guard (254 of 847) |
| both | End | cascade of Waves (kv taken before Vorsha) | card | as above, and the escort premise |

## av-ruul

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Ambush2 | the doubled count ended k1 after two kills (i1 k1 18:38:17; the pathfinder was killed in Ambush2's defence at 18:38:30, so a2 came at once); k2 took a far static Totemic; the lead then stood (`hold_until` x95 / x71) while Ruul walked on: `Freedom to Ruul failed.` i1 18:39:11.200, i3 18:38:22.723, so no ambush 2 came | card | "dies" only; the 28 yd pick; x95 and x71 are defending follows of Ruul, not holds; the guard (371 of 1238) |
| i3 | Ambush2 (swing) | `swing refused: facing` 18:36:48.668 in the defence | card | defending follows turn to the target every tick |
| both | End | cascade (Ruul lost, no 8265) | card | as above, and the escort premise |

## av-torek

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Path, Gate, End (cannot judge) | the moved premise asked > 60 yd from the spawn 20 s after the accept, the lead stood at `av pm d=51.0` (i1 18:45:52.577; i3 51.5) though Torek ran (wire moves to 1840, -2149, about 110 yd), so the moved flag was false and every later step was cannot judge | card | the premise's distance is 30 yd (a standing Torek is 0 yd) |

## av-foulweald

| mode | red step | cause (log line) | class | fix |
|---|---|---|---|---|
| both | Banner (FW4) | the lead stood 1.4 yd from the banner (2239.4, -1548.0), on the Foulwealds' walk to it, and each attacked him instead: i1 `attack start by 12921 on player` 18:51:36.552 and 18:51:44.628 (3.5-3.8 yd off); one in combat never channels, so the first 8398 / `start 20786 by 12921` came at 18:52:49 (u + 85, a replacement out of combat; i3 18:50:30, u + 106) | card | after the planting's read the lead walks 20 yd south-east to (2250, -1565), off the four spots' walks, until the first 8398; the wire showed no static within 40 yd of that spot |
| both | Banner (swing) | `swing refused: facing` i1 18:52:21.696, i3 18:49:45.273: the swing at a new Foulweald attacking from behind, 22-66 ms after the hold took it, before its first turn | card | the fight `until`s turn to the target every tick, and with the lead off the walks no Foulweald comes at his back |
| i1 | Murgut (FW8) | `.gobject near 15` at m + 1 answered `Found near gameobjects (distance 15.000000): 0` (18:54:25.633): the lead had chased a Foulweald off the banner; the aura 178207 was there (listed at 18:54:51) | card | from u + 173 s the lead walks back to the use's place by the banner before Murgut and the reads |
| both | Loot (FW10) | the basket's Opening cast 22810 was broken by the Foulwealds still on the lead: i1 `start 22810 by player` 18:54:55.431 and no hit (Foulweald 0x...1690 hitting the player), i3 `cast failed 22810 reason 0x23` (interrupted) 18:52:17.218 under two Foulwealds' melee; so no loot, 6621 INCOMPLETE | card | at u + 173 s (no replacement after 170 s, `av:837-862`) one FALLBACK `.aoedamage 5000 45` from the banner clears the Foulwealds left |

## Not fixed

None: no red in this round is a module, rows, world or tool fault.

## Round 2

Ready: all six (and av-vorsha-lost, regenerated with the shared helpers, unchanged in what it judges). Order and spacing per world:
av-feero-lost before av-feero (Feero is back 10 s after the fail; the failed 976 is abandoned at the end); av-vorsha-lost before av-vorsha
(Muglash back 300 s after an end), and neither while av-foulweald's Karang accept runs; Ruul and Torek are back 300 s after an end;
av-foulweald needs 10 min between runs on one world. No run between 02:00 and 03:00.
