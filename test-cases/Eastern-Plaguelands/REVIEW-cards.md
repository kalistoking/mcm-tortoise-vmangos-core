# Eastern Plaguelands card review (tc/ep-review from 2682e087a), 2026-11-15

Scope: the five cards built by `test-cases/Eastern-Plaguelands/ep_cards.py`:
- ep-darrowshire-lost: Setup, Use, Early, Davil, Lost, Quiet;
- ep-darrowshire: Setup, Use, Early, Davil, Horgus, Redpath, Marduk, Corrupted, Joseph, Walk, Turn-in;
- ep-smokey: Setup, Plant;
- ep-caravan: Setup, Fight, Mule, Home, Gone, Respawn, Death, Cleanup (the build had Mule before Fight, see F7);
- ep-eris-sight: Setup, Sight.

One (Alliance) leads every card, alone. They were checked against:
- SHEET.md (the rows DS, MD, DC, ER and W, the plan 5 and 5.1, 8.2's defects, DECISIONS, the open checks);
- the module `fork/1181dev:modules/mod-zone-eastern-plaguelands/` and the core's `Commands.cpp` (`.die`, `.damage`, `.aoedamage`, `.respawn`, `.god`, `.npc info`, `.npc aiinfo`, `.quest status`), `Unit.cpp` (DealDamage, the cast push-back), `Creature.cpp` (visibility, respawn coordinates), `CreatureGroups.cpp`, `GridNotifiers.h`;
- the fork's SQL by `git show` / `git grep`: `tw_world_creature.sql`, `tw_world_creature_template.sql`, `tw_world_gameobject.sql`, `creature_movement_template` 16226 and scripts 1622601-1622653, `gossip_menu` / `npc_text` / `broadcast_text`, `spell_template` 19250 / 18987, `20260507165648_world.sql` (quest titles); the client's `FactionTemplate.dbc` and `SpellCastTimes.dbc`;
- the runner's card code (card.rs, judge.rs: the anchor windows, the `lab` mark, the step holds);
- the model generators fw / ts / dw / sg / br and their reviews, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator, and the cards were regenerated from it.

Tool checks, after the fixes:
- `ep_cards.py`, then `ep_cards.py --check`: up to date, 5 cards. The generator and the cards are LF.
- `lint-cards test-cases/Eastern-Plaguelands`: 5 cards, 5 clean, 0 errors, 0 warnings (window-owner-maybe 0; teleport-floor: 10 points checked).
- `play --dry` (dist 0.2.1-787508e4-b15a05c378): all five "ok: the card resolves and is self-contained", precondition `lab=false`.

| card | as built | after the fixes |
|---|---|---|
| ep-darrowshire-lost | **NO-GO** (F1: DS1 reads a GO as a unit) | **GO** |
| ep-darrowshire | **NO-GO** (F1; F3: two turn-in quotes call a green-either-way clause a module-fix judge; F4: item 8's expect passes on today's C++; F5: item 2 is judged only in Horgus) | **GO** (open lab checks L1-L4) |
| ep-smokey | **NO-GO** (F1: every GO clause reads `seen` / `gone`; F6: two hostiles by the mark push the cast back, window P .. P+6 on a guessed cast time) | **GO** |
| ep-caravan | **NO-GO** (F7: the mule's `.die` starts the fight before DC4's window; F8: One stays a GM in Gone and Death, so no despawn is ever on his wire; F9: DC3's `npcFlags: 1.` never comes, the road's end sets 3) | **GO** (open lab checks L5, L6) |
| ep-eris-sight | **GO** (F10: item 6's note) | **GO** |

## Findings and fixes

**F1. Game objects are `go+` / `go-` on the wire, not `seen` / `gone`.** `wire.rs` writes a unit as `seen <entry> hp ...` / `gone <entry>`, a game object as `go+ <entry> state <n> at ...` / `go- <entry>`. DS1 (`seen 177526`, both Darrowshire cards), the Smokey premise (`seen 177668`), MD2 (`seen 177672`) and MD4 (`gone 177668`) could never match. Fix: `go+ 177526 `, `go+ 177668 `, `go+ 177672 `, `go- 177668 ` (a trailing space against longer entries).

**F2. Trash (open check 6.4), decided from `tw_world_creature.sql` (map 0) and `FactionTemplate.dbc`.** The dated updates add no map-0 spawn near these spots (a grep for their coordinates found only Naxxramas rows).
- Darrowshire: the one static hostile is Ghost of the Past 10940 (guid 92845, faction 16, detection 18 yd) at (1410.6, -3680.5): 36 yd from One's walk, 21 yd from Joseph's first legs (Joseph is faction 35, no foe of it). Nothing else is hostile within 45 yd of the trigger's spot, the stand or Pamela. At Chromie a Soulless Ghoul wanders 4.6 yd off and 7 yd below her. It may strike the god-mode One at the accept, but that is a premise and not a cast. `trash = "n/a"`, with the reason.
- Smokey's mark: a Ziggurat Protector 12262 (guid 91941, elite, faction 21) stands 6.5 yd away and a Necromancer 8553 (guid 91940) 13.5 yd away. Both would aggro One at the `.gm off`, and `.god` only sets a 1 HP floor (`HandleGodCommand`). Their blows push the cast back (`Unit.cpp` DealDamage: `spell->Delayed()`, since 19250 has no interrupt flags). Fix: `trash = "clear"`, with a named `.aoedamage 20000 20` after the hop (they respawn after 345 s). The structure 12247 (unit flags 0x2000300: immune to players, not selectable) and the mark's trigger 12256 (faction 35) are no valid targets, and a premise forbid `Scourge Structure dies.` over the Setup proves it.
- Caravan: Didier walks his 53 points once after a world start (scripts 1622601 / 1622602 / 1622653) and then stands at the Argent camp (2679.8, -4019.2). Point 53 sets his home there, which is also his respawn coordinate (`Creature::GetRespawnCoord` reads `m_homePosition`). Nothing within 50 yd of it is hostile to a player (factions 1625, 794, 35). Light's Hope has none either (Georgia, faction 68, is the Horde flight master). `trash = "n/a"`, with a new premise (F8).
- Eris: the nearest hostiles stand 42.7 yd and 43.7 yd away. `trash = "n/a"`.

**F3. Item 7 at the turn-in was not a module-fix judge.** Pamela's respawn is 25 s, and the Turn-in follow waits up to 30 s after E+24. So 5721's turn-in and the 5942 offer are green on today's C++ too, and the quotes saying "red until the fix lands" were wrong. Fix: the quotes now say green either way. Item 7 is judged by the Walk step's forbid `gone 10926` (E .. E+24) alone. The 5942 title "Hidden Treasures" is confirmed in `w0507`.

**F4. Item 8: the `options=` expect passes on today's C++.** A gossip frame opens even without an `npc_text` row, because the core answers the text query with its default "Greetings $N". Fix: that expect now quotes DS19 (green either way). Item 8 is the forbid `text=Greetings` alone. The fixed page's text is unknown until a run records it (L2).

**F5. Item 2 (the stall): a second judge.** Captain Redpath waits 300-350 s for Marduk. He is a TIMED_OR_DEAD 120 s summon, and that timer runs while he is out of combat. If it strikes, step 4 finds no Redpath and the battle stalls. Fix: a forbid `gone 10937 ` after the Marduk step's start `s6` and before `M`. Marduk's blow (M+5) is outside that window. With the forbid `gone 10944` in Horgus (Davil), both forbids assume the fix that keeps a summon until its step ends it. A fix that ends the battle instead must change these clauses (the prose says so). A real stall also turns DS15 red (no 7471).

**F6. ep-smokey windows.** Spell 19250 has cast time index 14, which is 3000 ms (`SpellCastTimes.dbc`), and no interrupt flags. With the clear, nothing pushes the cast back. MD1, MD2 and MD4 now run `after = "P+2", within = 5` (P+2 .. P+7). P is a plain mark, so there is no 2 s lead. The premises now also hold after the `.gm off`:
- `go- 177668` forbidden: a GM is sent an unspawned object (`GameObject::IsVisibleForInState`), and a mark used by an earlier run waits for its respawn;
- `gone 12247` forbidden: a GM is sent a dead creature;
- `seen 12247 ` expected.

The other seven marks and structures stand 340 yd or more away. The SHEET's Away step stays unplayed: it judges nothing. Its purpose (One not in the blast) is moot with no foe left and `.god on`.

**F7. ep-caravan: Fight before Mule.** `.die` with `GM.CreditOnDie` (default 1) is `player->DealDamage`. That calls `SetInCombatWithAggressor` on the mule. The group's aggro-together (flags 79) then assists, so Didier can attack One already in the Mule step, and the Fight step's `attack start by 16226 / 16232` after `.damage 1` would find no new start. Fix: Fight (DC4) first, then the mule falls during the fight (FB-M), then Home. `m_muleDied` is set by GroupMemberJustDied in either order.

**F8. ep-caravan: no despawn reaches a GM.** `Creature::IsVisibleInGridForPlayer` returns true for a GM ("see all"), so a static creature's despawn never puts `gone` on a GM's wire. As built, One stayed a GM through Gone and Death, so DC3's `gone 16226` / `gone 16232` and DC6's `gone 16232` could never come. Fix: `.gm off` right after the 12118 line (in Home; it is the SHEET's own plan). The group does not strike him: its threat went with the evade, and neither faction 1624 nor 290 is hostile to a player. New Setup premises:
- `move 16226` forbidden: Didier is not on his road;
- `gone 16226` / `gone 16232` forbidden over the `.gm off`: an earlier run did not leave the caravan despawned.

**F9. ep-caravan: DC3's gossip.** Point 53's script 1622653 sets npc flags 3. The module's `SetFlag(UNIT_NPC_FLAGS, GOSSIP)` leaves them at 3, so the expected `npcFlags: 1.` never came, and `.npc info` cannot show the module's change at all. Fix: One follows Didier in (`trtnear`), clicks him and reads the page. Menu 7168 is `npc_text` 8438, broadcast 12116 "Terrible thing, what happened to them mules...". The expect is `them mules` on the record. On rows, Didier is present, so the click does not stop the run.

**F10. ep-eris-sight: item 6's note.** The peasant's Reset reads X/Y/Z and then overwrites them before any use, so no player sees the defect, and the peasants exist only in the Priest event. The header now says so beside item 3.

## The rest of the brief's points

- **SHEET coverage.** `expect_fail` appears only on i3 / w1. The rows lists match the SHEET (darrowshire: every step after Use; lost: Early, Davil, Lost, Quiet; smokey: Plant; caravan: the six judged steps; eris: Sight). The C++ worlds carry none. There is no `rows:` in `depends`. The open D are called open. No clause can fail on the fixed module (F3 and F4 removed the two that could pass or fail regardless of it).
- **Module fixes, by step.** Item 1: ep-darrowshire Redpath (`seen 10949` ≥ 3, s5 .. s5+14) and Marduk (`seen 10950` ≥ 3, M+4 .. M+25). Item 2: Horgus `gone 10944` forbidden, Marduk `gone 10937` forbidden (F5). Item 7: Walk `gone 10926` forbidden. Item 8: Joseph `text=Greetings` forbidden. Each is red on C++ until its fix, with no C++ `expect_fail`.
- **Items 3, 6 and 9 cannot be judged.** Item 3 needs two Priests accepting 7622 in the parked ep-eris event. Item 6 has no visible effect (F10). Item 9 cannot be forced or read:
  - The non-passive Didier exists only from a world start until his first respawn (JustRespawned sets passive) or his first plain evade home (JustReachedHome sets passive).
  - No GM reply prints the react state: `.npc aiinfo`, `Commands.cpp:10715`, has none.
  - On the card's `.damage` path an item-9 Didier fights just as a passive one does, since DamageTaken enables the whole group.
  - Seeing item 9 needs a fresh world start and a hostile in his sight on the road. That is a lab watch, not a card.
- **The window check, by hand.**
  - Every `after` / `before` mark is set in its own step: lint window-owner 0, and the new `s6` / `M`, `hg` / `hge` and `P+2` were checked.
  - Every lua read has its closing mark after a 1 s margin, added by the render.
  - Every chat forbid has a chat line inside its window: the Quiet step's `.gps`.
  - The waits on lines are `until`s with a maximum. The `wait_for`s are on GM replies, which come on both modes (`npcFlags: `, `AIName: `, `X: `).
  - The long fights (Horgus, Redpath the Corrupted) hold `{ melee = true }` with `.god on`. No step turns god off.
  - Each GM switch has at least 2 s before a read of a spawn or a despawn: Eris S .. S+4; Smokey and caravan 3 s before `su`; the caravan's Gone window opens about 80 s after the `.gm off`.
  - No escort arrival is judged by a clock: Joseph's path is read by its lines and his first move.
  - DS12's 7227 window (s5 .. s5+12) holds because s5 comes about K+4.5 .. K+5.5, after Horgus's fight read, the melee end and the 3 s wait.
- **FALLBACK safety.** `.aoedamage` hits only One's valid targets (`AnyAoETargetUnitInObjectRangeCheck` → `IsValidAttackTarget`). Davil (250), Captain Redpath and the Militia (113), the Defenders (495), the Disciples (250), Joseph, Pamela and Crokford (35) are all friendly to a player, so none is hit. Marduk (35, not selectable) is spared by the until's rule. Every wave has its FALLBACK: FB1 Horgus at 60 s, FB2 every 30 s of Redpath's fight (the Bloodletters every 35 s keep him in combat, so FB2 does not cause his 120 s time-out), FB3 the Corrupted at 70 s.
- **`mark("ai")` without `.npc aiinfo`** (Darrowshire and Smokey Setups): the runner refuses `lab` without an `ai` mark. With no lab line after it, `lab = false` is met on any build. No subject in these cards has a test knob, so the build changes no clause. Accepted.
- **The lost card before the full card.** DespawnAll takes every summon including the trigger, 5721 is removed, and the full card's `quests_absent` cleans the rest. No wait is needed beyond the lost card's own Quiet step (X+64).
- **A rows world's click on an absent unit.** Joseph is never summoned on rows, so ep-darrowshire's rows run stops at his click, after the premise read `5721 [INCOMPLETE]`. Every step from Early on is `expect_fail` there, and the runner counts a premise-failed or unrun step as cannot-judge, not as an expected fail. That stays until R1 summons him. The caravan's new click finds Didier on both modes.
- **Lessons from the lab.**
  - `.respawn` on a selected live unit does nothing, and here every `.respawn` meets a dead or despawned Didier. With RESPAWN_TOGETHER the mules come back with him.
  - Deaths are counted by "X dies.". The `.quest status` and `npcFlags: ` formats match the source.
  - TargetByName takes the nearest unit: the mule pick takes any mule, and the guard picks are guarded by name.
  - The swing starts within 9.9 yd and faces the target.
  - Each FALLBACK has a recorded count.
  - Item cooldowns and starting items: the compound and the bundle are used once.
  - The walk legs cross open slopes, at least 23 yd from the Ghost.
- **Lead faction and Setup lines.** Each card has a "Lead faction: One (Alliance)" line: no race gate, and the NPCs are neutral. Each Setup is the shortest legal way: one hop, `.god on`, the premises, the AI read.

## Open checks for the lab

- **L1:** the world's `ListenRange.Say` must be ≥ 38. The stand is 37.8 yd from Joseph's first stop and from Pamela's spawn. conf.dist says 40, the code default is 25. If it is not, `ep order=ok` is red for no module reason.
- **L2:** the text of Joseph's fixed page 10935. Record it, then decide whether the forbid `text=Greetings` stays enough.
- **L3:** the form of item 2's fix. F5's two forbids hold only for "keep the summon"; a "fail the battle" fix changes them.
- **L4:** the rows run of ep-darrowshire stops at Joseph's click (see above).
- **L5:** whether a respawned Didier walks his road again from the camp. The next run's premise `move 16226` catches it, but then the lab must wait about 20 min, or about 10 min after a world start.
- **L6:** DC4 is still open: both modes may pass.
