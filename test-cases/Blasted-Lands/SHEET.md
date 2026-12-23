# Blasted Lands (map 0, zone 4): the audit sheet

Opus 5.5, 2026-11-10 (board task BL1 step 1; BL2 = the module defect list of 8.2). Same structure as
`test-cases/Orgrimmar/SHEET.md` and `test-cases/Mulgore/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon,
by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a
rows defect unless the C++ is proven wrong, A16). Row ids (SV4, ST1 ...) are cited in the quotes of the cards to be generated;
D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-blasted-lands`: **two** registered names (`bl:130-143`), both for quest 2681 "The
Stones That Bind Us" (the Fallen Hero of the Horde's step of the Razelikh chain):
- `npc_servant` (`bl:69-128`): a `ScriptedAI` for the four Servants of Razelikh / Grol / Allistarj / Sevine (7668-7671). It fights
  in melee; a hit that would take it below 10 % is zeroed; below 15 % it stuns and roots itself with Spirit Shock 10794; hit by Fel
  Curse 12938 while it has Spirit Shock, its player victim kills it at once.
- `go_stone_of_binding` (`bl:44-67`): the use hook of the four Stones of Binding (141812, 141857-141859). The nearest alive servant
  of the stone's type within 30 yd of the stone casts Fel Curse on itself; the hook returns false, so the core's goober use follows
  (the stone despawns for 300 s).

So a player frees a servant by fighting it down to the 10-15 % band (Spirit Shock) and clicking a stone of its type nearby.

**Count:** 21 mechanic rows: M 9, E 5, U 7 (8 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`bl-` prefix,
none exist): bl-servant-freed and bl-stone-early. No old card covers the module. **Rows today** (fork/1181dev, the base world, no
dated update touches them): only the servants' EventAI ward, three events per servant: invincible at 1 % on spawn and on evade, the ward
dropped by any Fel Curse hit. Nothing casts Fel Curse at a stone and nothing casts Spirit Shock, so on a rows world **no servant can
ever die and quest 2681 cannot be completed**. There is no `sql/d6/blasted_lands_*` and nothing in `sql/wip_updates`. **A rows wip
package is needed** (R1, R2; section 8.2). **D: 9** (open 1, rows wrong 5, accepted 1, equal on both 2, module wrong 0). **Module
defects (BL2): 6 items** (low 2, trivial 2, doc 2). **Rows defects: 2** (R1 high: the stone does nothing; R2 high: the servant's
ward, shock and kill are not the C++'s).
**Character (4.1):** both cards play **One**, the level 60 Human Warrior (Alliance, alone). Quest 2681 has no race mask, the
Fallen Hero is faction 35 (friendly to all) and the servants are faction 90 (hostile to every player), so no Horde lead is needed.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-blasted-lands/` on fork/1181dev **82608a173** (the module's last code commit **bfc12d0a1**), read by
  `git show` (this worktree is tc/bl-sheet off fork tc/cards-new-way 30f7fd223; its copy of `src/blasted_lands.cpp` is the same).
  145 + 22 lines of C++, the README and the conf:
  - `bl` = `src/blasted_lands.cpp` (145):
    - header `bl:17-21` (`SD%Complete: 90`); ContentData `bl:23-26` names `npc_thadius_grimshade` (no code for it in the file) and
      `go_stone_of_binding`, but not `npc_servant`.
    - enum `bl:34-42`: `SPELL_SPIRIT_SHOCK` 10794, `SPELL_FEL_CURSE` 12938, the servants 7668 (Razelikh), 7669 (Grol), 7670
      (Allistarj), 7671 (Sevine).
    - `GOHello_go_stone_of_binding` `bl:44-67`: a switch on the stone's entry, 141812 -> 7668, 141857 -> 7669, 141858 -> 7670,
      141859 -> 7671; `pGo->FindNearestCreature(entry, 30.0f, true)`; if found, `pCreature->CastSpell(pCreature, SPELL_FEL_CURSE,
      true)` (triggered, on itself); `return false`.
    - `struct ServantAI : public ScriptedAI` `bl:69-123`: `m_freezed` set false in `Reset` (`bl:78-81`) and never set true;
      `JustRespawned` -> `Reset` (`bl:83-86`).
      - `UpdateAI` `bl:88-99`: `if (!SelectHostileTarget() || !GetVictim()) return;` then `if (HealthBelowPct(15) && !m_freezed)
        DoCastSpellIfCan(m_creature, SPELL_SPIRIT_SHOCK)`; then `DoMeleeAttackIfReady`.
      - `DamageTaken` `bl:101-110`: the same victim guard; `if (HealthBelowPctDamaged(10, uiDamage)) uiDamage = 0`.
      - `SpellHit` `bl:112-122`: the same victim guard; if the spell is Fel Curse and the servant has the Spirit Shock aura,
        `if (Player* p = GetVictim()->ToPlayer()) p->DoKillUnit(m_creature)`.
    - `GetAI_servant` `bl:125-128`; `AddSC_blasted_lands` `bl:130-143` (stone `bl:134-137` as `pGOHello`, servant `bl:139-142` as
      `GetAI`).
  - `ldr` = `src/mod_zone_blasted_lands_loader.cpp` (22): conf `mod-zone-blasted-lands.Enable`, default true (`ldr:15`). The lines
    are "[mod-zone-blasted-lands] disabled by mod-zone-blasted-lands.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-blasted-lands] Blasted Lands's scripts registered from the module" (`ldr:21`); `AddSC_blasted_lands` at `ldr:20`.
  - `conf` = `conf/mod-zone-blasted-lands.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; `readme:14-15`:
    unloaded, "the core gives the creatures their `ai_name`").
- **Core** (fork/1181dev): `CreatureAISelector.cpp:44-46` (the script's `GetAI` before `ai_name`, `:52-73`); `GameObject.cpp:1540-1581`
  (`Use`: AI `OnUse`, then the entry's `gameobject_use_generic_script` rows `:1553-1572`, then the C++ hook `:1581`); the goober
  default `GameObject.cpp:1722-1792`; `GameObject.h:364-372` (consumable -> despawn at use), `:468-482` (autoClose);
  `Unit.h:452-453` (`HealthBelowPct`, `HealthBelowPctDamaged`); `Unit.cpp:714-722` (`DoKillUnit` -> `DealDamage` directly),
  `:890-921` (`DealDamage` and the invincibility threshold); `Object.cpp:5258-5262` (AI `DamageTaken` from `DealDamageMods`),
  `:2739-2756` (`FindNearestCreature`); `CreatureAI.cpp:128-176` (`DoCastSpellIfCan`, no aura check without `CF_AURA_NOT_PRESENT`);
  `CreatureEventAI.cpp:221-233` (HP events need combat), `:1156-1171` (evade rows), `:1483-1500` (HIT_BY_SPELL);
  `ScriptCommands.cpp:2501-2518` (INVINCIBILITY 52); `Conditions.cpp:963-970` (SCRIPT_LOADED 62); GM commands in `Commands.cpp`:
  `.quest add` `:4110`, `.respawn` `:4979`, `.damage` `:2986-3040` (calls the AI's `DamageTaken`), `.gobject respawn` `:10183`,
  `.npc aiinfo` `:10715`.
- **Rows and world** (all in `sql/`, identical in this worktree and on fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole):
    - Servant of Razelikh 7668 (`w0510:7500`): level 57, 4512 hp, armor 3380, faction 90, `npc_flags` 0, scale 1.35, detection
      18, `unit_flags` 0, type 7, loot 7668, `ai_name` 'EventAI', `movement_type` 1, `flags_extra` 0, `script_name` 'npc_servant'.
    - Servant of Grol 7669 (`:7501`, 53-54, 3792-3916 hp), Servant of Allistarj 7670 (`:7502`, 54-55, 3841-3966 hp), Servant of
      Sevine 7671 (`:7503`, 55-56, 4116-4252 hp): the same `ai_name` / `script_name`.
    - Fallen Hero of the Horde 7572 (`:7485`): faction 35, `npc_flags` 3, gossip 840, `unit_flags` 768, `flags_extra` 2, no AI, no
      script. Thadius Grimshade 8022 (`:7682`): faction 55, `npc_flags` 2, `script_name` '' (the header's name finds nothing).
      Razelikh 7664 and the three lieutenants 7665-7667 (`:7496-7499`): not the module's.
  - `cev` = `base/tw_world_creature_ai_events.sql:52`, per servant (ids 766801-766803, 766901-766903, 767001-767003,
    767101-767103): `..01` SPAWNED (11) -> script `..01`; `..02` HIT_BY_SPELL (8), param1 12938, param2 -1 (any school) -> script
    `..02`; `..03` EVADE (7) -> script `..03`. `csc` = `base/tw_world_creature_ai_scripts.sql:58`: `..01` and `..03` INVINCIBILITY
    (52) datalong 1, datalong2 1 (1 %, "Set Invincible at 1% HP on Spawn"); `..02` INVINCIBILITY 0 ("Remove Invincible on Fel Curse
    Spellhit"). No HP event, no Spirit Shock.
  - `cre` = `base/tw_world_creature.sql:57`: 16 servant spawns on map 0, respawn 300 s (7668 x7, 7669 / 7670 / 7671 x3 each; the
    list in 1.2). `cre:59`: the Fallen Hero 35237 at -10632.3 -3009.37 29.27; Thadius 2687 at -11001.5 -3482.74 103.23.
    `cad` = `base/tw_world_creature_addon.sql:45`: addons for 2670, 2671 and 3102 (servants of Grol).
  - `w0508` = `database_updates/world/20260508192404_world.sql:4090`, `:4103-4105` (the base `gameobject_template.sql:72` is the
    same): the four "Stone of Binding" 141812 / 141857 / 141858 / 141859: type 10 (goober), display 2710, faction 0, flags 4
    (`GO_FLAG_INTERACT_COND`), data0 lock 99, data1 quest 2681, data2 event 0, data3 autoClose 196608 (3 s), data5 consumable 1,
    `script_name` 'go_stone_of_binding'.
  - `bgo` = `base/tw_world_gameobject.sql:56`: 16 stone spawns, respawn 300 s (1.2).
  - `spl` = `base/tw_world_spell_template.sql`: Spirit Shock 10794 (`spl:8687`): school 5, effects 6 / 6 with auras 12 (stun) and 26
    (root), target self, cast index 1, duration index 9 (a DBC value: open, 7.3). Fel Curse 12938 (`spl:10150`): effect 3 (dummy),
    target 38 (script target), cast index 15, range index 12, category 391; "Weakens the servants of Razelikh the Defiler. Must be
    within close proximity of the target to activate." `sst` = `base/tw_world_spell_script_target.sql:42`: 12938 -> 7665-7671.
  - `itm` = `database_updates/world/20260505222630_world.sql:8554`: Fel Salve 11582 (use: 12938, "Use on Grol, Sevine, and
    Allistarj to break Razelikh's Ward."), the next step's item, not the module's.
  - `w0507` = `database_updates/world/20260507165648_world.sql`: 2681 (`w0507:2619`): method 2, zone 4, min level 45, level 57,
    flags 8 (sharable), races 0, prev 2801, next 2702; `ReqCreatureOrGOId` 7668 / 7669 / 7670 / 7671 with counts 9 / 3 / 3 / 3;
    objective texts "Servants of Razelikh Freed", "Servants of Grol Freed", "Servants of Allistarj Freed", "Servants of Sevine
    Freed"; "You must remain within close proximity of the stones or the process will fail."; no start script. 2701 / 2702
    (`:2620-2621`). `w0507b` = `20260507184157_world.sql`: 7572 gives 2681 (`w0507b:8350`) and ends it (`:2186`).
  - `fac` = `base/tw_world_faction_template.sql:51`: 90 = faction 73, our 8, friendly 0, hostile 1 (hostile to every player); 35 =
    friendly to all; 55 = our 2, friendly 2, hostile 4.
  - Nothing names the stones, the servants, 10794 or 12938 in `gameobject_use_generic_script`, `gameobject_scripts`,
    `event_scripts`, `spell_scripts`, `conditions`, `sql/d6` or `sql/wip_updates`.

## 1. Inventory

### 1.1 Units, objects, spells, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 7668 | Servant of Razelikh | 57, 4512 hp, faction 90, wanders (`w0510:7500`) | 7 (`cre:57`) | `ServantAI` (`bl:69-128`) | `CreatureEventAI` (`ai_name` 'EventAI', the ward of `cev:52`) |
| 7669 | Servant of Grol | 53-54, 3792-3916 hp (`w0510:7501`) | 3 | `ServantAI` | `CreatureEventAI` |
| 7670 | Servant of Allistarj | 54-55, 3841-3966 hp (`w0510:7502`) | 3 | `ServantAI` | `CreatureEventAI` |
| 7671 | Servant of Sevine | 55-56, 4116-4252 hp (`w0510:7503`) | 3 | `ServantAI` | `CreatureEventAI` |
| 141812 / 141857 / 141858 / 141859 (GO) | Stone of Binding (Razelikh / Grol / Allistarj / Sevine) | goober, lock 99, quest 2681, consumable, 3 s close (`w0508:4090`, `:4103-4105`) | 6 / 4 / 3 / 3 (`bgo:56`) | the module's `pGOHello`, then the goober default | the goober default only |
| 7572 | Fallen Hero of the Horde | gives and ends 2681, faction 35 (`w0510:7485`) | 35237 (`cre:59`) | default | default |
| 8022 | Thadius Grimshade | named in `bl:23-26`, `script_name` '' (`w0510:7682`) | 2687 | default (no module code) | default |
| 10794 (spell) | Spirit Shock | self stun + root (`spl:8687`) | | cast by `ServantAI` | none |
| 12938 (spell) | Fel Curse | dummy on 7665-7671 (`spl:10150`, `sst:42`) | | cast by the servant at a stone click | none (only by the Fel Salve, not this step) |
| 2681 (quest) | The Stones That Bind Us | both factions, 9 / 3 / 3 / 3 freed (`w0507:2619`) | | | |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module.

### 1.2 The way in

Each stone with the servants of its type, 3D distance from the stone (`bgo:56`, `cre:57`; "wander" = the spawn's wander radius):

| Stone guid | Entry | Position | Servants of its type in reach of the hook (30 yd) |
|---|---|---|---|
| 42466 | 141858 (Allistarj) | -11612.1 -3402.23 7.48 | **2967 at 7.2** (wander 0, `movement_type` 0: stands) |
| 42467 | 141858 | -11337.3 -3417.56 11.54 | **2813 at 20.6** (wander 2) |
| 42475 | 141858 | -11471.8 -3383.37 9.27 | 3701 at 21.5 (wander 5) |
| 42477 | 141812 (Razelikh) | -11844.8 -3357.05 7.90 | 3100 at 13.9; 2898 at 33.5 |
| 42465 | 141812 | -11815.3 -3377.41 7.90 | 2898 at 22.5; 3100 at 36.5 |
| 42476 | 141812 | -11899.7 -3025.95 21.02 | 2897 at 19.6 |
| 42474 | 141812 | -11855.1 -2959.74 10.31 | 2857 at 19.5 |
| 42471 | 141812 | -11643.2 -3105.75 18.44 | 2673 at 21.5 |
| 42469 | 141812 | -11763.8 -3049.82 15.85 | 2856 at 25.3 |
| 42437 | 141812 | -11719.9 -3324.45 16.32 | 2811 at 16.5 |
| 42473 | 141857 (Grol) | -10832.5 -2700.95 7.64 | 2671 at 21.3 (stands) |
| 42472 | 141857 | -10858.8 -2630.63 7.64 | 2670 at 31.3 (**outside** 30 at its spawn) |
| 42470 | 141857 | -11547.5 -2911.63 11.24 | **none** (3102 is about 55 yd away) |
| 42468 | 141859 (Sevine) | -11491.1 -2675.31 7.24 | 2899 at 22.4 |
| 42462 | 141859 | -11453.4 -2624.39 36.40 | 2674 at 15.0 |
| 42438 | 141859 | -11313.8 -2518.58 94.41 | 2854 at 10.4 |

- **The hop:** `.go object 42466` puts One on the stone, 7.2 yd from the standing Allistarj servant 2967 (bl-servant-freed);
  `.go object 42467` puts him 20.6 yd from servant 2813 (bl-stone-early). The two places are 281 yd apart. No `game_tele` row is
  needed. Allistarj is the only type with a servant that stands still next to its stone.
- The quest is taken by GM `.quest add 2681` (FALLBACK: the chain before it, 2801, is not played).
- The servants (faction 90) attack One inside their aggro radius; `.god on` keeps him alive. **Corrected 2026-11-10 (REVIEW-cards 6):**
  both stones stand in a Shadowsworn camp (6004 / 6005 / 6006, one spawn row with three ids, faction 90, respawn 300 s, `cre:57`).
  At 42466 the spawns 2666, 3035 and 2895 stand 10.3, 5.1 and 6.3 yd from servant 2967, inside its 10 yd call for help
  (`Creature.cpp:2307`, CreatureFamilyAssistanceRadius 10), and 2893 / 2752 at 12.9 / 21.1 yd; at 42467 the nearest, 3811, stands
  8 yd from the stone. bl-servant-freed sweeps 20 yd round 42466 in Setup and respawns the servant alone; bl-stone-early is left as
  it is (green on all four worlds).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for `npc_servant` / `go_stone_of_binding` | the world log at start: a log read for the lab (6.9) | M | n/a | none (the run starts after the world's start) |
| W2 | the servant's AI | class `ServantAI` (`bl:125-128`, `CreatureAISelector.cpp:44-46`) | class `CreatureEventAI` (`ai_name` 'EventAI') | `.npc aiinfo` on the servant in Setup, reply waited for: `ServantAI` on i2 / w2, `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | both |
| W3 | the stone's hook | `pGOHello` (no in-game class read for a GO) | none | none: W2 of the same run proves the world | U | = | none |
| W4 | the module unloaded while running | a servant already spawned keeps `ServantAI`; the stone's hook goes at once | the EventAI ward from the next respawn | none: `module unload` is a console command | U | D9 | none |

### 1.4 The servants (7668-7671), "SV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SV1 | hostile, fights back in melee | `bl:98` (`DoMeleeAttackIfReady`), faction 90 (`fac:51`) | `CreatureEventAI` melee | wire `attack start by 7670 on ` within 5 s of One's `AttackTarget()` (a premise of the fight) | M | = | both |
| SV2 | below 15 % it casts Spirit Shock on itself (stun + root) | `bl:94-95` | a precise in-combat timer under 2800026, ids 766804 / 766904 / 767004 / 767104 (update 20261116150000) | wire cast start of 10794 by 7670 from the swing to mark hs (1.5 s after the loop saw the health below 15 %); Lua `UnitDebuff` shows the stun on the target at s+1 | M | D2 | both |
| SV3 | Spirit Shock is retried every update while below 15 % (`m_freezed` never set) | `bl:78-81`, `:94` | none | none: the wire may show repeated 10794 casts after each stun ends; recorded, not judged (7.3) | U | = (n/a on rows) | none |
| SV4 | the floor: a hit that would take it below 10 % is zeroed | `bl:101-110`, `Unit.h:453` | DAMAGE_TAKEN absorb, events 766806 / 766906 / 767006 / 767106, percent 10 (update 20261116150000) | Lua `UnitHealth('target')` every 1 s from the fight's start: its minimum * 100 >= max * 10 (the C++'s strict floor) until the click; forbid the servant's death in the fight | M | D3 | both |
| SV5 | the floor, the shock and the kill act only while it has a victim | the guards `bl:90`, `:103`, `:114` | the ward acts always | none: a player's hit always gives the servant a victim (D7) | U | D7 | none |
| SV6 | hit by Fel Curse with Spirit Shock on: its player victim kills it at once (kill credit to the victim) | `bl:112-122`, `Unit.cpp:714-722` | **never**: no Fel Curse is cast (D1); with one, the ward drops but nothing kills it (D5, R2) | `UnitIsDead('target')` within 3 s of the Fel Curse line, One not attacking (`StopAttack` before the click) | M | D5 | bl-servant-freed |
| SV7 | Fel Curse without Spirit Shock (an early click) does nothing: the floor stays | `bl:116-117` (the aura check) | (once R1 casts) script `..02` drops the ward at any health, so the next hits kill it (D4) | after the early click: the fight reaches Spirit Shock with `UnitHealth` min >= 10, no death until the step's end | M | D4 | bl-stone-early |
| SV8 | a pet as victim: no kill (`ToPlayer()` is null) | `bl:119` | the rows R2 sketch (8.2) | none: One is a warrior, no pet | U | D6 | none |
| SV9 | evade and respawn reset the servant | `ScriptedAI.cpp:88`, `:108` -> `Reset` | EVADE / SPAWNED rows re-set the 1 % ward (`cev:52`) | none: base respawn 300 s; the cards end with the servant dead or `.die`d | E | = | none |

### 1.5 The stones (141812, 141857-141859), "ST", and the quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ST1 | a use of the stone: the nearest alive servant of its type within 30 yd of the stone casts Fel Curse on itself, triggered | `bl:44-67` | **nothing**: no use rows, no event, no `gameobject_scripts` (R1) | One clicks the stone (`{ click = 42466 }` / `42467`), mark c; wire cast of 12938 by 7670 within 8 s of c (the lock's open time included, 7.1) | M | D1 | both |
| ST2 | no servant of its type within 30 yd: nothing | `bl:63` (`if (pCreature)`) | nothing | none: stone 42470 has no Grol servant in reach (1.2), a data note, not a played case | U | = | none |
| ST3 | the goober default follows: the stone despawns and is back after 300 s | `return false` (`bl:66`); `GameObject.cpp:1722-1792`, consumable `GameObject.h:364-372` | the same (R1 must keep it: flags 0, 8.2) | none judged: base behaviour; a rerun on the same stone within 5 min is "nelze posoudit" by its premise (7.6) | E | = | none |
| ST4 | the client offers the click only with 2681 in the log, not complete | flags 4 + data1 2681 (`w0508:4090`, `GameObject.cpp` `ActivateToQuest`) | the same | none: base data; the cards add the quest in Setup | E | = | none |
| ST5 | lock 99 (the open spell before the use) | base, DBC | the same | none: base; its time is lab point 1 | E | = | none |
| Q1 | 2681 from and to the Fallen Hero; prev 2801 | `w0507:2619`, `w0507b:8350`, `:2186` | the same | none: GM `.quest add 2681` (FALLBACK) | E | = | none |
| Q2 | a freed servant counts for its objective ("Servants of Allistarj Freed: 1/3") | the kill credit of `DoKillUnit` (the victim is the killer) | none today; after R2 the kill by the hostile target (8.2) | Lua `GetQuestLogLeaderBoard` of 2681 reads "Servants of Allistarj Freed: 1/3" by c+10 | M | D5 | bl-servant-freed |
| Q3 | the Fel Salve 11582 also casts 12938 on a servant | (same `SpellHit`: a Salve on a shocked servant kills it) | script `..02` drops the ward | none: the next step's item, not this module's subject | U | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the stone's use | the servant casts Fel Curse on itself | nothing | **rows wrong** (R1) | ST1 |
| D2 | Spirit Shock below 15 % | cast, retried while below 15 % | none | **rows wrong** (R2) | SV2 |
| D3 | the floor | 10 %, the crossing hit zeroed | 1 %, the crossing hit clamped | **rows wrong** for the value (R2: 10 %); the clamp instead of the zero is accepted (no INVINCIBILITY form zeroes a hit; with a clamp the servant always lands in the band, see BL2 item 6) | SV4 |
| D4 | an early Fel Curse | nothing (the aura check) | the ward drops at any health | **rows wrong** (R2: the aura condition); unseen today only because nothing casts Fel Curse | SV7 |
| D5 | the kill at Fel Curse, the credit | instant `DoKillUnit` by the victim; Q2 counts | never today; with R1 alone a further hit is needed | **rows wrong** (R2) | SV6, Q2 |
| D6 | a pet as the victim | no kill | R2 decides | **open**: copy the Player gate (A16) or let a pet's owner free it (DECISIONS 2) | SV8 |
| D7 | the floor and the shock without a victim | inactive (the guards) | always active | **accepted**: a player cannot hit the servant without becoming its victim | SV5 |
| D8 | the rows on a C++ world | the module's AI and hook | the EventAI rows inert; R1's use rows gated off (1.7) | **equal on both** by design | 1.7 |
| D9 | the module unloaded at run time | `ServantAI` stays on spawned servants | the rows act from the next respawn / use | **equal on both** by design | W4 |

### 1.7 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1 / R2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' for 7668-7671 (today) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| `creature_ai_events` / `creature_ai_scripts` 766801-767103 (today; R2 changes them) | no | no `CreatureEventAI` is made |
| R1's `gameobject_use_generic_script` rows for the four stones | **yes, unless gated** | they run before the C++ hook (`GameObject.cpp:1553-1572` before `:1581`); ungated they would cast a second Fel Curse. R1 gates them with the shared condition 230121 (SCRIPT_LOADED, flags 3: "the used object has no loaded script", as `sql/d6/tirisfal_glades_as_rows.sql:1-75`), so on a C++ world they skip |

Verdict: nothing doubles once R1 carries the gate. R1's rows must not set a "handled" flag: the goober default (despawn) must run on
both worlds (ST3).

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/` for Razelikh, Stone of Binding,
Servant, Blasted Lands, Fallen Hero, Thadius and the ids 7668-7671, 141812, 141857-141859, 2681, 10794, 12938:
- Naxx `a30p6n*` cards: 2681.5 as a coordinate.
- ZG gossip cards: 7669 / 7670 as `text_id`s.
- `test-cases/Azshara/SHEET.md:149`: Loramus's story names Razelikh (not this module).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (5): SV9 (base respawn / evade), ST3 (the goober despawn, base), ST4 (the client's quest gate, base data), ST5 (lock 99,
  base), Q1 (the quest is GM-added; its chain is not played).
- **U** (7):
  - W3: a GO has no class read; W2 proves the world.
  - W4: `module unload` is a console command.
  - SV3: the retried Spirit Shock is recorded, not judged.
  - SV5: a player always becomes the victim (D7 accepted).
  - SV8: One has no pet (D6 open).
  - ST2: the empty stone 42470 is a data note.
  - Q3: the Fel Salve belongs to the next step.
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Warrior, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go object`, `.quest remove` / `.quest add 2681`, `.npc aiinfo`,
  `.gps`, and the cleanup `.die` of a servant left alive (bl-stone-early; not judged). The fight, the walk to the stone and the click
  are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For One (Alliance) |
|---|---|---|---|
| Servant of Allistarj 7670 (2967, 2813) | the subject | 90, hostile 1 | hostile (attacks on sight); the fight is the point |
| Stone of Binding 141858 (42466, 42467) | the subject | GO faction 0 | usable with 2681 in the log |
| Fallen Hero of the Horde 7572 | quest giver | 35 | friendly; not visited (`.quest add`) |

The quest has no race mask, so a Horde lead would work the same; One is the default lead.

## 5. Card plan (2 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| bl-servant-freed | `Stones-of-Binding` | i2 / w2 | i3 / w1 | Setup; Fight; Click | W2, SV1, SV2, SV4, ST1, SV6, Q2 | about 90 s |
| bl-stone-early | `Stones-of-Binding` | i2 / w2 | i3 / w1 | Setup; Early; Fight; Cleanup | W2, ST1, SV7, SV1, SV2, SV4 | about 100 s |

How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with the servant selected, the class asserted as a premise and
recorded against the run's world. Nothing else switches on the mode; the expected results differ only where a D says so.

Expected:
- bl-servant-freed: green on C++. **Red on rows** today at Fight (SV2: no Spirit Shock; SV4: the health goes under 10 %, to 1 %) and
  at Click (ST1: no Fel Curse). SV6 and Q2 then read nothing and are "nelze posoudit" by their premise (the Fel Curse line), not a
  further red. Green on rows after R1 + R2.
- bl-stone-early: green on C++. **Red on rows** today at Early (ST1) and Fight (SV2, SV4). After R1 alone its Fight goes red on the
  servant's death (D4), which is the reason this card exists; green after R2.

**Split across worlds:** yes. Each card is one file run on the C++ world and on the rows world; map 0 is per world, so the two runs
share nothing. **Within one world:** the two cards use different servants and stones 281 yd apart, so they may run in parallel
(`<card>0` / `<card>9` world toggles as usual). A rerun of one card on the same world needs the stone back (300 s) and the servant
respawned (300 s): reruns 5 min apart, or `.respawn` / `.gobject respawn` as FALLBACKs (7.6). No cut into sub-cards: each card is one
servant at one stone.

### 5.1 Card spec

Build them with a generator `test-cases/Blasted-Lands/bl_cards.py` that copies the helpers of `test-cases/Mulgore/mu_cards.py` as they
stand (the `.npc aiinfo` read waited for, the quest log read, the `.gps` barrier, the marks and the clock `until`s, the GO click).

Each card's `[card]`:
- `dungeon = "Blasted Lands"`, `family = "bl"`, `suites = ["Blasted Lands"]`, `covers = ["modules/mod-zone-blasted-lands/"]`;
- `depends` = the module and `trt:crates/trt/`, plus the R1 / R2 update once it exists;
- a header comment naming the C++ run (i2 / w2), the rows run (i3 / w1) and the world proof (W2);
- `trash = "keep"` for bl-stone-early; `trash = "clear"` for bl-servant-freed (the camp round 42466, 1.2).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go object <stone>`, wait 8 s; `.quest remove 2681`
  then `.quest add 2681` (FALLBACK, Q1; the remove clears an earlier run's counts); the premises; `.gm off`. `forbid_err` from Setup.
- **Played where a player can**: the fight by `AttackTarget()` (benilla), the stop by `StopAttack()`, the walk back to the stone by
  trt walk, the stone by a click on it by guid.
- **Every window hangs on a mark set by the act and ends inside its step.**

Per card (played by One, 4.1):
- **bl-servant-freed** (servant 2967, stone 42466):
  - Setup: as above with `.go object 42466`, then (since 2026-11-10, REVIEW-cards 6) before the quest: `clear_trash` 20 yd round the
    stone and `.respawn` with the servant selected. On C++ the sweep kills it (its floor needs a victim) and the respawn brings it
    back alone, fresh; on rows its clamp keeps it alive at 10 %, the respawn leaves it, and it evades home to full health. Then
    (since REVIEW-cards 7) a wait until the servant is alive at full health; `TargetByName('Servant of Allistarj')` (a frame late,
    then re-read); premises: the
    target is alive, `UnitHealth('target')` = 100, within 15 yd (`CheckInteractDistance` 4 as a 30 yd bound plus the `.gps` of One
    at the stone); the quest log shows "Servants of Allistarj Freed: 0/3"; `.npc aiinfo`, the class `ServantAI` or `CreatureEventAI`
    as the W2 premise; `.gm off`.
  - Fight: One walks off the stone to 2.7 yd from the servant (REVIEW-cards 7: from the stone no swing lands with display 6855),
    then `AttackTarget()`, mark a (the melee hold before the long wait); wire `attack start by 7670 on ` within 5 s (SV1);
    `UnitHealth('target')` every 1 s; expect the 10794 cast line within 90 s of a, mark s (SV2, D2); the minimum health from a to s+3
    >= 10 (SV4, D3); forbid the servant's death a..s+3. Then `StopAttack()` at s+3. If no 10794 by a+60 and the health stands at
    or below 25 %, the FALLBACK `.damage 60` (GM off, the servant still selected) every 2 s until s (lab point 2: the stall above
    15 %); a run that needs it records so.
  - Click (premise: s set and the servant alive): trt walk to the stone (within 3 yd), `{ click = 42466 }`, mark c; wire cast of
    12938 by 7670 within 8 s of c (ST1, D1), mark f; `UnitIsDead('target')` within 3 s of f (SV6, D5); the quest log's
    "Servants of Allistarj Freed: 1/3" by c+10 (Q2); an eyes shot of the corpse beside the stone at f+3.
- **bl-stone-early** (servant 2813, stone 42467):
  - Setup: as above with `.go object 42467`; the same premises for 2813 (alive, 100 %, within 30 yd of One at the stone); W2; `.gm
    off`.
  - Early: `{ click = 42467 }` at once (the servant may be coming), mark c; wire cast of 12938 by 7670 within 8 s of c (ST1, D1),
    mark f; the servant alive with `UnitHealth('target')` >= 95 at f+2 (SV7).
  - Fight (premise: f set): `AttackTarget()`, mark a; SV1 as above; expect the 10794 line within 90 s of a, mark s (SV2); the minimum
    health a..s+5 >= 10 and forbid the servant's death a..s+5 (SV4, SV7, D4: an early curse did not unward it). The same `.damage`
    FALLBACK. Then `StopAttack()`.
  - Cleanup (not judged): `.gm on`, `.die` on the servant if alive, `.gm off`.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 3, 4, 5 and 9 decide whether a world can run the cards.

1. The templates as each world has them (W2, SV1, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `detection_range`, `type`, `ai_name`, `movement_type`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (7668, 7669, 7670, 7671, 7572, 8022);
   ```
   Expected: as `w0510:7500-7503`, `:7485`, `:7682` (sources list): the servants faction 90, `ai_name` 'EventAI', `script_name`
   'npc_servant'; 7572 faction 35, no script; 8022 `script_name` ''.
2. The spawns and the addons (1.2):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (7668, 7669, 7670, 7671, 7572, 8022);
   SELECT * FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `id` IN (7668, 7669, 7670, 7671));
   ```
   Expected: the 16 servants of `cre:57` (2967 at -11612.3 -3395.03 7.61, wander 0, movement 0; 2813 at -11331.6 -3398.19 7.59,
   wander 2), respawn 300; 35237 and 2687; addons only for 2670, 2671, 3102.
3. The servants' EventAI (SV4, SV7, SV9, D2-D5):
   ```sql
   SELECT `id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script` FROM `creature_ai_events` WHERE `creature_id` IN (7668, 7669, 7670, 7671);
   SELECT `id`, `delay`, `command`, `datalong`, `datalong2`, `target_type`, `data_flags`, `comments` FROM `creature_ai_scripts` WHERE `id` BETWEEN 766801 AND 767103;
   ```
   Expected: 12 events (SPAWNED 11, HIT_BY_SPELL 8 with 12938 / -1, EVADE 7 per servant) and 12 scripts (INVINCIBILITY 52, 1 / 1
   for `..01` and `..03`, 0 for `..02`), as `cev:52`, `csc:58`; nothing else.
4. The stones and their spawns (ST1-ST5):
   ```sql
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `data0`, `data1`, `data2`, `data3`, `data5`, `script_name` FROM `gameobject_template` WHERE `entry` IN (141812, 141857, 141858, 141859);
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `state` FROM `gameobject` WHERE `id` IN (141812, 141857, 141858, 141859);
   ```
   Expected: type 10, faction 0, flags 4, lock 99, quest 2681, event 0, 196608, consumable 1, `go_stone_of_binding`; the 16 guids of
   1.2 (42466 at -11612.1 -3402.23 7.48, 42467 at -11337.3 -3417.56 11.54), respawn 300.
5. Nothing else scripts the stones or the spells (D1, 1.7):
   ```sql
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` IN (141812, 141857, 141858, 141859);
   SELECT `id`, `command`, `datalong` FROM `gameobject_scripts` WHERE `id` IN (SELECT `guid` FROM `gameobject` WHERE `id` IN (141812, 141857, 141858, 141859));
   SELECT `id`, `command`, `datalong` FROM `spell_scripts` WHERE `id` IN (10794, 12938);
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `command` = 15 AND `datalong` IN (10794, 12938);
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` = 230121;
   ```
   Expected: none, none, none, none; 230121 = (62, ..., flags 3) if the Tirisfal package is applied on that world (R1 reuses it), else
   none.
6. The spells and the Salve (SV2, SV6, Q3):
   ```sql
   SELECT `entry`, `name`, `school`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `effect1`, `effect2`, `effectApplyAuraName1`, `effectApplyAuraName2`, `effectImplicitTargetA1`, `category` FROM `spell_template` WHERE `entry` IN (10794, 12938);
   SELECT `entry`, `type`, `targetEntry` FROM `spell_script_target` WHERE `entry` = 12938;
   SELECT `entry`, `name`, `spellid_1` FROM `item_template` WHERE `entry` = 11582;
   ```
   Expected: as `spl:8687`, `spl:10150`, `sst:42` (7665-7671), `itm:8554`. Also, from the world's DBC tools if 230 has them: the
   milliseconds of SpellDuration 9 (Spirit Shock) and what lock 99 needs.
7. The quest and its givers (Q1, Q2):
   ```sql
   SELECT `entry`, `Title`, `Method`, `MinLevel`, `QuestLevel`, `QuestFlags`, `RequiredRaces`, `PrevQuestId`, `NextQuestInChain`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOId3`, `ReqCreatureOrGOId4`, `ReqCreatureOrGOCount1`, `ReqCreatureOrGOCount2`, `ReqCreatureOrGOCount3`, `ReqCreatureOrGOCount4`, `ObjectiveText3` FROM `quest_template` WHERE `entry` IN (2681, 2801, 2702);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` = 2681;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` = 2681;
   ```
   Expected: as `w0507:2619` (sources list); 7572 on both relations.
8. The factions (SV1, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (90, 35, 55);
   ```
   Expected: as `fac:51`.
9. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the scripts: `grep -n -E "mod-zone-blasted-lands|npc_servant|go_stone_of_binding" Server.log
   DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. Lock 99: what the click casts (the open spell), its cast time and whether One needs a skill or item. Record the time from the
   click to the 12938 line; widen ST1's 8 s window if needed.
2. The stall above 15 % (BL2 item 6): on C++ a hit that would cross 10 % is zeroed, so if One's hits are larger than 5 % of the
   servant's health (about 200 hp) the servant can stick above 15 % and never shock. Record One's hit sizes, the health curve and
   whether the `.damage 60` FALLBACK ran. `.damage` goes through the AI's `DamageTaken` (`Commands.cpp:2986-3040`), so the floor
   holds for it too, but only while the servant has a victim (SV5): never use it before the fight starts.
3. Spirit Shock: its duration (index 9), the wire form of the cast line, and how often it is recast (SV3). One line per stun
   expected; a line per update would be BL2 item 3 showing.
4. The quest log text form of the objective (`GetQuestLogLeaderBoard`): "Servants of Allistarj Freed: 1/3" expected.
5. `UnitHealth('target')` of a hostile unit returns a percent in the 1.12 client: confirm on the first run (`UnitHealthMax` = 100).
6. The stone after a use: gone for 300 s (consumable). Record whether trt's wire shows the GO's despawn, and whether `.gobject
   respawn` (`Commands.cpp:10183`) can select the stone for a quick rerun.
7. `.npc aiinfo`'s class string per world (namespace `mod_zone_blasted_lands`, MSVC `struct ` prefix): set the expect from the first
   runs.
8. `.quest add 2681` with 2801 not done: record whether the command refuses it; if so, add `.quest add 2801` + `.quest complete
   2801` + reward in Setup as a FALLBACK.
9. Wandering servants (2813 wander 2) and anything else that comes in: record every `attack start by <entry> on player` that is not
   the subject.

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (2 names, 145 + 22 lines of C++, the README and the conf) against the world rows on fork/1181dev
82608a173.

### 8.1 Every row to its card

Read by a card: W2, SV1, SV2, SV4, ST1 (both); SV6, Q2 (bl-servant-freed); SV7 (bl-stone-early).

No card: M: W1 (log read, 6.9); E: SV9, ST3, ST4, ST5, Q1; U: W3, W4, SV3, SV5, SV8, ST2, Q3.

### 8.2 Module defects (the BL2 list) and rows defects

BL2 is a fix on a branch off fork/1181dev 82608a173 (`fix/bl2`). Items 1-3 and 5 change no behaviour a card reads; items 4 and 6
are gameplay notes that need a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Doc.** `bl:23-26`: ContentData names `npc_thadius_grimshade`, which has no code here (and 8022's `script_name` is '',
   `w0510:7682`), and omits `npc_servant`. Fix: drop Thadius, add `npc_servant`.
2. **Doc.** `readme:14-15`: "the core gives the creatures their `ai_name`". The servants' EventAI is only a 1 % ward and the stone
   has no rows, so an unloaded module leaves quest 2681 impossible. Fix: say so, and name R1 / R2 once they exist.
3. **Trivial.** `bl:76-81`, `:94`: `m_freezed` is never set true, so Spirit Shock is retried every update while below 15 %. The
   stun blocks most retries; it is recast as each stun ends. Fix: drop the flag or set it on the cast; same outcome for a player.
4. **Low.** `bl:119`: the kill needs the servant's victim to be a Player, so a pet-tanked servant cannot be freed (SV8), and the
   credit goes to the victim, not to the player who clicked. Proven from the code; whether to change it is DECISIONS 2.
5. **Trivial.** `bl:103`, `:114`: `DamageTaken` and `SpellHit` call `SelectHostileTarget()`, a threat update inside a damage hook.
   Fix: test `GetVictim()` only.
6. **Low.** `bl:101-110` with `bl:94`: the floor zeroes the whole crossing hit instead of clamping it, so a player whose every hit
   is larger than the 10-15 % band can hold a servant above 15 % for ever (no shock, no freeing). Proven from the code; its weight
   in play is lab point 2.

Data notes, no defect: stone 42470 has no Grol servant within 30 yd and 42472 is 31.3 yd from servant 2670's spawn (1.2); the
player has to pull the servant there. The quest's "remain within close proximity" is the hook's 30 yd.

Rows defects: **2**, both in one rows wip package (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids come
from a free block noted in the update's header; every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are
mediumint). Each update is idempotent with an undo note. Described here in prose; the SQL is the wip step's.

- **R1 (high): the stone does nothing on a rows world** (D1). The package adds, for each of the four stone entries, one
  `gameobject_use_generic_script` row. Its condition is the shared 230121 ("the used object has no loaded script"), created only if
  missing, as the Tirisfal package does, so the rows stay silent on a C++ world (1.7). Its flags mark nothing handled, so the goober
  default still runs and the stone despawns (ST3). Each row starts one new `generic_script`: Fel Curse 12938, triggered, cast by the
  nearest alive servant of the stone's own entry within 30 yd of the stone, on that servant itself. The target is the
  nearest-creature-with-entry type with the entry and radius 30, searched from the stone; the exact source / target swap flags that
  make the servant both caster and target are a wip check against an existing row of the same shape. A missing servant must skip
  without an error line (the skip-missing flag), as ST2. No quest condition: the C++ has none (the client gates the click, ST4).
- **R2 (high): the servant's ward, shock and kill are not the C++'s** (D2-D5, D6 per its decision). The package changes the
  servants' existing EventAI and adds one event each:
  1. The floor: the spawn and evade ward scripts set 10 % instead of 1 % (D3; the clamp shape stays, accepted).
  2. Spirit Shock: a new HP event per servant (at or below 15 %, in combat, repeatable with a short timer) whose script casts 10794
     on the servant itself, only while it does not already have the aura (D2).
  3. The Fel Curse hit: the existing HIT_BY_SPELL 12938 event gets a condition "the servant has aura 10794", so an early curse does
     nothing (D4). Its script drops the ward (invincibility 0) and then kills the servant as its hostile target: damage of 100 % of
     its health dealt by the servant's current victim (the hostile-target type with the source / target swap), so the kill and the
     quest credit go to the player who fought it (D5, Q2). If DECISIONS 2 keeps the C++'s Player gate, the event's condition also
     requires the victim to be a player (D6).
  4. Post-check: on a rows world `.npc aiinfo` still reads `CreatureEventAI`; bl-servant-freed and bl-stone-early turn green with
     the same windows.
  - Not needed: the retried shock of SV3 (BL2 item 3), the victim-only guard of SV5 (D7 accepted), anything on Thadius.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | SV1 on no attack line; SV2 on no 10794 line (it will on rows until R2); SV4 on a health under 10 (rows today: 1); ST1 on no 12938 line (rows until R1); SV6 / Q2 on a living servant or an unchanged count; SV7 on a death after the early click (rows after R1 alone) |
| 2. GM-set vs played | (the character: 4.1) played: the fight, the stop, the walk to the stone, the clicks; GM-set: the hop, god mode, the quest, the reads, the `.damage` FALLBACK if it runs (recorded), the cleanup `.die` |
| 3. places a player cannot reach | none: both stones stand on open ground |
| 4. which world | `.npc aiinfo` class of the servant (W2) in each card's Setup |
| 5. shortcut kills | none judged: the kill is the stone's; the cleanup `.die` is not judged |
| 6. anchored windows | `a`, `s`, `c`, `f`, each set by the act and inside its step |
| 7. scaled | none |
| 8. what the card does not see | the E and U rows (section 3); BL2 items 1, 2, 3, 5; D6 (no pet) |
| 9. console errors | `forbid_err` from Setup; none expected on C++ |
| 10. staleness | `depends` = `modules/mod-zone-blasted-lands/`, `trt:crates/trt/`, and the R1 / R2 update once it exists |
| 11. Setup does only its subject | one hop, the quest, `.god on`, the W2 read; bl-servant-freed also sweeps the camp round its stone and respawns the servant (1.2, REVIEW-cards 6) |

## DECISIONS (taken 2026-11-10 by trt: every default below)

Taken: 1 one package R1 + R2, the 10 % clamp accepted (D3; the C++'s zeroed hit is BL2 item 6, a module defect); 2 the Player gate copied (D6 closes as equal, BL2 item 4 stays a note); 3 the `.damage` FALLBACK kept, recorded per run; 4 bl-stone-early kept.


1. The rows wip shape (R1 + R2).
   - Default: one package, R1 and R2 together; the D3 clamp at 10 % accepted instead of the C++'s zeroed hit.
   - Alternative: R1 alone first (the click works), R2 later; bl-stone-early would then be red on rows (D4) until R2.
2. The pet victim (D6, BL2 item 4).
   - Default: copy the C++ (A16): R2's kill requires a player victim; BL2 item 4 stays a note.
   - Alternative: free a pet-tanked servant too (credit to the owner) in both the module and the rows.
3. The `.damage` FALLBACK against the stall (BL2 item 6).
   - Default: keep it, recorded per run, as the cards' way past a C++ stall above 15 %.
   - Alternative: no FALLBACK; a stalled C++ run is "nelze posoudit", and BL2 item 6 is fixed in the module (clamp at 10 % instead of
     zeroing), which also makes D3 equal.
4. bl-stone-early.
   - Default: keep it (it is the only read of D4, the aura gate).
   - Alternative: drop it and read D4 by the lab’s SELECT of the R2 condition only.

## Counts

21 mechanic rows: M 9, E 5, U 7. 8 of the 9 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (9) | W1, W2, SV1, SV2, SV4, SV6, SV7, ST1, Q2 |
| E (5) | SV9, ST3, ST4, ST5, Q1 |
| U (7) | W3, W4, SV3, SV5, SV8, ST2, Q3 |

D: 9:

| Class | Count | D |
|---|---|---|
| open | 1 | D6 |
| module wrong | 0 | |
| rows wrong | 5 | D1, D2, D3, D4, D5 |
| accepted | 1 | D7 |
| equal on both | 2 | D8, D9 |

BL2: 6 items: low 2 (items 4, 6), trivial 2 (items 3, 5), doc 2 (items 1, 2). Rows defects: 2 (R1 high, R2 high). Rows wip:
**needed** (R1 + R2, one package).

Old cards: none touch the module (the hits are other ids; section 2).

Open checks: 9 (6.1-6.9).

New cards: 2:

| Folder | Cards |
|---|---|
| `Stones-of-Binding` | bl-servant-freed, bl-stone-early |
