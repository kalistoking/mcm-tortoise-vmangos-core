# Winterspring, round 2: the reds and their causes

Round 2 ran every card once per mode on 2026-11-14 (cards 87d8e490a): C++ on w2, rows on w1. ws-rivern and ws-mauari were green and are not listed. The Setups with the double hop passed on every card.

## ws-lorax

**C++ (w2-20261114-221751) and rows (w1-20261114-223853): Before could not be judged; Tale and Done red; Turn-in could not be judged.**

- **Cause:** Lorax does not offer 5126 to One, so the accept never happens. The click's read in Before shows no quest at all:
  - `if dlg=gossip opts=0 act=0 avail=0 ... gt=Test not my patience, mortal.`, then `if accept none`.

  quest_template 5126 (`20260507165648_world.sql:3368`) has RequiredSkill 164 and RequiredSkillValue 285: only a smith of Blacksmithing 285 is offered it. One has no Blacksmithing. Tale, Done and Turn-in follow from the missing accept. The greeting is the broadcast text "Test not my patience, mortal." (recorded, not judged).
- **Class:** card. The SHEET missed the skill requirement. The red is the same on both modes.
- **Fix:**
  - The Setup now does `.learn 2018` and `.setskill 164 285 300` (FALLBACK, as Ironforge does for its smith), with the set line "current maximum set to" as a premise.
  - Clean does `.unlearn 2018` and reads `.setskill 164 1 1`, expecting the error line "before using this command" (a cleanup premise, not a verdict).
  - The SHEET's 5126 rows (base data, the table, the race/requirement table, the per-card plan) now name the skill.

## ws-artorius

**C++ (w2-20261114-222544): the run stopped at Without (exit 3); Without could not be judged and no later step started.**

- **Cause:** the click came before the player reached Artorius. The card's follow waits for `CheckInteractDistance('target', 3)`, which is 9.9 yd, and then for 1.5 s. A click needs 5.56 yd.
  - `21:26:41.30 teleport: snapped ... acked` (the hop), then `21:26:42.71 by-name: "Artorius" ... 3.2 yd`;
  - `21:26:43.73 follow: running at 5.8 yd`, so the 9.9 yd check passed at once;
  - `21:26:45.26 click on 0xf1300038c300a53d -> OutOfRange`, then `aborted -- out of range: .go creature 42301 first (step Without, line 180)`;
  - `21:26:45.91 follow: arrived at 3.0 yd`, too late.

  Round 1's fix (the follow) did not reach the cause: the client has no distance check finer than 9.9 yd, and the follow takes about 2 s to close. On rows (w1) the same steps passed by luck.
- **Class:** card.
- **Fix:** Without and Hello now do the hop with GM already off and click 0.8 s after it (`hop_click`). After 1.4 s he was only 3.2 yd away, and he walks about 2.7 yd/s. The follow helper is gone.

**Rows (w1-20261114-224700): Cleaner, Leave and Clean red.**

- **Cleaner, AR8 `attack start by 14503 on player`: red.**
  - **Cause:** the Cleaner fought the player, but the client never logs his attack start:
    - `22:48:56.069 seen 14503 ... auras: none`, then `target 14503 -> player`;
    - `22:48:58.117 melee by 14503 on player 4134 state 1`.

    The Cleaner is summoned already fighting (`ws:252-279`: AttackStart in the summon). His SMSG_ATTACKSTART reaches the client before his create packet, so the wire log has no unit to name. This holds on C++ as well.
  - **Class:** card.
  - **Fix:** the clause now expects `melee by 14503 on player`, with `attack start by 14503 on player` as the alternative. The SHEET's AR8 row says the same.
- **Cleaner, AR17 "You dare interfere": red. Leave, AR17 `gone 14503`: red.**
  - **Cause:** `npc_the_cleaner` (mod-miscellaneous, `misc:1287-1353`) is not active on w1:
    - The Cleaner came with `auras: none`, so there was no immunity 29230 from his Reset.
    - He said nothing.
    - After `.gm on` he evaded home and stayed: `22:49:04.624 attack stop by 14503`, `move 14503 fly to 7907.7 -4449.7`, and no `gone 14503`.
  - **Class:** rows / world (SHEET D14). The rows world runs without the module that scripts the Cleaner. The C++ world has not yet reached this step.
  - **Fix:** not a card fix. The cheapest fix is either of these:
    - load mod-miscellaneous on the rows worlds;
    - or ship rows for 14503: an EventAI that casts 29230 on himself at spawn, says -1289010 on aggro, and despawns on evade and when his threat list has been empty for 3 s.

    The clauses stay as they are. The SHEET's D14 row now holds this evidence.
- **Clean, AR16 (name and `Entry: 14531.`): red.**
  - **Cause:** `.respawn` was said with nothing selected, at the fight's place, and did nothing.
    - The hop that followed landed on his spawn. There `.npc info` read `Entry: 14535`, health 0, SpawnTime remaining 14m34s, at 7909.7, -4598.7.
    - The Doombringer's despawn leaves him dead at his spawn. With nothing selected, `.respawn` visits only the grid around the player (`Commands.cpp:4979`), about 150 yd away.
  - **Class:** card. It is the same on both modes.
  - **Fix:** Clean now runs in this order:
    1. `.gm on`;
    2. a Cleaner still standing is killed (`.die`, only when "The Cleaner" is picked alive: without his script he stays 20 min);
    3. the hop to 42301 (his spawn);
    4. Artorius is picked by name (dead);
    5. `.respawn`, a 3 s wait, then he is picked again and the reads follow.

    The SHEET's per-card Clean and lab point 6 say so.

## ws-yeti

**C++ (w2-20261114-222329) and rows (w1-20261114-224433): Chase red; the other four steps green.**

- **Cause:** Legacki's 17163 hits Witch Doctor Mau'ari, not the yeti: `spell 17163 by 10978 hit on 10307`, and no `gone 10980`. The yeti stood about 4.5 yd from Legacki.
  - 17163's B target is the area at the source (`TARGET_ENUM_UNITS_SCRIPT_AOE_AT_SRC_LOC`). With no `spell_script_target` row the core fills it with the caster's friends (`Spell.cpp:2523-2560`); Mau'ari shares Legacki's faction 855.
  - With a row naming 10980, the fill takes every unit of that entry. It visits grid and world objects alike (`Cell::VisitAllObjects`), so the guardian yeti is found.
  - **Why it is red on C++ too:** the row is world base data, not module data. w2 has no row either, so `npc_umi_yetiAI::SpellHit` is never reached.
- **Class:** world (base data), equal on both modes.
- **Fix:** not a card fix. Apply the delta 20261115060000 (`spell_script_target` 17163, 1, 10980) on every world, w2 included, then restart the world server (the table is read at boot). The clause stays: it proves UY3.

## Ready for round 3

- ws-lorax and ws-artorius are regenerated and ready on both modes.
- ws-yeti is unchanged. Its Chase stays red until 20261115060000 is applied and the server restarted on w2 and w1.
- **Expected reds on rows:** ws-artorius AR17 (the say in Cleaner, and Leave) on w1, until the Cleaner is scripted there (D14).
- **Order:**
  - run ws-artorius last on its world, and never alongside another Winterspring card: the others prove the world on Artorius as the Amiable;
  - its Clean now kills a leftover Cleaner and respawns Artorius, so the world is clean after it;
  - ws-lorax leaves no skill behind (Clean unlearns 2018).
