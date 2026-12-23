# Review: the round-2 card fixes (5e03d9434..cb6ea5bd5)

Verdict: **GO.** The three LK fixes answer the causes in the round-2 diagnosis (lk-moroes M5, lk-leaper Ranged, lk-trash-grellkin T8)
and weaken no check. The uk-council-rook-dead fix had one timing fault, fixed in cb6ea5bd5; its section is in
`test-cases/Upper-Karazhan-Halls/REVIEW-fix4.md`. Only the four touched cards changed. The other lk- and uk- cards differ only by
the release line (83d0c30ca).

## Findings

1. **lk-moroes M5 and lk-leaper Ranged: GO.** The cause was that a bot added again by `.bot add` is a fresh, mortal player, so the pack
   killed Two before the Dust or the leap (w1-20261130-012704: `hp- player-54 0/2769`; leaper: `hp- player-84`, `player-94`).
   - `join_acts()` (`lk_cards.py:496-526`) now selects each bot by name after the near-wait and sends `.god on` only when the target is
     that bot (`lk_cards.py:513-519`). The near-wait comes first, because `TargetByName` needs the bot in view.
   - Premise `god_premise()` (`lk_cards.py:486-488`): `Mode GOD : [ON]` in chat within 2 s of `gd_<bot>`. The text is the one the uk-
     cards and the runner's Parta step already read. A bot that is not god gives nelze, not a red.
   - The only callers are `card_moroes` (`lk_cards.py:1228`) and `card_leaper` (`lk_cards.py:1496`), both with Two, and both cards list
     the premise (`lk_cards.py:1207`, `lk_cards.py:1490`). No other card calls `join_acts`.
   - No clause in either card reads Two's health or death. Moroes reads the attack start and the Dust and Garrote starts. The Leaper
     reads `tt=two far=yes` and the leap start. So god changes no judged value; it only keeps the second target alive.
   - The god lines come before `nr`, so the windows that start at `nr` shift by about 2 s per bot. All of them are relative to `nr`
     or later marks. Moroes's challenge and the Leaper's hop both come after the join.
2. **lk-trash-grellkin Shield T8: GO.** The cause was that the Channeler (5800 mana) had spent his mana in the earlier steps, so no
   Grellfire could come in the Shield step.
   - After `push_to(..., mk="p2a")` the card sends `.modify mana 5800 5800` and marks `mm`; the Grellfire wait starts at `mm`
     (`lk_cards.py:1361-1365`).
   - Premise (`lk_cards.py:1367-1368`): `to 5800/5800` in chat within 3 s of `p2a`. The server's reply is
     `HandleModifyManaCommand` (`Commands.cpp:7518-7558`, in the core worktree), `PSendSysMessage(LANG_YOU_CHANGE_MANA, ...)`, which is
     mangos_string 120, `You changed MANA of %s to %i/%i.` For a creature the name is `<creature>`. The premise matches the real
     text.
   - The mana is a premise only: the step still judges the module's own Grellfire, the shield, and the forbid between `gf` and `p2`.
     Those are unchanged.
   - A weaker point, not a must-fix: the premise does not prove that the selected unit was the Channeler. `push_to`'s `.damage` loop
     has him selected at `p2a`, and the later premise `(-3000) [<Channeler>]` ties the crossing hits to him. A `.modify mana` on another
     unit would leave him dry, so no Grellfire would come, and the Grellfire wait would miss (nelze), never a false green.
3. **uk-council-rook-dead: GO after cb6ea5bd5.** See `test-cases/Upper-Karazhan-Halls/REVIEW-fix4.md`, section "Round 2".

## Checks (on cb6ea5bd5)

- `lk_cards.py --check`: up to date, 21 cards. `uk_cards.py --check`: up to date, 27 cards.
- `dist\trt-0.2.1-67782d8b8-b78eea3e72\trt.exe play <card> --dry`: rc 0 on all 48 (21 lk-, 27 uk-).
- `trt lint-cards`:
  - Upper-Karazhan-Halls: rc 0, clean.
  - Lower-Karazhan-Halls: all 21 lk- cards clean. The 10 errors and 4 warnings are the old a14* cards only, the same as before
    this round.
- The diff from 5e03d9434: 0 CR, 0 added TAB.

## For the lab

- lk-moroes and lk-leaper: `Mode GOD : [ON]` once per bot after `gd_Two`. If it is missing, check that `TargetByName` found Two
  (`god pick Two` in lua.log). A red with god on is the module.
- lk-trash-grellkin: `You changed MANA of <creature> to 5800/5800.` in chat after `p2a`, then a Grellfire after `mm`.
