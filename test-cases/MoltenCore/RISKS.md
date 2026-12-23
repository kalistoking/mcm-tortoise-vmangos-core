# Molten Core, hardest to test (DRAFT)

Ordered by how badly a card can lie or stall. C++ paths are under `modules/mod-molten-core/src/` (core-1181-ro). Rows = `sql/d6/molten_core_as_rows.sql` at fork/1181dev 2ebbb3733.

## R1. `.lab instance done` for map 409 is not installed yet (230 is building it)
`.lab instance done N` lives only on feat/lab-instance-done (1918330e9). The C++ side is implemented only in mod-blackwing-lair (`instance_blackwing_lair.cpp`); the rows side needs an `instance_hook_script` event-5 row for (map, slot), which exists only in the BWL w1 overlay. MC answers "This instance does not offer .lab instance done for type N." Every later boss setup (Majordomo, Ragnaros) must go through `.die` on seven bosses with GM on, then the `use` verb on seven rune GO guids (a27p1 header). A card that kills bosses with `.die` must prove the slot write happened (the death event writes slot N = 3: rows:L187, L193, ...).

## R2. Majordomo summon chain and lost state
- Each rune is doused only if its boss is DONE (`molten_core_runes.cpp:16-24` and the six copies). Using a rune early returns `true` silently.
- Domo is summoned only when all 7 RuneActive are DONE, TypeDomoSpawn != DONE and Ragnaros != DONE (`molten_core_runes.cpp:94-107`).
- TypeDomoSpawn is not in the save string (`instance_molten_core.cpp:373-384`): after a restart, the next rune use summons a second Domo.
- Load line `SetData((TypeRuneActive0 + 16), i)` (`instance_molten_core.cpp:558-559`) is dead code and harmless: Load assigns `RuneActive` directly (:538, :544-548); VMaNGOS has the same line (REVIEW 2026-12-04). IN_PROGRESS loads as NOT_STARTED (`:551-553`).
- `Update` re-douses runes via GOUseGuidList with no null check on `Rune` (`instance_molten_core.cpp:438-517`, around :454): a crash risk if a rune GO is missing.
- A respawned Majordomo or Ragnaros is marked DONE and removed (`instance_molten_core.cpp:173-180`). A failed Ragnaros pull cannot be repeated in the same instance; each attempt costs a new instance and the whole R1/R2 chain.

## R3. Ragnaros entry takes ~80 s of scripted time before he can be hit
Gossip (`boss_majordomo_executus.cpp:435-473`) starts DomoEvent, ticked only when more than 1000 ms passed (`:365-377`), 70 steps (`:286-334`), then 19773 on Domo starts a 7 s timer (`boss_ragnaros.cpp:201-206`) and 3 s more before flags go to 0 (`:296-322`). UpdateAI returns while SPAWNING or IMMUNE_TO_NPC (`:324-328`). A card that attacks early sees nothing and reads a false "no spell". Rows reproduce it with a 7 s timer on 19773 (rows:L334) plus a rows-only engagement path (rows:L335).

## R4. Ragnaros timers beyond a minute, and target filters
- Submerge at 180 s (`boss_ragnaros.cpp:152-181` reset, `:445-470`), P2 90 s (`:344-390`); emerge is at 4.5 min in the fight. Needs scaled-constant testing or long runs.
- Magma Blast fires only when nobody is in melee (`CheckForMelee`, `:564-646`); a GM standing in melee suppresses it, a GM out of melee gets it only if not GM (`SELECT_FLAG_PLAYER_NOT_GM`, `:540`), else a pet (`:543`). On failure the timer stays expired and logs (`:521-561`).
- Might of Ragnaros needs an alive mana player that is not a GM (`:496`); with only GM players the timer stays expired forever. A one-GM card cannot see it.
- Early emerge depends on UNIT_STAT_ISOLATED (banish) on every living son within 150 yd (`:368-390`).

## R5. Garr explode at 6 minutes
First firing at 360000 ms (`boss_garr.cpp:155-162`, rows:L228). The emote fires even with no valid firesworn; the cast needs one not stunned or banished (`:115-132`). Rows D14 lets it pick a banished one. Needs a scaled constant or a 6+ min fight.

## R6. Lucifron Shadow Shock is lost after one refusal
Rescheduled only on CAST_OK (`boss_lucifron.cpp:92-98`). A silence, LOS break or range miss ends it for the pull in w2; w1 keeps it (D10, rows:L190). A card counting Shadow Shocks over a minute will diverge between the worlds by design.

## R7. Sulfuron Inspire stalls the update
On a friend's refusal the code `return`s out of UpdateAI (`boss_sulfuron_harbinger.cpp:95-115`), so Demoralizing Shout, Knockdown, Flame Spear, Dark Strike and melee all skip that tick and retry next tick. With an untargetable friend (priests not in LOS) this repeats every update. Rows (B65) cast on himself first (rows:L222-224).

## R8. Core Rager cannot die while Golemagg lives; Core Hounds rise
- Core Rager heals full on a lethal hit or under 50 % while Golemagg is alive (`boss_golemagg.cpp:177-208`); dies only when Golemagg is dead (`:212-217`). Golemagg's Reset kills and respawns them (`:75-85`).
- Core Hound fake-dies and rises after 10 s if any Core Hound within 100 yd is in combat with HP > 0 (`molten_core.cpp:253-379`). A `.die` on one hound proves nothing; the pack must be killed within the window. Rows D17 changed the rise rule.

## R9. Majordomo second teleport needs a second attacker
Teleport timer 1 targets random attacker position 1 (`boss_majordomo_executus.cpp:414-429`); a one-player card never sees it (rows:L307). Add ramp on deaths (`:145-165`) needs eight add deaths counted in order; the rows encode each step as its own event (rows:L308-323).

## R10. Rows-only and C++-only mechanisms that look alike
- Twin golems: their spells are DB creature_spells (`boss_twin_golems.cpp:80-81`), not C++; module on/off changes only the link and health share.
- Thane Rune of Power refresh `Delay(-2000)` (`boss_thane.cpp:104`) lengthens the rune by 2 s (`src/game/Objects/DynamicObject.cpp:248-250`, `m_aliveDuration -= delaytime`), as the rows say (rows:L364). A card must read the dynobject duration, not the aura, and the refresh repeats every 2 s, so the rune effectively never expires while he fights.
