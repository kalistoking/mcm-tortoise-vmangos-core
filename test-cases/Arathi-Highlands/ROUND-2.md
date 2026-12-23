# Arathi Highlands: round 2

The cards (48bb57fb5) ran once per mode: rows on w1 and C++ on i2. The two green -lost cards of round 1 were not rerun.

| card | rows run | C++ run |
|---|---|---|
| ah-sunken-treasure | w1-20261114-221307: 6 / 2 (Cave, End) | i2-20261114-221310: 6 / 2 (Cave, End) |
| ah-death-from-below | w1-20261114-221735: 5 / 1 (Accept) | i2-20261114-221939: 5 / 1 (Waves) |
| ah-death-from-below-lost | w1-20261114-222741: 4 / 1 (Accept) | i2-20261114-223221: 5 / 0 |
| ah-new-plague | w1-20261114-223002: 9 / 0, 1 by eye | i2-20261114-223659: 9 / 0, 1 by eye |

The rows delta of update 20261115050000 was not on w1 for this round. It summons both surges at once and deletes Shakes's TURN_TO row. Every w1 red below that this delta fixes is named as such, and its card is unchanged.

Classes: **card**, **module**, **rows**, **world** and **tool**.

Times in trt.log are UTC, one hour behind the wire and lua logs.

## ah-sunken-treasure

### Cave on i2: two surges attack him, but one `attack start by 2776 on` (card)

The C++ summons both surges in one tick, and each one targets Phizzlethorpe at once:

- wire 22:16:49.175: `seen 2776 ... [0xf130000ad87a166f]` and `target 2776 -> 2768`.
- wire 22:16:49.175: `seen 2776 ... [0xf130000ad87a1670]` and `target 2776 -> 2768`.

Their SMSG_ATTACKSTART goes out in the summon's own tick. At that point the client does not have the surges yet, so the attack start never reaches the wire. The one `attack start by 2776 on ` in the window is a surge that turned on the lead 3 s later (22:16:52.335, `on player`).

Round 1's fix made this clause `per_unit`, and that fix missed the cause. `per_unit` keeps one line for each last guid in the brackets, which is the victim and not the surge. So the clause counted distinct victims.

**Fix:** the clause reads `target 2776 -> 2768 ` and counts it `per_caster`, once for each surge (the first guid), at least 2, in cv..s+4. That target value is what the create block carries from `JustSummoned`'s AttackStart. The SHEET's PH5 row and its card text are fixed too.

### Cave on w1: one surge only (rows, the delta fixes it)

- wire 22:15:29.580: the first surge's fight ends (`attack stop by 2776 on player`).
- wire 22:15:30.072: the second surge is seen, `seen 2776 ... [0xf130000ad87a1710]`.

The cause is the same as in round 1: data_flags 0x80 held the second summon. Update 20261115050000 sets both summon rows to 16. Until then, the `seen 2776` mn=2 and `target 2776 -> 2768` mn=2 clauses stay red on rows. There is no expect_fail.

### End on both modes: no `gone 2768` (tool; the card now reads the despawn elsewhere)

The despawn and the respawn did happen on both modes:

- i2: trt.log 21:18:25.016Z `follow: the followee is gone — follow ends` (22:18:25.016 local, h+1.5). Then 21:18:30.634Z `by-name: "Professor Phizzlethorpe" ... guid 0xf130000ad0002c54 ... ftpl Some(35)`.
- w1: trt.log 21:16:48.107Z, the same line (h+1.4). Just before it: `watch: creature 11348 not streamed`.
- On both, `.npc info` then reads Faction 35 and npcFlags 2.

The wire tap writes nothing here. The C++ calls `DisappearAndDie()` and then `Respawn()` in the same update (`ScriptedEscortAI.cpp:275-281`). The rows despawn and bring him back after 1 s. Either way, the same guid is created again inside the client's 2 s fade. The tap reads the fading store until the new one is indexed (`wire.rs`, `the_guids_own` / `tapped`), so the guid never leaves its list, and no `gone` or `seen` is written. The clause can never pass with this tap.

**Fix:** PH9 is now judged on the client's own log:

- trt.log `follow: the followee is gone` within 5 s of h. The lead still follows him from the until that ends at h.
- Then `-> "Professor Phizzlethorpe" guid`, the next pick by name, within 8 s of that line. A pick of a missing unit reads `-> NO MATCH`. His spawn's respawn time is 400 s, so finding him there proves the instant respawn.
- Faction 35 and npcFlags 2 stay judged.

The SHEET's PH9 row and its card text are fixed.

This is a tool gap that the card avoids. A tap that wrote `gone` / `seen` on a guid's destroy and create packets would give the wire proof back.

## ah-death-from-below

### Waves on i2: Shakes's "If we can just hold them now" never heard (card)

- lua 22:23:57.722: `ah sayhold=none ah typhold=nil spk=nil`.
- Wave 3 was seen at 22:23:48.669.
- The lead's last position before it: track 22:23:33.410, `pos player -2120.7 -2003.8`. Rooted and in melee, he did not move again until 22:24:29. That spot is 42.5 yd from Shakes's post (-2086.35, -2028.79).
- Shakes stood at his post: his last move was the walk home at 22:23:08.691.

`MonsterSay` reaches ListenRange.Say: 25 yd by the core's default, 40 yd in mangosd.conf.dist. 42.5 yd is beyond both.

The lead had run out to meet wave 2 on its path. trtft picks a naga by name as soon as it is streamed, 90 yd off. The wave-2 fallback came at 22:23:49.702, after wave 3 had already appeared. On w1 the lead stayed near, and the line was heard (`sayhold=ok dt=39.9`).

**Fix:**

- Between the waves, the lead lets the melee go and follows Shakes back to his side: `trtnear` within 9.9 yd for two ticks, at most 12 s.
- From wave 2 on, trtft takes a naga only within 30 yd (CheckInteractDistance 4, a new `trtFR` gate). So the lead waits beside Shakes for the naga that run to their spot 26 yd from him.
- Wave 2's cap is now 6 s after the first in-range pick, down from 18 s. Then come the `.aoedamage` fallback and the walk back, before wave 3 can come (w2+20, or 20 s after Shakes's evade).
- The SH5 clause is unchanged: w1+39..w1+82.

### Accept on w1: `move 2610 walk to -2086.4 -2028.8 3.2 2 pts 1 ms` at 22:18:36 (rows, the delta fixes it)

This is the facing move of TURN_TO row 667/5. Update 20261115050000 deletes it. The forbid stays.

## ah-death-from-below-lost

**Accept on w1:** the same TURN_TO move at 22:28:43 (rows, the delta fixes it). i2 is green. The card is unchanged, apart from the shared helper line (the trtFR gate, which is nil here).

## Changes in the other cards

ah-sunken-treasure-lost, ah-new-plague and ah-new-plague-lost change only in the shared helper Lua line. trtft gets the `trtFR` gate, which is nil unless a card sets it, and none of these cards sets it.

## Checks

- `python -I ah_cards.py` and the same with `--check`: up to date.
- `lint-cards`: 6 cards, 0 errors.
- `play --dry` on all six cards: ok.

## Order for round 3

- Rerun ah-sunken-treasure and ah-death-from-below on both modes. Rerun ah-death-from-below-lost on w1 after update 20261115050000 is applied (and the world restarted).
- ah-sunken-treasure-lost before ah-sunken-treasure.
- ah-death-from-below before ah-death-from-below-lost, then 420 s before either Shakes card again on that world: Shakes is gone for 400 s after the lost card.
- Never Phizzlethorpe's and Shakes's events at once.
