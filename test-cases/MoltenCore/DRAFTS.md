# Molten Core: what is a card without the lab’s lab aid, what waits, what is E/U (trt, 2026-12-04)

Built (no aid, `mc_cards.py`, 11 cards): the eight boss timer cards, `mc-geddon-armageddon`, `mc-golemagg-enrage` (now with Earthquake GO-M4), `mc-geddon-inferno` (BG-M3: root 17507 and tick casts 19698; the nine tick amounts are custom damage values the wire does not carry: U), and Mangle GO-M8 inside `mc-golemagg-timers`.

## The previously unread rows
| row | verdict | reason |
|---|---|---|
| GO-M4 Earthquake | card, built | follow clause of the enrage gate card: none before the gate, 19798 within 10 s after it |
| BG-M3 Inferno | card, built (root + tick casts); tick amounts U | amounts are not on the wire |
| GO-M8 Mangle | card, built (in the Golemagg timers card, from any rager) | Thrash 3391 (10 % a second) is a proc: U, needs a long sample |
| GO-M5 reset respawns the ragers | card without aid is possible but is an evade card (leave his room, count the ragers by wire `create`) | now mc-golemagg-reset (old `b320g` deleted 2026-12-08) |
| GO-M6 rager refuses to die | needs a Lua read of its health after a lethal hit, which no clause judges; the emote text id (409101) is a chat line: a card can read the chat line | now mc-golemagg-rager-heal (old `a27w1` deleted 2026-12-08); it reads the emote line is on the chat log |
| GO-M7 ragers die with Golemagg | card possible: kill Golemagg by GM hits, read the two rager death lines | built: mc-golemagg-ragers-die (green w1+w2) |

## Majordomo Executus (slot 8), drafts only
Needs the lab’s aid (`.lab instance done 0..6` writes the seven rune slots DONE and douses the runes; without it each card plays seven rune uses and the eight boss kills' states).
| card (draft) | rows | start | windows |
|---|---|---|---|
| mc-majordomo-timers | MJ-M5..M8 | `done 0..7`, then the rune route or `.lab instance domo` (the extra verb asked in the spec) | Magic Reflection 20619 or Damage Shield 21075 every 30 s (first 30 s), Blast Wave 20229 every 10 s, Teleport 20618 the victim, Aegis 20620 below 50 % (`.modify hp`) |
| mc-majordomo-adds | MJ-M3, M4, M9..M12 | same | 8 adds at spawn (4 elite 11664, 4 healer 11663), kill them one by one: damage ramp (M9), four left: immunities off (M10), one left: yell (M11), none left: friendly, slot 8 DONE, cache (M12, M13) |
| mc-majordomo-gossip | MJ-M14..M16 | after the adds | gossip 3 pages, "Very well": the 70-tick summoning (M15); this is the Ragnaros entry |
E/U: MJ-U1 (second teleport target) needs two players: U. MJ-E1 (lair walk vs 28 s summon): E, compared by the end position and Ragnaros's arrival, not the route. MJ-E2, MJ-E3: E, no card.

## Ragnaros (slot 9), drafts only
Start: `.lab instance done 0..7` plus the Majordomo route; with `.lab instance done 8` + Ragnaros entry (230 planned ~80 s) the card starts at Ragnaros directly.
| card (draft) | rows | notes |
|---|---|---|
| mc-ragnaros-entry | RA-M1, RA-M2 | 19773 hit on Domo: 7 s to roar + yell, 3 s more to attackable |
| mc-ragnaros-timers | RA-M3..M6 | Melt Weapon 21387 + Elemental Fire 20563 at aggro; Magma Blast 20565 only with nobody in melee (One in reach: forbid, then step away: needs a second hold); Wrath 20566 (25..30 s); Might 21154 on a mana player (One must have mana; GM is excluded: RA-M6 says non-GM, so a bot with mana, U for a solo card) |
| mc-ragnaros-submerge | RA-U1, RA-U2, RA-M8, RA-M7 | scaled-constant rows: submerge at 180 s, emerge 90 s, Sons of Flame 12143; scale the constants in the lab overlay, prove the scaled value live, restore and prove (skill scaled-constant-testing); early emerge (RA-M8) needs the sons banished or dead |
E/U: RA-E1 (stealth aura 21107 / NPC 21000): E, read the aura. RA-E2, RA-E3: rows-only E. RA-E4: cpp E. RA-M9 kill yell: card at the end of the long fight, `.damage` to death.
