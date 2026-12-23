# Review: the round-5 card fixes (225be5d05..06f9cf202, the wipe's `.die`)

Verdict: **GO after one must-fix (51989c82a).** The guarded `.die` closes the race for all four wipe cards. The boss-death premise
was too short in two cards and now runs to each card's last evade read. No claim was loosened. The other 17 lk- cards are untouched.

## The cause, read again

The red run is w2-20261130-064402 lk-blackwald-wipe. The selection did not move because of the melee hold. It moved because of the
client's own death and the self-defence acquire:

- `wire.log:3334-3336` at 06:46:24.448 holds the killing swing `melee by 61222 on player 2880` and `hp- player 0/2459`, in one packet.
- `trt.log:3645` 2 ms later shows the ring on 0xf13000ef267a1669.
- In benilla 4fe2e2d05, One's own death clears his selection (`target/died.rs:147`, `0x5e9a45`).
- The same packet's ATTACKERSTATEUPDATE acquire then selects the attacker, because the selection is now empty (`target/scan.rs:1204-1205`,
  `:1417-1420`).
- The hold only follows the selection. At `trt.log:3641` it says `no target ... idle` on the self selection, and `timeline.rs:2558-2561`
  never selects.
- The runner's `say .die` then waited 181 ms for that new selection (`trt.log:3648`) and sent the `.die` onto the boss
  (`wire.log:3351`, `hp- 61222 0/282970`).

The fix holds anyway, because the guard tests `UnitIsDead('player')`. The docstring of `die_acts` claimed the hold was the cause; it
now names the acquire (`lk_cards.py:701-706`).

## Findings

1. **The guarded `.die` cannot kill the boss or anyone but One: GO.** The guard is at `lk_cards.py:708-709`, and appears in the card
   files at araxxna-eggs `card.toml:185`, blackwald-wipe `:140`, champion-wipe `:152` and moroes-end `:155`.
   - The face and follow: no `face`, `until … face` or follow runs between `stop_melee()` and the guard (`lk_cards.py:706-708`). The
     hold never selects (see above).
   - The auto-target: both packet acquires need an empty selection (`scan.rs:1417`, and the caster's at `:1422-1427`). The selection
     is One from SELF (`lk_cards.py:291`) until his death. His death is the only thing that empties it, and that death makes
     `UnitIsDead('player')` true before the acquire runs, in the same packet end (`died.rs`). So a client selection of the boss
     always comes with One dead, and the guard sends nothing.
   - The server's lag: the server uses the last `CMSG_SET_SELECTION` it handled.
     - SELF's selection went out about 1.3 s before the guard. The `.god off` say waits for it (`timeline.rs:3709-3750`, the B238/B255
       hold), and its reply comes back before `wp`.
     - A later selection change needs a client selection of the boss, which needs One dead, and then nothing is said.
     - If the server killed One before the `.die` arrives, the `.die` runs on a dead self: `Commands.cpp:2884` does nothing to a dead
       target.
   - `UnitIsUnit('target','player')` reads the client selection, `bindings.rs:413-416`. By the argument above, it equals the server's
     selection whenever it says One.
   - The bots are never selected in these steps.
2. **Both paths judge the same: GO, no change.** These are the real timings, measured from `gd`:
   - One's melee death comes first in most runs:
     - +0.237 (w1-20261130-055012 blackwald);
     - +0.669 (the red run);
     - +0.737 (w2-20261130-064218 moroes);
     - +0.849 (w1-20261130-054640 moroes).
     - `wp` is +0.757..+0.783. One holds at 1 hp under god mode (`hp- player 0/… (-1)`), so the boss's first swing after `.god off`
       kills him.
   - The evade destroys come about 2.0 s after the death: 1.98 s (w1-055012 `wire.log`, 05:52:35.639 → 37.619) and 2.03 s (the red run).
   - Across ten green runs the `gone` lines lie at gd+2.11..2.87 (araxxna-eggs 2.16..2.75, blackwald-wipe 2.11..2.87, `verdict.json`).
   - The earliest possible death is just after `.god off` lands (gd+~0.05), so the earliest `gone` is about gd+2.05, which is wp+1.27 or
     later. The `after = "wp", within = 10` windows (araxxna-eggs `card.toml:197-198`, blackwald-wipe `:154`) cannot miss it.
   - D19 (`ew` = wp+11), champion's `rb` (gd+23.4) and Moroes' `ca`/`ew`/`g2` (gd+23.3..29) are far past either death.
   - Not a must-fix. If a lab ever shows a `gone` before `wp`, the clean change is to anchor these windows on One's death line
     (`anchor = "hp- player 0/"`, the idiom of `lk_cards.py:894-900`).
3. **The premises.**
   - `hp- player 0/`: GO.
     - The wire writes One as `player` and a bot as `player-<low guid>` (trt `wire.rs:174`).
     - Every `hp- player…` line in tortoise-runs is `hp- player ` or `hp- player-54/64/84/94 `, so the text matches One only.
     - The 25 s window covers both deaths (≤ gd+2.1 by melee, wp+0.05 by `.die`).
   - The boss forbid with `premise = true` gives nelze, not red. Its failure is `Verdict::Failed`, `broken_premise` (`judge.rs:4149-4150`)
     takes it, and the step is nelze (`:4158-4175`). The parser allows `premise` on a `forbid` (`card.rs:5249-5254`, `:5301-5306`).
   - **The window was a must-fix.** `within = 14` did not cover the evade reads of two cards:
     - champion-wipe: `rb` at gd+23.4, read to rb+4;
     - moroes-end: `ca` at gd+23.3, `ew` at gd+24.3, `g2` at gd+28.9, read to g2+12.

     51989c82a gives `die_checks` an `upto` mark. The forbids now run to `ew+5` / `rb+4` / `ew+5` / `g2+12`, the end of each step's
     last read (`lk_cards.py:714-722`, `:815`, `:907`, `:978`, `:1293`).
     - The runner's cover holds a step to a `before` with an offset (`timeline.rs:1929-1933`). These ends are the ones the reads
       already asked for, so no step gets longer from them.
     - The 25 s One-death window adds about 3 s to the araxxna and blackwald wipe steps (gd+22 → gd+25).
   - **Loosened:** nothing. The builder only added clauses. Champion's `stop_melee()` moved into `die_acts` at the same place, and every
     claim's text, window and count is the same as at 225be5d05.
4. **Stopping the hold: GO.**
   - The boss still reaches and kills One without One's swing. moroes-end has no hold in its wipe step at all, and the boss's melee
     killed One there at +0.737 and +0.849. The evade comes from One's death and the threat list, not from One's swing.
   - No clause reads One's swing in these steps.
   - Ending the hold before SELF removes any chance of a swing refusal in the step's span, because the judge's fight rule reads the
     whole step.
   - In araxxna-eggs and moroes-end the step has no hold, so the writer drops the `stop_melee()` pair (`lk_cards.py:244-245`). Their
     TOML shows no `melee = false`, as it should.
5. **No other card uses the same race: GO.** The defect has two parts: a GM line said after One's own death, and a selection taken by
   the acquire. The other `.die` and `.damage` uses:
   - `gm_kill`/`trtkn` (`:643`, `:695-698`) has a name-and-alive guard;
   - `kill_to_death`, `push_to` and `keep_hold` (`:313`, `:441-459`) say on a living boss selection. The acquire never replaces a
     non-empty selection, and a hit on a boss already dead at the server does nothing;
   - the god pick of the bots (`:518`) and Grellkin Second (`:1386`) have a name guard;
   - Moroes M9's `.unaura` (`:1246`) has a premise forbid;
   - the Channeler cross (`:1405`) comes after the hold ended.

   None of them says a line after One dies. `a14ra` is an old flat card that no generator writes, outside the 21.

## Checks

- `lk_cards.py --check`: up to date, 21 cards.
- `play --dry` with `trt-0.2.1-b0e07d24e-b4fe2e2d05`, from `<wow>\source\tortoise-restoration-tool`: rc 0 on all 21 lk- cards.
- Lint: no lk- line. Only the a14 cards' known 10 errors and 4 warnings.
- CR 0 and TAB 0 in the generator and all 21 lk- card files.

## The next lab round must watch

- The guard's lua.log line in each wipe step:
  - `skip nil` or `skip <boss>` means the melee death came first;
  - `die` means the `.die` path.

  Both must judge the same. A `skip` with no `hp- player 0/` would be a new cause.
- No `hp- <boss> 0/` between `gd` and the last read. If one appears, the premise gives nelze, and the cause must be read before a rerun.
- A `gone` line before `wp` has never been seen (the earliest is wp+1.3). If it shows, anchor on One's death line.
