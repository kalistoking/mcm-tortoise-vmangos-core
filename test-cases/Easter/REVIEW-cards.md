# Easter card review (tc/easter-cards on tc/cards-new-way 2f4081e1b), 2026-11-22

Scope: the four cards built by `test-cases/Easter/eg_cards.py` (eg-open, eg-refund, eg-bags, eg-death, Alliance, One), checked against
SHEET.md (2.1, 5, 5.1, 7, DECISIONS 1 and 2), mod-event-easter and the core at fork/1181dev (Player.cpp's hardcore refund, ShopMgr,
WorldSession's TW_SHOP handler, the `.shop`/`.balance` commands), benilla's SendAddonMessage, and the gaps checklist.
One line per finding: card -- what -- why -- fix or "no change".

- all -- choice 1, no Mode step -- no trace a card can judge tells the modes apart: the loader line is boot-only, before the run's console file; `.trace state` counts a built-in module as loaded whatever its Enable; Gizbert's aiinfo is EventAI on both; "Try again!" is a SysMessage on both -- header note kept and now states each reason; the world (i1/i3) plus the lab’s W1 read is the proof.
- all -- choice 3, the "Ledger (C1)" steps -- a premise that never lands makes its step "cannot be judged", and the card is then never green (Q1 needs every step passed); eg-death's two T clauses were plain expects and would be red -- generator flag `C1 = False`: no `.shop ledger` is sent and no Ledger step is emitted; setting it True brings them back.
- all -- choice 4, C1's reply form -- it was stated as if fixed -- marked "ASSUMPTION, not a core fact" in the card header and in the recorder's comment; the two patterns change with the filed form before C1 is set.
- eg-death -- choice 5, TW_SHOP via SendAddonMessage(..., "GUILD") -- the core handles it inside `HandleTurtleAddonMessages` for CHAT_MSG_GUILD with LANG_ADDON before any guild check (no guild needed, AddonChannel defaults on); benilla sends GUILD without a client guild check; the reply comes back as CHAT_MSG_ADDON "TW_SHOP" "BuyResult:..." -- no change.
- eg-death -- choice 2, the ledger bridge -- with C1 off the total could not be predicted; R refunded records zero out the first rows and nothing a player or GM can read shows R -- documented 230 pre-step `lab-overlay/eg_death_ledger_reset.sql` (world stopped, One's `character_egg_loot` deleted, world started), so N = 1, R = 0 and T = egpred(1, 0) = 40 + price (340); alone on its world for that restart only.
- eg-death -- the total from `.shop log` rows plus the refund-line count without C1 -- possible only when the start ledger is known (empty by the pre-step, or by construction); not from the rows alone -- answered in the header; the Death step now prints the line's N split into zeros/forties/fulls (not judged), which names a skipped pre-step.
- eg-death -- Death step had `.gm off` but no `.gm visible on` -- an invisible GM draws no aggro, so the killer might never attack (the old card set visible) -- `.gm visible on` added before `.god off`.
- eg-death -- no Restore; header said "the killer despawns with the slot" -- `.npc summon` makes a TEMPSUMMON_DEAD_DESPAWN summon: the hostile elite stays at the shared spot -- Restore step added (TargetByName, `.npc delete`), header corrected.
- eg-open, eg-refund, eg-bags -- not-with lines -- eg-death's killer stands at the same spot while these play with `.gm off`, and an open on the same slot between the pre-step and eg-death spoils its prediction -- NOT WITH lines added on all four.
- eg-refund -- "events=1" after the pick -- the 1.12 client can fire GOSSIP_CLOSED more than once for one close -- the clause reads `ev=true` (one or more); the count is still printed; the quote said "within 2 s" for a 3 s read, now 3 s.
- eg-bags -- full bags with a pool item already held -- a roll onto an existing stack of the same item succeeds with no free slot, so the no-space path would not be reached -- Setup premise now also needs `pool=0` (no pool item in the bags).
- all -- `.shop log` row pattern -- the row is "<date> | (ID n) | <name> (GUID:g) spent ..." (Commands.cpp); a chat that doubles the pipe would miss every row -- pattern takes `|+`.
- all -- `.balance` and "Account ... now has" and "Current tokens on accouns" patterns -- match Commands.cpp's formats, including the core's "accouns" typo -- no change.
- all -- free slots read by `egfree()` (a nil link per slot), not GetContainerNumFreeSlots -- that call is not in the 1.12 API -- no change.
- all -- egg use, gossip reads, bag diff -- UseContainerItem on the 92010 slot, GetGossipOptions pairs, the 56-id pool snapshot match the module (`ees:104-112`, the 56 ids) and the 1.12 API -- no change.
- eg-open, eg-refund, eg-death -- "You receive item:" within 3 s of the use -- the module's AddItem sends SendNewItem(received) -> "You receive item: X."; the shop's own purchase line is "You create:" and falls before the mark -- no change.
- eg-bags -- "You don't have any space in your bags." and "Try again!" once each -- AddItem's failure line, then the module's fail text (rows: the same text as a SysMessage) -- no change.
- eg-death -- windows: Death waits up to 60 s for the death, the refund line comes in the same KillPlayer call; Death, After and Restore end well before the 300 s kick -- no change.
- eg-death -- the lab `shop_items` overlay -- its columns match `sql/base/tw_world_shop_items.sql` and ObjectMgr::LoadShop's SELECT; price 300, category 1, region 0; read by a restart or `.reload shop` -- no change (a 230 pre-step once per lab world).
- all -- lead faction line, alone lines -- "Lead faction: One" present; no card claims "alone" except eg-death for the named restart (the in-memory ledger) -- no change.
- all -- restore leaves the slot clean -- eg-open: the slot reset (the ledger record stays, as live); eg-refund: Gizbert deleted; eg-bags: exactly the poles added removed; eg-death: the killer deleted, the slot reset restores mortality and the character, the gravestone stays until a restart (harmless) -- fixed for eg-death, otherwise no change.

Waits for C1: eg-open's record read (O6), eg-refund's refunded-record read, eg-bags' no-new-record read, and eg-death's direct read of N and R
that replaces the pre-step. Lint 0 errors; `play --dry` ok for all four (eg-open 2 steps, eg-refund 7, eg-bags 3, eg-death 6).

## Round 2 (first runs: eg-open, eg-refund, eg-bags green on i1 and i3; eg-death red on i1, i1-20261123-004520)

- eg-death After: card fault. A dead client sends no SAY. The `.shop log` at 23:49:07 and the `.balance` at 23:49:10 never reached the server: no reply follows either in trt.log, and the until timed out. So `bal` compared the Setup's stale 640 with the right want 380 (40 after the two buys, +340 refunded). `unrefunded=0` passed only because the log list was empty.
- Fix: the After step first whispers `.gm on` and `.revive` to One himself (as the Lord Kazzak cards do), waits until he lives, then puts god mode on. New premises: alive after the revive, the `.shop log` reply, the `.balance` reply. A missing reply now reads as cannot judge, not as a pass.
- Restore: One leaves hardcore again (`.toggleinferno`, toggled once more if its reply says ON). Before this fix, the corpse's `.npc delete` also never went out.

## Round 3 (eg-death After, runs i1-20261123-010128 and i3-20261123-010127)

- Both worlds stopped at the premise "One lives again": the whispered `.gm on` and `.revive` reached the server, but `Player::ResurrectPlayer` returns at once for a hardcore player (`if (IsHardcore() && !forceHc) return;`). The death set HARDCORE_MODE_STATUS_DEAD (Player.cpp, `KillPlayer`'s hardcore branch), which also logs the player out after 120 s.
- Fix: the After step first whispers `.toggleinferno` twice. The first toggle sets HC60 from DEAD; the second leaves HC60, and at level 60 that is IMMORTAL (Commands.cpp, `HandleToggleInfernoModeCommand`), which is not hardcore. The revive then works and the logout timer is skipped. A new premise reads the last reply, "Inferno mode is now OFF", before the revive.
- The Restore's toggle pair is unchanged: from IMMORTAL it goes ON, then OFF again, so One ends IMMORTAL, as after every earlier run of this card.
