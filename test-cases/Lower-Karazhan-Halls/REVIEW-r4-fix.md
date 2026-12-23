# Review: the round-4 card fixes (ba05d6a37..ef27d58c9)

Verdict: **GO as built (ef27d58c9).** The builder's commit answers the three card causes in the round-4 diagnosis. No change was
needed. No check is weakened. Only lk-moroes, lk-leaper and lk-trash-grellkin changed (plus two `lk_floor.tsv` rows for the new
point); the other 18 lk- cards are untouched.

## Findings

1. **lk-moroes M8: GO.**
   - M8 (`lk_cards.py:1218-1220`, `Moroes/lk-moroes/card.toml:219`) now expects `" 57098 x1 ["` within 1 s of the first
     `spell 57098 by 61225 hit on ` after `g1g`, with no `any`.
   - The text matches the real lines for a bot and for One:
     - w1-20261130-054210 `wire.log:2410` hit on `player-54`, `:2413` `aura+ player-54 57098 x1 [0x36]` (+50 ms);
     - w2-20261130-054210 `wire.log:3226` hit on `player-64`, `:3229` `aura+ player-64 57098 x1 [0x40]` (+83 ms);
     - One's form, w1 `:2485` `aura+ player 57098 x1 [0x35]`.
   - Nothing else can print it in the window:
     - the anchor line itself reads `57098 by`, and the `auras <who>: ... 57098 [..]` summary has no `x<n>`;
     - `aura-` has no stack field (trt `wire.rs:279`); `x<n>` comes only from `aura+` (`:283`) and `aura~` (`:289`);
     - an `aura~` needs a stack change on a unit that already holds 57098; the spell has stackAmount 0, and no run in
       `tortoise-runs` has an `aura~ ... 57098` line (every ` 57098 x1 [` line there is an `aura+`);
     - only Moroes casts 57098, and the anchor is his first hit after the challenge, so no earlier holder exists.
   - It stays red with no aura: `min = 1` in a 1 s window. A refresh (no `aura+`) would also be a red, never a green. No hit at
     all leaves the anchor unplaced (nelze), while M7 goes red.
2. **lk-leaper Ranged: GO.**
   - The point (`lk_cards.py:1494-1495`) is (-10888.0, -1722.5). `lk_floor.tsv` has the floor 90.4699 for z 90.47 / 90.72.
   - The review resampled the straight lines every 0.25 yd with `vmapfloor batch` (`<wow>/data - pro 1.18.2_7272`, map 532):
     - from the spawn, from the w2 step-out (-10871.0, -1720.7) and from the w1 step-out (-10866.8, -1725.4): 0 of 74 / 69 / 86
       samples lack the 90.47 floor or have a surface at 90.9-94;
     - the old point's line from the w2 step-out has 17 such samples, which reproduces the diagnosis.
   - The blocker's south edge is y -1719.5. The new lines pass it at y about -1721.5 (from the w2 step-out) or further south.
   - The walk is 18.44 yd from the spawn. The round-4 walks started at the spawn (`walk 20.1 yd` to the old point, which lies
     20.05 yd from it). The premise reads `yd, reached X` (no figure), so the 18 yd text cannot cause a false nelze.
   - `.los` (`Commands.cpp:6876-6893`, SEC_OBSERVER, `Chat.cpp:949`):
     - it checks `One->IsWithinLOSInMap(selection)`. The ray runs from One's position + One's collision height to the Leaper's
       position + 1.0 (`Object.cpp:1519-1546`);
     - the leap's check runs the other way, from the Leaper to One: the C++ in `CreatureAI.cpp:100-104`, the rows in
       `Spell.cpp:5764`. That ray runs from the Leaper + his collision height to One + 1.0;
     - so a `.los` pass can still come with a refused leap if an edge grazes one ray and not the other, or if the geometry changes
       after the read at about +13.5 s. That gives a red T19, never a green. The blocker here is about 20 yd tall, so both rays
       agree for it.
   - The selection: `pick(LEAP)` is `TargetByName` (`lk_cards.py:124-126`), which sets the server selection. Moroes M9's `.unaura`
     relies on the same thing and passed on both worlds in round 4 (verdict.md lines 47-49).
     - In this step the target is already the Leaper from the pick after `trtA2`, so the until returns at once and sends nothing new.
     - `TargetByName` starts no swing. The step is a fight because of the first Leaper's GM kill (`judge.rs:2816-2833`), and the pick
       adds no swing to it.
   - The reply is a system message, read from `chat`. The same log carries M9's `Target unit has ...` reply. `Target is NOT in line
     of sight.` does not contain `Target is in line of sight.`, and a missing selection answers LANG_SELECT_CHAR_OR_CREATURE. Both give
     nelze.
3. **lk-trash-grellkin Second / Shield: GO.**
   - `.die` (`Commands.cpp:2890-2925`, SEC_DEVELOPER like `.damage`, `Chat.cpp:944`) needs a server selection and kills it through
     `DealDamage` (GM.CreditOnDie).
     - The Lua sends it only when the client target is named `Grellkin Channeler` (`lk_cards.py:1369`). A click that did not take
       leaves the Heal step's Weaver as the target: no `.die` is sent, and the k2 premise gives nelze.
     - Pali (One) cannot be killed: his own name never passes the guard. There is no Two in this card.
   - "Second" is no fight. Its actions are a click, waits, marks and a Lua chunk with `'.die'`. `is_fight` (`judge.rs:2816-2833`)
     takes only `.damage`, `face` and a melee hold, so the click's swing is not judged.
   - The cast windows:
     - Second's forbid covers kd..kd+1.5 (`lk_cards.py:1374`). The step ends after `w(1.5)` from kd, about 20 ms later
       (round 4's step boundary: `he` 05:48:20.239, next step 05:48:20.256). Shield's forbid runs from `sh`, its first action after
       the start mark (`:1391`).
     - That leaves a gap of about 20-40 ms after the kill, which is negligible. A Heal or Grellfire started before kd is cut by
       the death.
   - Shield's premises and its T8 claim are unchanged (`:1391-1405`); only the forbid's start moved from `kd` to `sh`.
     - A missed kill no longer makes Shield nelze, because k2 now lives in Second. It still makes Second nelze, and a card is green
       only when every step passed (trt `testrun/mod.rs:1626`), so a missed kill cannot give a green card.

## Checks

- `lk_cards.py --check`: up to date, 21 cards.
- `trt play <id> --dry` with `dist\trt-0.2.1-b0e07d24e-b4fe2e2d05`, from the trt repository: rc 0 on all 21 lk- cards (and the 5
  old a14 cards).
- `trt lint-cards test-cases/Lower-Karazhan-Halls`: no lk- line. The 10 errors and 4 warnings are the old a14 cards' known ones.
- CR 0 in every changed file. TABs only in `lk_floor.tsv`, whose format is TAB-separated.

## For the next lab round

- lk-leaper: a `.los` nelze means the Leaper's step-out came north of the blocker (y > -1719.5). A red T19 with `.los` green
  needs the leap's own direction: look for a 57060 retry, or the Leaper moving after +13.5 s.
- lk-trash-grellkin: check that Second shows `hp- 61197 0/20908 ... [0xf13000ef0d274821]` right after kd. If `.die` answers with an
  error, CHN2 stays alive. Only the two CHN2 forbids then guard the run. A green is still a true T8, because CHN2 cast nothing,
  but it is not the planned setup.
- Not a must-fix (both carried over from round 3):
  - T8's `aura+ 61197 13874` names no guid. Adding `x1 [0xf13000ef0d2747fb]` would tie it to the measured Channeler.
  - M7's `hit on` turns a resisted Concussion into a red.
