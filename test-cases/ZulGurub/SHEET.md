# Zul'Gurub (map 309) - coverage SHEET

The raid's coverage check (EPIC15.8, ZG1). One row per mechanic of every boss, the Edge of Madness, Gahz'ranka, the
trash, the instance, the hoodoo piles and the objects, cited from the C++ of `modules/mod-zulgurub` on fork 1181dev
(86e715490) and from the rows in `sql/d6/zulgurub_as_rows.sql` (same commit). Classes: **M** a card measures it, **E**
excluded (data the module does not own, start-up, restart, a defect with no consumer, a wait no run affords), **U**
unmeasurable with the party. Parity column: `=` equal, or a D id (section "Parity D"). `RANDOM` in the Card
reads cell marks a step random by nature (`random_steps.toml`).

Mode: module on (w2) = the C++ scripts found by `script_name` win; module off (w1: no modules dir, the log says "Could
not load dynamic module mod-zulgurub") = the rows run: EventAI (`ai_name`), generic_scripts 3090001-3091115,
conditions 309xxx, `instance_hook_script` (6 entries), `aura_event_script` (24327, 17172, 24261, 24314),
`gameobject_scripts` (17 piles), `event_scripts` 9066 (gong) / 9104 (Mudskunk Lure), gossip_menu 309501-309504
(tablets), `map_player_script` 3091001, `instance_data_slot` 1-15. Core ids the rows use: command 110 SET_LOOT_BLOCK,
condition 69 THREAT_ABOVE_STORED (in 1181dev and in the lab’s exe eb68ab72).

**Prerequisites (the lab’s read-only lab state, the port notes).** mod-zulgurub.Enable = 1 on both
worlds; the dll only on w2. w1 carries the ZG rows (133 events for the ten bosses, 68 of them xx31+ rows events); w2
the base 65. Package md5 B9AEB29B at 86e715490; the installed rows version is not provable. ERR baselines w1 2520 / w2
1203.
- **G1, per row:** "Thekal has no events or ai_name on either world; Renataki ai_name '' and 0 events on w2." Every TK
  and RN row below carries `G1` in its Card reads cell: no card for them before the generator
  (`scripts/tier2/zulgurub.py`) is reconciled with the worlds. Caveat found here: the lab read entry 14509, the tiger
  (`tk:361` SetEntry); the troll Thekal is 14599 (`h:21`, as_rows line 71, events 1459901 / 1459931-44): section 6 Q1
  re-reads 14599 before G1 is sized. Renataki on w2 runs the C++ by `script_name` whatever his `ai_name`; G1 there is
  the base row state the reconciliation must match.
- **G2:** the first ZG rows package must re-apply cleanly with the delta guard (installed version unknown); no card of
  any part is judged on w1 before G2.

## Sources

| Tag | File | Lines |
|---|---|---|
| h | src/zulgurub.h | 116 |
| in | src/instance_zulgurub.cpp | 507 |
| ld | src/mod_zulgurub_loader.cpp | 62 |
| jk | src/boss_jeklik.cpp | 494 |
| vx | src/boss_venoxis.cpp | 316 |
| ml | src/boss_marli.cpp | 423 |
| tk | src/boss_thekal.cpp | 768 |
| ar | src/boss_arlokk.cpp | 465 |
| go | src/zulgurub_gong.cpp | 33 |
| rn | src/boss_renataki.cpp | 171 |
| gl | src/boss_grilek.cpp | 98 |
| hz | src/boss_hazzarah.cpp | 115 |
| wu | src/boss_wushoolay.cpp | 90 |
| bt | src/zulgurub_brazier_tablets.cpp | 167 |
| gz | src/boss_gahzranka.cpp | 167 |
| md | src/boss_mandokir.cpp | 772 |
| oh | src/zulgurub_ohgan.cpp | 142 |
| jd | src/boss_jindo.cpp | 376 |
| sj | src/zulgurub_shade_of_jindo.cpp | 93 |
| hk | src/boss_hakkar.cpp | 308 |
| br | src/zulgurub_bat_rider.cpp | 106 |
| tr | src/zulgurub_trash.cpp | 385 |
| pd | src/zulgurub_pile_dechets.cpp | 118 |
| rd | README.md | 49 |
| rows | sql/d6/zulgurub_as_rows.sql | 1441 |
| spec | trt main `Claude outputs/b291-zulgurub-rows-spec.md` (c2b60572) | 734 |
| base | sql/base world tables (creature_template, creature_ai_events, game_event) | - |

## 1. Inventory

### 1.1 Units

| Entry | Name | AI (module on) | Module | Notes |
|---|---|---|---|---|
| 14517 / 11368 / 14965 | Jeklik / Bloodseeker Bat / Frenzied Bloodseeker Bat | boss_jeklik / none / mob_batrider | jk | part 1 |
| 14507 / 11373 / 14884 | Venoxis / Razzashi Cobra / Parasitic Serpent | boss_venoxis / none / none | vx | part 1; cobra guids 49195-49198 |
| 14510 / 15041 | Mar'li / Spawn of Mar'li | boss_marli / mob_spawn_of_marli | ml | part 1; eggs GO 179985; her trash 14880, 14532, 11338, 11370 (in:202-216) |
| 14599 (14509 tiger) / 11347 / 11348 / 15068 | Thekal / Lor'Khan / Zath / Zulian Guardian | boss_thekal / mob_zealot_lorkhan / mob_zealot_zath / none | tk | part 2; G1 |
| 14515 / 15101 | Arlokk / Zulian Prowler | boss_arlokk / mob_prowler | ar, go | part 2; gong 180526, forcefield 180497 |
| 15084 | Renataki | boss_renataki | rn | part 2 (Edge of Madness, event 31); G1 |
| 15082 / 15083 / 15085 / 15163 | Gri'lek / Hazza'rah / Wushoolay / Nightmare Illusion | base EventAI (C++ not registered, ld:19, 21, 27, 50, 52, 58) | gl, hz, wu | part 2; E (not module) |
| 987800 | Madness Trigger (brazier lightning) | npc_brazier | bt:14-70 | part 2 |
| 15114 | Gahz'ranka | boss_gahzranka | gz, in:465-491 | part 2; Mudskunk Lure event 9104 |
| 11382 / 14988 / 15117 / 11391 | Mandokir / Ohgan / Chained Spirit / Vilebranch Speaker | boss_mandokir / mob_ohgan / mob_chained_spirit / base | md, oh | part 3 |
| 11380 / 14986 / 15112 | Jin'do / Shade of Jin'do / Brain Wash Totem | boss_jindo / mob_shade_of_jindo / mob_brain_wash | jd, sj | part 3 |
| 14834 | Hakkar | boss_hakkar | hk | part 3 |
| 14750 | Gurubashi Bat Rider | npc_guru_bat_rider | br | part 1 |
| 11831 / 15010 / 15009 | Witch Doctor / Jungle Toad / Voodoo Spirit | npc_hakkari_doctor / none / npc_esprit_vaudou | tr:168-300 | part 1 |
| 11352 | Gurubashi Berserker | npc_gurubashi_berserker | tr:81-165 | part 2 |
| 15047 | Gurubashi (pile) | none (summoned by go_pile_dechets) | pd | part 3; piles 180228 / 180229 |
| 11351? / 11357 | Axe Thrower / Son of Hakkar | not registered (tr:362-367, 377-382) | tr | E |

### 1.2 The way in

Stranglethorn, the entrance areatrigger 3928 at -11915.8 -1236.4 96.2 (r 10); the old a25 card's standing spot 30 yd
east of it at z 115 (GM + god fall) is a guess that ran. `.instance unbind all` before each card. Each card fixes its
own `.go creature` guid from section 6 Q2.

### 1.3 The W rows (rows package, as_rows header lines 1-40)

Instance slots 1-9, 11-15 (`instance_data_slot`, rows 1409-1441; 13-15 plain data), generic scripts 3090001-3091115,
conditions 309xxx (and 10309004, 10309041), broadcast_text 309101-309410, gossip 309500-309504, map_player_script
3091001, event_scripts 9066 / 9104 steps, tablet GO data3, 1511202 condition 309662. Not mirrored (lines 37-38): the
madness disable (Q2), the pile's GM check and one-use flag.

## Jeklik (JK) - part 1

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| JK1 | Reset: slot 2 failed, scale 1.5 at Reset (1.0 once she is home after a wipe, jk:115-119, rows 1451703), Green Channeling 13540 out of combat | jk:66, 88-119 | 1451701-03 | UnitBuff 13540 on her before the first pull (not the scale after a wipe) | Jeklik stands green-channeling in the cave before the pull | wire: aura+ 14517 13540 (channel is not in UnitBuff) | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One; none for the home read after a wipe | M | = | zg-jeklik-bat |
| JK2 | Aggro: yell -1309002, Bat Form 23966, flying, scale 2, slot 2 in progress | jk:121-132 | 1451704 | yell (309201), aura 23966, slot | She yells, turns into a flying bat, grows large | chat: wings of venga / wire: aura+ 14517 23966 | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-bat |
| JK3 | Evade: respawn and home at once | jk:145-150 | 1451702 | back at her spot after the wipe hop | After a wipe she is back at her spot, healed | lua: jk3 home=yes | `.die` on One (god off) so she evades; `premise = true`: god back on and boss raised | M | = (check) | zg-jeklik-bat |
| JK4 | Charge 24408 on the nearest at 10-40 yd, 15-30 s (first 10 s) | jk:227-240 | 1451711 | Charge on the bot standing 15 yd out | She charges a player standing 15 yd out | wire: start 24408 by 14517 at player- | One + Mago 15 yd out (Mago god); `premise = true`: Mago near One | M | D2 | zg-jeklik-bat |
| JK5 | Sonic Burst 23918, 20-24 s (first 12 s) | jk:241-250 | 1451712 | combat log | A sonic burst hits the party | wire: start 23918 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-bat |
| JK6 | Swoop 23919, 12-15 s (first 8 s) | jk:251-262 | 1451713 | combat log | She swoops on the party | wire: start 23919 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-bat |
| JK7 | Pierce Armor 12097, 16-18 s (first 9 s) | jk:263-272 | 1451714 | combat log | Armor of the tank is pierced | wire: start 12097 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-bat |
| JK8 | Above 50 %: every 65 s (first 40 s) six Bloodseeker Bats 11368 at the cave, each on a random target, text -1309026 | jk:166-185 | 1451715 | emote "calls her bats", 6 x 11368 in `.npc near`; RANDOM: with One + Mago each bat picks a random target (jk:176-177) | Six bats fly out of the cave about a minute in | chat: calls her bats; wire: seen 11368 hp x6 | One + Mago (random targets); `premise = true`: Mago near; RANDOM step | M | D21 | zg-jeklik-bat |
| JK9 | 1 s global cooldown between her phase-1 casts | jk:227-295 | none (header line 12) | no log line tells a held cast | - | - (no log line tells a held cast) | - | U | D3 | - |
| JK10 | Below 50 %: Bat Form off, landed, scale 1.5, every threat wiped | jk:157-164 | 1451706 (HP 49) | aura gone after `.damage` to 45 % | She lands, turns back to a troll | wire: aura- 14517 23966 after `.damage` to 45 percent | `.damage` pushes the boss under the threshold (to 45 or 15 percent); `premise = true`: boss alive and attacking One | M | D1 | zg-jeklik-priest |
| JK11 | Shadow Word: Pain 23952 on a random attacker, 8-12 s (first 9 s) | jk:296-310 | 1451721 | combat log | Shadow pain hits a player | wire: start 23952 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK12 | Great Heal 23954 + emote -1309025, 20-25 s (first 20 s) | jk:311-330 | 1451722 | emote "begins to cast a Great Heal!" | She casts a Great Heal and the chat says so | chat: begins to cast a Great Heal! | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK13 | Mind Flay 23953 on a random attacker, 25-30 s (first 2 s) | jk:331-350 | 1451723 | combat log | A player is mind-flayed | wire: start 23953 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK14 | Curse of Blood 16098 on a random attacker, 25-30 s (first 26 s) | jk:351-370 | 1451724 | aura on One | A player is cursed with blood | wire: aura+ player 16098 | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK15 | Screech 6605, 30 s (first 12 s); a failed cast rearms the Charge timer (MD5) | jk:371-390 | 1451725 | combat log | A screech sounds | wire: start 6605 by 14517  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK16 | Every 10 s a Frenzied Bloodseeker Bat 14965 over a random target, yell -1309003 | jk:187-205 | 1451726 | yell (309205), 14965 in `.npc near`; One alone, so the attacker is not a choice (not RANDOM) | Bats fly in as she yells | chat: rain fire down; wire: seen 14965 hp | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One (One alone, not RANDOM) | M | = | zg-jeklik-priest |
| JK17 | Bomb bat: unselectable, throws Liquid Fire 23970 every 5-10 s (first 2 s) at Jeklik's random target; the hit drops Bomb 19629 (GO 177764) | jk:394-450 | 1496501-03 | `.gobject near` 177764 after a throw; One alone, not RANDOM | A bomb bat throws fire; a fire pool burns on the ground | wire: go~ 177764 appears after a throw | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | D4 | zg-jeklik-priest |
| JK18 | Bomb bat gone when Jeklik is not in progress | jk:450-467 | 1496504-05 | no 14965 in `.npc near` after her death | The bomb bat is gone after her death | wire: gone 14965 after her death | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK19 | Death: yell -1309004, slot 2 done, Hakkar Power Down 24693 | jk:134-143 | 1451705 | yell (309202), slot | She yells her death line and Hakkar weakens | chat: Curse you Hakkar; chat: Instance data 2 = 3 | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-jeklik-priest |
| JK20 | Melee | jk:295, 390 | - | - | - | - (plain melee, nothing to read) | - | E | = | - |

## Venoxis (VX) - part 1

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| VX1 | Aggro: slot 3 in progress | vx:124-128 | 1450701 | slot | Venoxis starts the fight | chat: Instance data 3 = 1 (after `.debug instancedata 3`) | `.go creature` Venoxis; `premise = true`: attack start on One | M | = | zg-venoxis |
| VX2 | Holy Nova 23858, 14-16 s (first 7.5 s) | vx:204-210 | 1450711 | combat log | A holy nova hits the party | wire: start 23858 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX3 | Dispel Magic 23859, 16-18 s (first 35 s) | vx:212-218 | 1450712 | combat log | A dispel is cast | wire: start 23859 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX4 | Holy Fire 23860 on the victim, 8-12 s (first 10 s) | vx:220-226 | 1450713 | combat log | Holy fire burns One | wire: start 23860 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX5 | Renew 23895 on himself, 20-22 s (first 30.5 s) | vx:228-234 | 1450714 | aura on him | Venoxis renews himself | wire: aura+ 14507 23895 | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX6 | Holy Wrath 23979 on the victim, 15-25 s (first 30 s) | vx:236-242 | 1450715 | combat log | Holy wrath hits One | wire: start 23979 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX7 | Below 50 %: yell -1309000, interrupt, Snake Form 23849, scale x2, threat wiped | vx:189-199 | 1450705 (HP 49) | yell (309102), aura 23849 after `.damage` to 45 % | He yells and turns into a large snake | chat: coils of hate unfurl; wire: aura+ 14507 23849 | `.damage` pushes the boss under the threshold (to 45 or 15 percent); `premise = true`: boss alive and attacking One | M | D1 | zg-venoxis |
| VX8 | Poison Cloud 23861, 7-10 s (first 2 s) | vx:248-254 | 1450721 | combat log | A poison cloud spreads | wire: start 23861 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX9 | Thrash 3391, 10-20 s (first 5 s) | vx:256-262 | 1450722 | combat log "gains 2 extra attacks through Thrash" (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks) | He swings extra times | combat: gains 2 extra attacks through Thrash | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX10 | Venom Spit 23862 on a random attacker, 15-20 s (first 5.5 s) | vx:264-271 | 1450723 | combat log | A venom spit hits a player | wire: start 23862 by 14507  | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX11 | Parasitic Serpent 23865 on a random attacker + a serpent 14884 set on it, 10 s (retry 1 s) | vx:273-288 | 1450724 | 14884 in `.npc near`, its target | A serpent crawls to a player | wire: seen 14884 hp; its target is One | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |
| VX12 | Frenzy 8269 below 20 % | vx:291-296 | 1450706 (HP 19) | aura after `.damage` to 15 % | He enrages at low health | wire: aura+ 14507 8269 after `.damage` to 15 percent | `.damage` pushes the boss under the threshold (to 45 or 15 percent); `premise = true`: boss alive and attacking One | M | D1 | zg-venoxis |
| VX13 | Height leash: z above 43 or below 27 evades | vx:182-186 | 1450731 | no route out of the band | - | - (no route out of the z band) | - | E | = | - |
| VX14 | Evade: cobras 11373 despawned; home: dead cobras respawn, slot 3 not started | vx:130-158 | 1450702-03 | 4 cobras in `.npc near` after the wipe | After a wipe four cobras stand again | wire: seen 11373 hp x4 after the wipe | `.die` on One (god off); `premise = true`: god back on, boss raised | M | = (check) | zg-venoxis |
| VX15 | Reset: own scale, parasitic serpents removed | vx:95-122 | 1450702-03 | no 14884 after the wipe | After a wipe no serpent is left | wire: gone 14884 | as VX14 | M | = | zg-venoxis |
| VX16 | Death: yell -1309001, Poison Cloud, own scale, slot 3 done, 24693 | vx:160-172 | 1450704 | yell (309101), slot | He yells his death line, slot done | chat: Instance data 3 = 3 (death yell 309101) | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One | M | = | zg-venoxis |

## Mar'li (ML) - part 1

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| ML1 | Reset: slot 4 not started unless done, eggs 179985 ready again, her spawn removed | ml:85-129 | 1451032, 1451045 -> 3091060-61 | eggs ready in `.gobject near` after a wipe, no 15041 | Eggs stand ready, no spawn after a wipe | wire: seen 15041 absent; go~ 179985 ready | `.die` on One (god off), Two near; `premise = true`: god back on | M | = | zg-marli |
| ML2 | Aggro: yell -1309005, slot 4 in progress, emote -1309007 + Hatch 24083, four eggs become spawn | ml:131-155 | 1451033 -> 3091062-63 | yell (309403), 4 x 15041 | She yells, four eggs hatch into spawn | chat: Unleash your venom; wire: seen 15041 hp x4 | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML3 | Mar'li in progress: her idle live trash (14880, 14532, 11338, 11370) in area 3379 attacks her victim | in:202-216 | 1451031 -> 3091003-04 | the trash in combat after the pull | Her idle trash joins the fight | wire: attack start by 14880 on player | One lead alone at the boss (`.go creature`); `premise = true`: attack start by the boss on One (her trash alive) | M | D5 | zg-marli-trash |
| ML4 | A spawn attacks a random target | ml:175-182 | 3091063 | the spawn's target is One or Two; RANDOM: Mar'li adds pick a random target (One + Two) | A spawn picks One or Two | wire: attack start by 15041 on player [ | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One; RANDOM step | M | = | zg-marli |
| ML5 | Spawn: Level Up 24312 every 3 s, level +1 (uncapped) | ml:363-396 | 1504131 -> 3091070 (stops at 99) | UnitLevel of a spawn rises | A spawn grows stronger every few seconds | lua: ml5 lv2 > lv1 (UnitLevel of the spawn) | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | D6 | zg-marli |
| ML6 | Poison Volley 24099, 10-20 s (first 15 s) | ml:214-224 | 1451036 | combat log | Poison volley hits the party | wire: start 24099 by 14510  | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML7 | Drain Life 24300, 20-50 s (first 30 s) | ml:225-234 | 1451037 | combat log | She drains life | wire: start 24300 by 14510  | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML8 | 1-4 eggs hatch every 20-30 s (first 20 s) | ml:235-250 | 1451039 -> 3091071-74 | spawn count rises | More spawn hatch | wire: seen 15041 hp count rises | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML9 | Aggrandir 24109 when absent, 10-20 s | ml:251-260 | 1451038 | aura on her | She grows with Aggrandir | wire: aura+ 14510 24109 | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML10 | Every 35 s to spider: yell -1309006, Spider Form 24084, damage +35 %, threat wiped | ml:310-327 | 1451042 -> 3091064 | yell, aura 24084 | She yells and turns into a spider | chat: make of me your avatar; wire: aura+ 14510 24084 | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli-spider |
| ML11 | Every 35 s back to troll: Transform Back 24085, own model, damage +1 % | ml:328-343 | 1451043 -> 3091065 | aura 24084 gone | She turns back to a troll | wire: aura- 14510 24084 | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli-spider |
| ML12 | Spider: Enveloping Webs 24110, then Charge 22911 on the top attacker 1 s later + threat wiped | ml:264-299 | 1451040 -> 3091066 | combat log | She webs a player and charges the top attacker | wire: start 24110 by 14510 ; start 22911 by 14510  | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli-spider |
| ML13 | A web hit drops that player's threat 100 % | ml:195-207 | 1451035 | `.list threat` | The webbed player is no longer on her threat list | chat: Threat list for (`.list threat`) | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli-spider |
| ML14 | Spider: Corrosive Poison 24111, 25-35 s (first 1 s) | ml:301-307 | 1451041 | combat log | Corrosive poison hits the tank | wire: start 24111 by 14510  | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli-spider |
| ML15 | Thrash 3391, 10-20 s (first 5 s) | ml:351-357 | 1451044 | combat log "gains 2 extra attacks through Thrash" (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks) | She swings extra times | combat: gains 2 extra attacks through Thrash | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |
| ML16 | Death: yell -1309008, slot 4 done, 24693 | ml:184-193 | 1451034, 1451001 | yell (309406), slot | She yells her death line, slot done | chat: Instance data 4 = 3; her death yell 309406 | One + tank bot Two (god, beside One); `premise = true`: Two near, boss attacks One | M | = | zg-marli |

## Thekal (TK) - part 2

Every row: G1 (no card before the generator reconciliation; header).

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| TK1 | Aggro of any of the three: its slot in progress, the zone, the other two on the same target | tk:125-130, 196-211, 381-388 | 1459933, 1134732, 1134832 -> 3091085 | G1; all three in combat | All three trolls attack One together | wire: attack start by 11347 on player [ ; attack start by 11348 on player [ ; chat: Instance data 6 = 1 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK2 | Fake death: emote -1309027, unselectable, no loot; the raiser Lor'Khan, else Zath, else Thekal; 7 s with a raiser, 15 s in all if that raiser is dead when it ends, 10 s with no raiser (tk:169-181) | tk:132-152, in:446-458 | 1459931, 1134731, 1134831 -> 3091080 | G1; emote "dies", unselectable | Each falls down as dead, no raise sound | chat: High Priest Thekal dies.; Zealot Lor'Khan dies. | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK3 | The fake corpse cannot be looted (CanBeLooted = really dead) | tk:121-124 | SET_LOOT_BLOCK 110 in 3091080 / 3091082 | G1; named gap: a loot click on a corpse aborts the run | - | - (a loot click on a corpse aborts the run) | - | U | = | - |
| TK4 | Raise: Resurrection 24173 cast 2 s before, emote -1309028, visual 20770, full health, selectable | tk:153-195, 234-260 | 3091084, 3091082 | G1; emote "is resurrected by a nearby ally!" | A dead one is resurrected | chat: is resurrected by a nearby ally | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK5 | Thekal's phase-1 death: every player within 200 yd in combat for 20 s | tk:337-349 | ZG3 delta: the core's set-combat-timer (about 4 rows, owner 2026-12-01) | G1; the 20 s combat timer is built in the rows as the C++; named gap: the zone's combat pulse puts the bot back in combat after `.combatstop`, so the fresh-bystander premise cannot be built; the card has no TK5 step (closed by reading) | Every player within 200 yd stays in combat for 20 s after Thekal's first death | trace: `combat_timer on 0 20000 1` once per member within 200 yd; card zg-lab-combat-timer-thekal | One + Two; Mago logged out before the kills; `premise = true`: the timer line | M | D8 | zg-thekal -- **M** (green on w1 and w2, 231 exe F7063FA9; reopened by): the `combat_timer` trace line (core bundle f20f95b48) replaces the closed-by-reading verdict; card `zg-lab-combat-timer-thekal` proves the 200 yd rule (One 204.5 yd none, Two one line); `was_in_combat 0` for a member out of combat inside 200 yd is **U** (owner’s dated OK 2026-12-03: a bot defect): the test construction needs a bot kept out of combat inside 200 yd and the zone pulse puts it back in combat; the code is the same on both worlds by reading (boss_thekal.cpp:337-349); the >200 yd half is M |
| TK6 | No raiser for 10 s: tiger, Tiger Form 24169, entry 14509, scale 2, damage +40 %, zealots despawned, the nearest player within 200 yd | tk:351-366, 390-407, 427-455 | 1459932 -> 3091081, 3091083 | G1; aura 24169, `.npc info` entry 14509 | Thekal becomes a tiger | chat: entry 14509; wire: aura+ 14509 24169 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; the three down within 10 s by `.damage`; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK7 | Phase-2 aggro yell -1309009 | tk:381-388 | 1459934 | G1; yell (309409) | Tiger yells its rage | chat: fill me with your RAGE | as TK6; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK8 | Mortal Cleave 22859, 15-20 s (first 4 s) | tk:457-466 | 1459937 | G1; combat log | Mortal cleave hits the tank | wire: start 22859 by 14599  | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK9 | Silence 22666 on a caster within 40 yd, 20-25 s, retry 2 s (first 9 s) | tk:467-476 | 1459938 (CONDITION_IS_CASTER 105) | G1; named gap "caster pick": the caster bot Mago silenced | The caster Mago is silenced | wire: start 22666 by 14599 at player- | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; the pick needs Mago as the only caster; named gap G1: no ai_name or events on the worlds yet | M | = (check) | zg-thekal |
| TK10 | Tiger: Charge 24408 on a moving unit 5-35 yd off (the selector picks the farthest), threat wiped, 15-22 s (first 12 s) | tk:71-106, 477-490 | 1459939 -> 3091086 | G1; Charge on the bot walking 20 yd off; named gap: the tiger chases the walking bot, so no moving unit stands 5-35 yd off and the card has no Charge step (closed by reading: no clause that cannot be observed) | The tiger charges a player who is running 5-35 yd off | trace: `cast_try by 14509 on <walker> 24408 ok` while a walker is 5-35 yd off | one tank + one walker 20 yd off (`.lab pace` or a companion walk loop, not built); `premise = true`: walker moving | P | D9 | zg-thekal-tiger -- **reopened as P**: needs the walker (2.4: `.lab pace <yd>` or a companion walk loop, cost M); the Charge step stays removed until then; Force Punch carries the castfail card instead; farthest selector: core UPC_FARTHEST + delta zg-thekal-charge-farthest applied on w1, card zg-lab-walk-thekal-farthest RED four runs (231/787: the tiger retargets and melees whoever it hates, no 21/24 yd moving pair ever stands when the Charge casts); **stays P, no fifth run**: the selector is proven by reading (spec `docs/spec-type36-farthest.md`, boundary 35.0 by reading, Opus GO of the delta); the way to make it M is a selector unit test (type 36 + UPC_FARTHEST on a GM pair, 230), only if the owner wants it |
| TK11 | Tiger: Frenzy 24185, 30 s | tk:497-503 | 1459940 | G1; aura | The tiger frenzies | wire: aura+ 14509 24185 | as TK6; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK12 | Tiger: Force Punch 24189, 16-21 s (first 4 s) | tk:505-511 | 1459941 | G1; combat log | The tiger force-punches | wire: start 24189 by 14509  | as TK6; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK13 | Tiger: Enrage 8269 below 11 % | tk:513-517 | 1459942 (HP 10) | G1; aura after `.damage` to 8 % | The tiger enrages at low health | wire: aura+ 14509 8269 after `.damage` to 8 percent | as TK6, `.damage` push; named gap G1: no ai_name or events on the worlds yet | M | D1 | zg-thekal-tiger |
| TK14 | Tiger: two Zulian Guardians 15068 kept up, checked every 10 s (first 25 s) | tk:409-420, 519-526 | 1459943 -> 3091087 | G1; 2 x 15068 in `.npc near` | Two guardians stand beside the tiger | wire: seen 15068 hp x2 | as TK6; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK15 | Real death: yell -1309010, slots 8, 7, 6 done, 24693 | tk:317-336 | 1459936, 1459901 | G1; yell (309410), slots | He yells his death line, three slots done | chat: Hakkar binds me no more; chat: Instance data 6 = 3 | as TK6; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal-tiger |
| TK16 | Reset: slot not started; Thekal's reset respawns the zealots, entry 14599, scale 1, own damage | tk:220-224, 296-315 | 1459935, 1459944, 1134737-38, 1134838-39 | G1; after a wipe `.npc info` entry 14599, zealots home | After a wipe Thekal and the zealots are home again | chat: entry 14599 (`.npc info`) | `.die` on One (god off); `premise = true`: god back on; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK17 | Lor'Khan: Lightning Shield 25020, 61 s (first 1 s) | tk:583-589 | 1134733 | G1; aura | Lor'Khan wears a lightning shield | wire: aura+ 11347 25020 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK18 | Lor'Khan: Bloodlust 24185 on himself, 20-28 s (first 16 s) | tk:591-597 | 1134734 | G1; aura on a zealot | Lor'Khan casts Bloodlust | wire: start 24185 by 11347 at 11347  | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK19 | Lor'Khan: Greater Heal 24208 on himself below 50 %, else the lowest-HP friend within 100 yd with 9500 missing, 12 s (first 32 s) | tk:599-615 | 1134735 | G1; combat log after `.damage` | Lor'Khan heals | chat: Zealot Lor'Khan hp lowered by `.damage`; wire: start 24208 by 11347  | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK20 | Lor'Khan: Disarm 22691, 15-25 s (first 6 s) | tk:617-623 | 1134736 | G1; aura on One | One is disarmed | wire: aura+ player 22691; wire: start 22691 by 11347  | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK21 | Zath: Sweeping Strikes 18765, 22-26 s (first 13 s) | tk:681-687 | 1134833 | G1; aura | Zath's weapons sweep | wire: aura+ 11348 18765 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK22 | Zath: Sinister Strike 15667, 8-16 s (first 8 s) | tk:689-695 | 1134834 | G1; combat log | Zath strikes the tank | wire: start 15667 by 11348  | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK23 | Zath: Gouge 24698 + his threat on the victim -100 %, 17-27 s (first 25 s) | tk:697-707 | 1134835 | G1; aura, `.list threat` | One is gouged, Zath's threat on him drops | wire: aura+ player 24698; chat: Threat list for | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK24 | Zath: Kick 15614 on a casting victim, 15-25 s (first 18 s) | tk:709-718 | 1134836 | G1; needs Zath's victim mid-cast | - | - (needs Zath's victim mid-cast) | - | U | = | - |
| TK25 | Zath: Blind 21060, 10-20 s (first 5 s) | tk:720-726 | 1134837 | G1; aura | One is blinded | wire: aura+ player 21060 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |
| TK26 | Zealot slots: aggro 7 / 8 in progress, reset not started | tk:125-130, 220-224 | 1134732, 1134832, 1134737-38, 1134838-39 | G1; slots 7, 8 | The zealot slots show in progress, reset not started | chat: Instance data 7 = 1; chat: Instance data 8 = 1 | One + caster bot Mago (god, beside One); `premise = true`: Mago near, out of combat before the pull; named gap G1: no ai_name or events on the worlds yet | M | = | zg-thekal |

## Arlokk (AR) - part 2

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| AR1 | Gong of Bethekk 180526: blocked while Arlokk is done or in progress; else slot 1 in progress and her summon (base event 9066) | go:9-20 | event_scripts 9066 (10309004 stops it) | Arlokk arrives on the first use; a second use brings nothing | Arlokk appears when the gong is struck; a second strike brings nothing | wire: seen 14515 hp after the first use; none after the second | One uses the gong by a GO click, Two near; `premise = true`: Arlokk arrives | M | D10 | zg-arlokk |
| AR2 | Aggro: yell -1309011, the zone, forcefield 180497 up | ar:123-129 | 1451501 | yell (309301), `.gobject near` 180497 state | She yells, a barrier rises | chat: calls upon your might; wire: go~ 180497 state | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk |
| AR3 | Home: slot 1 not started unless done, field down, gong respawned, she despawns | ar:131-143 | 1451502 | gong back, no 14515 after the wipe | After a wipe the gong is back and she is gone | wire: go~ 180526 back; gone 14515 | `.die` on One (god off); `premise = true`: god back on | M | = | zg-arlokk |
| AR4 | Reset: selectable, stats, scale 1.0, no panthers counted | ar:96-121 | 1451531-32 -> 3091010 | part of AR3 | - | - (part of AR3) | - | E | = | - |
| AR5 | Troll: Shadow Word: Pain 24212, 15 s (first 8 s) | ar:202-212 | 1451533 | combat log | Shadow pain hits a player | wire: start 24212 by 14515  | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk |
| AR6 | Troll: Backstab 15582, 6-12 s (first 6 s) | ar:213-222 | 1451534 | needs her behind the victim | - | - (needs her behind the victim) | - | U | = | - |
| AR7 | Mark of Arlokk 24210 on a random player, 15 s (first 35 s), yell -1309012, the old mark off | ar:223-248 | 1451535 -> 3091011-12 | yell "Feast on $n", aura on that player; RANDOM: the marked player is random | A random player is marked and she yells | chat: Feast on; wire: aura+ player 24210 | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One; RANDOM step | M | = | zg-arlokk |
| AR8 | Two Zulian Prowlers 15101 every 5 s at two fixed points, 30 alive (the count goes down at a prowler's death, ar:397-401), on the marked player, else a random one, else evade | ar:162-195, 291-300 | 1451537 -> 3091020-21 (slot 13) | 15101 count and target; RANDOM: with no mark the panther's target is random | Panthers keep coming two at a time | wire: seen 15101 hp, attack start by 15101 on player [ | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One; RANDOM step with no mark | M | = (check) | zg-arlokk |
| AR9 | Prowler: Sneak 22766, every 2 s onto the marked player, Thrash; removed without Arlokk; its death counts down | ar:368-439 | 1510131-34 -> 3091030 | prowler's target; no 15101 after her death | A prowler sneaks to the marked player | wire: start 22766 by 15101 ; no 15101 after her death | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk |
| AR10 | Vanish at 35 s for 35-50 s: unselectable, out of sight, threat wiped | ar:306-330 | 1451536 -> 3091013-17 | Arlokk unselectable, no swings | Arlokk vanishes, unselectable | lua: ar10 v33=yes / v38=no (not selectable) | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One; past 35 s | M | = | zg-arlokk-vanish |
| AR11 | Return: Panther Form 24190, scale 1.7, damage x1.35, Ambush on a random player | ar:330-350 | 3091018 | aura 24190, the Backstab 15582 line (ar:337); RANDOM: the ambushed player is random | She returns as a panther and ambushes a player | wire: aura+ 14515 24190; start 15582 by 14515  | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One; RANDOM step | M | = | zg-arlokk-vanish |
| AR12 | Troll again 45 s later (damage x1.35 kept, spec Q6); the next vanish 75 s after the ambush | ar:350-363 | 3091018 (+45, +75) -> 3091019 | aura 24190 gone | She turns back into a troll | wire: aura- 14515 24190 | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR13 | Panther: Thrash, 5-9 s | ar:249-256 | 1451538 | combat log "gains 2 extra attacks through Thrash" (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks) | She swings extra times | combat: gains 2 extra attacks through Thrash | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR14 | Panther: Ravage 24213, 16 s (first 15 s) | ar:257-265 | 1451539 | combat log | Ravage hits | wire: start 24213 by 14515  | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR15 | Panther: Gouge 12540 + threat -80 %, 17-27 s (first 14 s) | ar:266-278 | 1451540 | aura, `.list threat` | A player is gouged | wire: start 12540 by 14515 ; chat: Threat list for | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR16 | Panther: Whirlwind 15589, 16 s (first 4 s) | ar:279-289 | 1451541 | combat log | A whirlwind spins | wire: start 15589 by 14515  | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR17 | Death: yell -1309013, slot 1 done, field down, 24693 | ar:145-160 | 1451503 | yell (309302), slot, 180497 state | She yells her death line, barrier gone | chat: free of the Soulflayer; chat: Instance data 1 = 3 | One + Two (a second candidate for the mark); `premise = true`: Two near, Arlokk attacks One | M | = | zg-arlokk-vanish |
| AR18 | Aggro writes no slot: a pull without the gong leaves slot 1 at 0 (MD2) | ar:123-129 | 1451501 (same) | no consumer | - | - (no consumer) | - | E | = | - |

## Renataki (RN) - part 2

Every row: G1 (header). He stands only under the Edge of Madness event 31, so his card runs ALONE on the world.

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| RN1 | Reset: sword display 31818, timers | rn:56-72 | 1508431, 1508439 | G1; a visual | - | - (a visual only) | - | E | = | - |
| RN2 | Red lightning 24240 once at spawn | rn:81-85 | 1508431, 1508439 | G1; a visual | - | - (a visual only) | - | E | = | - |
| RN3 | Vanish 30-42 s (first 28-32 s): invisible, unselectable, threat wiped | rn:117-125 | 1508433 -> 3091040 | G1; Renataki unselectable | Renataki turns invisible and cannot be selected | lua: Renataki unselectable (UnitExists nil) | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One; named gap G1 | M | D11 | zg-renataki |
| RN4 | 20 s later: Ambush 24337 on a random player (ASSERT on none, MD3) | rn:93-108 | 3091040 (+20) | G1; Ambush line; RANDOM: the ambushed player is random | He ambushes a random player 20 s later | wire: start 24337 by 15084 at player [ | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One; RANDOM step; named gap G1 | M | = | zg-renataki |
| RN5 | Gouge 24698 on the zone, 9-11 s | rn:110-115 | 1508434 | G1; aura | One is gouged | wire: aura+ player 24698 | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One; named gap G1 | M | = | zg-renataki |
| RN6 | Aggro swap: a random attacker not on top, threat -50 %, 7-20 s (first 15-25 s) | rn:127-141 | 1508435 | G1; `.list threat` with the bot Two | He turns on Two and his threat drops | chat: Threat list for (`.list threat`) | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One; named gap G1 | M | = | zg-renataki |
| RN7 | Thousand Blades 24649, 7-12 s (first 4-8 s) | rn:143-148 | 1508436 | G1; combat log | Thousand blades cut the tank | wire: start 24649 by 15084  | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One; named gap G1 | M | = | zg-renataki |
| RN8 | Thrash on a third of the swings | rn:150-151 | 1508437 | a wire burst of 3 or more `melee by 15084` lines in one tick (Thrash 3391 is cast triggered with no visual: no execute log, no wire line) | - | - (Thrash 3391 is triggered, no execute log line) | - | U | = | zg-renataki |
| RN9 | Enrage 8269 below 30 % | rn:90-91 | 1508432 (HP 29) | G1; aura after `.damage` to 25 % | He enrages at low health | wire: aura+ 15084 8269 after `.damage` to 25 percent | One + Two, ALONE on the world (event 31 clock); `.event start 31`, boss summoned at the brazier; `premise = true`: Two near, boss attacks One, `.damage` push; named gap G1 | M | D1 | zg-renataki |
| RN10 | Death: out of vanish | rn:74-77 | (check) | G1; no consumer | - | - (no consumer) | - | E | = | - |

## Edge of Madness (EM) - part 2

The game-event clock is global: every card that starts or reads events 29-32 runs ALONE on the world.

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| EM1 | Instance create with no event 29-32 active: event 29 force-started | in:39-65 | map_player_script 3091001 | `.event` lists 29 after entering with none active | Entering with no madness event starts the first | chat: Hgameevent:29 in the `.event` list | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first | M | D12 | zg-edge-of-madness |
| EM2 | The same: events 30-32 disabled in memory until restart | in:55-63 | ZG3 delta: three steps in 3091001 with command 53 mode 1 (zg-core1, owner 2026-12-01) | `.event` after a fresh entry with no madness event active: 29 active, 30-32 not | The other madness events stay off after entering | chat: Hgameevent:29 listed, 30-32 not (`.event` after a fresh entry) | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first | M | D12 | zg-edge-of-madness |
| EM3 | A tablet: Alchemy 300 and Mojo Madness 24266 unknown -> the recipe learned | bt:87-100 | gossip_scripts 309500 | the spell known after the gossip (`.setskill 171 300` in Setup) | A tablet teaches Mojo Madness | chat: Gurubashi Mojo Madness / lua: mojo=1 | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first; `.setskill 171 300` | M | D13 | zg-edge-of-madness |
| EM4 | A tablet's gossip text follows the active event (Gri'lek 7669/7643, Hazza'rah 7675/7670, Renataki 7673/7672, Wushoolay 7682/7674) | bt:100-149 | gossip_menu 309501-309504, GO data3 | the gossip text under event 31 | The tablet shows the active boss's text | chat: gossip text under event 31 | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first | M | = | zg-edge-of-madness |
| EM5 | Brazier trigger: 12 lightnings 180252 a second for ticks 0-3, then 4 a second, gone after 24 ticks | bt:14-70 | 987800 3099001-04 | no 987800 in `.npc near` 26 s after it spawns | Lightning storms from the brazier for 24 s, then stops | wire: gone 987800 26 s after spawn | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first | M | = | zg-edge-of-madness |
| EM6 | Slot 10 (random boss) from the active event; at create by game day / 14 % 3 | in:232-247, 398-405, 421-429 | none | the tablet falls back to GetData(TYPE_RANDOM_BOSS) (bt:98), but event-driven text decides first, so no card reads it | - | - (no reader, event text decides first) | - | E | = | - |
| EM7 | A madness boss (15082-15085) dead: slot 10 done | in:407-412 | none | no reader (dead) | - | - (no reader) | - | E | = | - |
| EM8 | Nightmare Illusion 15163 dead: despawned after 3 s, 4-day respawn | in:413-419 | 1516331 | Hazza'rah's illusion gone 3 s after its death (event 30) | Hazza'rah's illusion vanishes 3 s after dying | wire: gone 15163 3 s after hp- 15163 0/ | One alone, no event 29-32 active; ALONE on the world (event clock); `premise = true`: the event state read first; `.event start 30` | M | = | zg-edge-of-madness |
| EM9 | Gri'lek 15082: base EventAI (Avatar 24646 + swap, Ground Tremor 6524); C++ not registered | gl, ld:19, 50 | base | not module | - | - (base EventAI, not the module) | - | E | = | - |
| EM10 | Hazza'rah 15083: base EventAI (Mana Burn 26046, Sleep 24664 + threat wipe, 3 illusions); C++ not registered | hz, ld:21, 52 | base | not module | - | - (base EventAI, not the module) | - | E | = | - |
| EM11 | Wushoolay 15085: base EventAI (Lightning Cloud 25033, Lightning Wave 24819); C++ not registered | wu, ld:27, 58 | base | not module | - | - (base EventAI, not the module) | - | E | = | - |
| EM12 | SpawnRandomBoss returns at once | in:431-444 | none | dead (MD7) | - | - (dead code (returns at once)) | - | E | = | - |

## Gahz'ranka (GZ) - part 2

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| GZ1 | Mudskunk Lure (event 9104) with slot 12 not started: shake 12816 on the player, slot 12 in progress, Gahz'ranka respawned | in:465-491 | event_scripts 9104 | 15114 in `.npc near` after the lure (`.additem` the lure) | Using the lure at the pool brings Gahz'ranka | wire: seen 15114 hp after the lure | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ2 | Spawn: slot 12 not in progress -> gone (3-day respawn); in progress -> walks to the shore, home there | gz:83-112 | 1511401-03 | no 15114 before the lure | No Gahz'ranka at the pool before the lure | lua: gz2 seen=no / gz2 home=yes | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ3 | Reset not started unless done, aggro in progress, death done | gz:63-81 | 1511404-06 | slot 12 | Slot 12 follows the fight | chat: Instance data 12 = 1 / 3 | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ4 | Frost Breath 16099, 8-20 s (first 8 s) | gz:114-125 | 1511411 | combat log | Frost breath hits | wire: start 16099 by 15114  | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ5 | Massive Geyser 22421 on a random attacker + threat wiped, 16-24 s (first 25 s) | gz:126-140 | 1511412 | combat log | A geyser blasts a player | wire: start 22421 by 15114  | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ6 | Slam 24326, 12-20 s (first 17 s) | gz:141-151 | 1511413 | combat log | Slam hits the tank | wire: start 24326 by 15114  | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |
| GZ7 | A second lure (slot 12 in progress or done) does nothing | in:465-470 | 9104 condition 10309041 | no second 15114 | A second lure brings nothing | wire: seen 15114 hp once only | One alone, `.additem` the Mudskunk Lure, at the pool; `premise = true`: slot read first | M | = | zg-gahzranka |

## Mandokir (MD) - part 3

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| MD1 | Vilebranch Speaker 11391 alive: pacified, unselectable, immune, home on the ledge; dead: free, home -12195 -1948 130 | md:207-229 | 1138201 -> 3090009-10 | `.npc info` flags before / after the Speaker's death | The Speaker alive: Mandokir stands pacified; dead: he is free | chat: `.npc info` flags before and after the Speaker's hp- 11391 0/ | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-mandokir |
| MD2 | The pull: a non-GM player in sight within 40 yd, only when free | md:358-376 | 1138238 | in combat as One walks in | He attacks as One walks into sight | wire: attack start by 11382 on player [ | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-mandokir |
| MD3 | Reset: level 63, mount 23243, Ohgan gone, slot 5 not started, spirits gone | md:98-136 | 1138202-03, 1138205, 1138232, 1138240 | UnitLevel 63 and mounted after a wipe | After a wipe he is level 63 and mounted again | lua: UnitLevel 63 and mounted | `.die` on One (god off); `premise = true`: god back on | M | = | zg-mandokir |
| MD4 | Aggro: say -1309015, the zone, 19 Chained Spirits 15117 at fixed points | md:36-57, 178-185 | 1138204, 1138231 -> 3091100 | yell (309303), 19 x 15117 | He yells and nineteen spirits stand around | chat: yell 309303; wire: seen 15117 hp x19 | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-mandokir |
| MD5 | Dismount, Ohgan 14988 on his victim | md:187-205 | 1138204 | 14988 in `.npc near` | He dismounts and Ohgan arrives | wire: seen 14988 hp after the dismount | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-mandokir |
| MD6 | Ohgan done: Enrage 24318 + emote -1309024 | md:187-205 | 1138206 | aura + emote after Ohgan's death | Ohgan dies and Mandokir enrages | chat: goes into a rage after seeing his raptor fall in battle!; wire: aura+ 11382 24318 | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-ohgan |
| MD7 | A player killed: Level Up 24312, level +1, the corpse kept for a spirit, SAY_DING_KILL, 1 in 3 Jin'do's GRATS | md:146-176 | 1138207-10 -> 3090012 | "DING!", UnitLevel +1 after the bot Two dies | A killed player is raised a level, Mandokir says DING | chat: DING!; lua: UnitLevel +1 after Two dies | One + Two killed by Mandokir (not released); `premise = true`: Two dead | M | = | zg-mandokir-spirits |
| MD8 | Watch 24314 on a random player not on top, 20 s (first 33 s), SAY_WATCH + whisper; the charge pushed to at least 9 s | md:465-493 | 1138233 -> 3091102 | yell names the watched player; One is the only non-top candidate, not RANDOM | He yells a name: that player is watched | chat: I'm watching you! | One + Two (Two tanks, One the only non-top candidate); `premise = true`: Two near | M | = | zg-mandokir-watch |
| MD9 | Watch end: the watched player moved over 2 yd (8 under fear) or gained 500 threat -> threat +2000, Decapitate 24315 within 40 yd, else killed | md:231-282, 378-392, 495-538 | 1138234 -> 3091103, aura event 24314 -> 3091104 (condition 69) | One dies after walking in the Watch, lives standing still | The watched player who moves is decapitated | wire: start 24315 by 11382 ; One dies after walking, lives standing | as MD8 | M | D14 | zg-mandokir-watch |
| MD10 | Charge 24408 on the farthest 8-40 yd, 30-35 s (first 15 s), else 5-10 s; Fear 19134 when the charge ended within 4 yd, 24 s | md:540-621 | 1138235 -> 3091105 | Charge on the bot Mago 30 yd off | He charges a far player and fears | wire: start 24408 by 11382 at player-; start 19134 by 11382  | One + Mago 30 yd off; `premise = true`: Mago near | M | D9 | zg-mandokir |
| MD11 | Whirlwind 13736, 18 s (first 20 s), 3 s cooldown | md:623-637 | 1138236 | combat log | A whirlwind spins | wire: start 13736 by 11382  | One + Two + Mago (Two tanks); `premise = true`: bots near, Speaker killed by `.damage` | M | = | zg-mandokir |
| MD12 | Mortal Strike 16856 on a victim below 50 %, 15 s | md:639-653 | 1138237 | combat log after the tank bot is under 50 % | Mortal strike hits a wounded tank | wire: start 16856 by 11382  | Two tank under 50 percent; `premise = true`: Two near | M | = | zg-mandokir |
| MD13 | A corpse: whisper, the nearest ready spirit walks to it | md:407-447, 665-700 | 1138239 -> 3091106, 3091108 | whisper "I am released through you! Avenge me!" | A spirit whispers over a fallen player | chat: I am released through you! Avenge me! | One + Two killed by Mandokir; `premise = true`: Two dead | M | = | zg-mandokir-spirits |
| MD14 | 2.5 s after arriving: Revive 24341 if still a corpse and no rez pending, else the spirit gone | md:700-750 | 1511731 -> 3091107 | the bot alive again, the spirit gone | The fallen player is revived, the spirit leaves | wire: spell 24341 by 15117 ; gone 15117 | as MD13 | M | = | zg-mandokir-spirits |
| MD15 | Script event 1 calls KilledUnit (the Ohgan seam) | md:138-144 | 3090002 | covered by OG5 | - | - (covered by OG5) | - | E | = | - |

## Ohgan (OG) - part 3

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| OG1 | Out of combat: attacks Mandokir's victim | oh:57-77 | 1498806 -> 3090004 | Ohgan's target = Mandokir's | Ohgan attacks Mandokir's victim | lua: og1 tt=Two (Ohgan target = Mandokir target) | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen | M | D15 | zg-ohgan |
| OG2 | Sunder Armor 24317, 10-15 s (first 5 s) | oh:79-90 | 1498803 | aura on the victim | The victim's armor is sundered | wire: aura+ player 24317 | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen | M | = | zg-ohgan |
| OG3 | Thrash, 5-9 s | oh:91-100 | 1498804 | combat log "gains 2 extra attacks through Thrash" (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks) | Ohgan swings extra times | combat: gains 2 extra attacks through Thrash | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen | M | = | zg-ohgan |
| OG4 | Execute 7160 on a victim below 20 %, 10 s | oh:101-120 | 1498805 (HP 19) | combat log after the victim is under 20 %; on w2 the C++ Execute is dead after the first second (MD12): expect_fail on w2 only until it is fixed | Ohgan executes a wounded victim | wire: start 7160 by 14988 ; expect_fail on w2 until MD12 is fixed | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen; the victim under 20 percent | M | D1 + MD12 | zg-ohgan |
| OG5 | A player killed by Ohgan: the Mandokir nearest that player (100 yd) gets KilledUnit | oh:41-53 | 1498801 -> 3090002 | Mandokir's "DING!" after Ohgan kills the bot | Mandokir says DING after Ohgan kills a bot | chat: DING! | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen; Two killed by Ohgan | M | D16 | zg-ohgan |
| OG6 | Death: slot 5 done | oh:35-39 | 1498802 | slot 5 | Slot 5 done after Ohgan dies | chat: Instance data 5 = 3 | One + Two (Two tanks); Mandokir pulled, Ohgan up; `premise = true`: Two near, Ohgan seen | M | = | zg-ohgan |

## Jin'do (JD) - part 3

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| JD1 | Aggro: say 10449, slot 11 in progress | jd:153-158 | 1138001 | say, slot | He says his line, slot started | chat: Welcome to the great show, friends. Step right up to die!; chat: Instance data 11 = 1 | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD2 | Reset: timers, totems, wards and Shades gone, slot 11 not started | jd:78-96, 111-128 | 1138005, 1138036 -> 3090008, 3091090 | no 15112 / ward / 14986 after a wipe | After a wipe no totem, ward or shade remains | wire: gone 15112; gone 14986 | `.die` on One (god off); `premise = true`: god back on | M | = | zg-jindo |
| JD3 | Death: slot 11 done, summons gone | jd:146-151 | 1138006, 1138037 | slot, summons gone | Slot 11 done, summons gone | chat: Instance data 11 = 3 | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD4 | Hex 17172 on the victim, 20-60 s (first 20-50 s): threat stored, -100 %; restored when it ends | jd:130-144, 228-234, in:355-376 | 1138033-34, aura event 17172 -> 3091091 | `.list threat` before / during / after; the victim of the moment, not RANDOM | The victim is hexed and has no threat for a while | wire: aura+ player 17172; chat: Threat list for | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD5 | Delusions of Jin'do 24306 on a random player, 3-9 s | jd:236-250 | 1138002 | aura on One | A player is deluded | wire: aura+ player 24306 | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD6 | Shade 24308 on the deluded player, 7-8 s; the Shade attacks him, the others put on its list | jd:97-110, 252-261 | 1138003-04 -> 3090007 | 14986 in `.npc near`, its target | A shade appears and attacks the deluded | wire: seen 14986 hp; its target is One | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD7 | Banish 24466 on a random player, 15-35 s | jd:263-273 | 1138035 | aura on One | A player is banished | wire: aura+ player 24466 | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD8 | Powerful Healing Ward 24309 when none within 200 yd, 20-30 s | jd:216-226 | 1138032 | the ward in `.npc near` | A healing ward is placed | wire: seen 14987 hp | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD9 | Brain Wash Totem 24262 only with 2 or more on his list, 10-30 s | jd:172-180 | 1138031 -> 3091094 | 15112 in `.npc near` (One + Two); a timer, not RANDOM | A brain wash totem appears with two on his list | wire: seen 15112 hp | One + Two (two on his list); `premise = true`: Two near, Jin'do attacks One; a timer, not RANDOM | M | = | zg-jindo-totem |
| JD10 | Totem: rooted, Brain Wash 24261 on a random player not hexed; his threat stored and restored | jd:182-214, 280-348 | 1511231-32 -> 3091092-95 | aura 24261 on One or Two (also: avoidance aura 23198 on the totem, jd:298; it vanishes with no hostile target or no instance, jd:305-309); RANDOM: the brainwashed player is random | A random player is brain-washed | wire: aura+ player 24261 | One + Two (two on his list); `premise = true`: Two near, Jin'do attacks One; RANDOM step | M | = | zg-jindo-totem |
| JD11 | DoSummonSkeleton, never called | jd:160-165 | none | dead (MD8) | - | - (dead code, never called) | - | E | = | - |
| JD12 | Shade: Invisible 24307 | sj:32-50 | 1498601-03 | aura on 14986 | The shade is invisible | wire: aura+ 14986 24307 | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |
| JD13 | Shade: damage from attackers without Delusions zeroed | sj:50-60 | none (check) | needs a second attacker without Delusions | - | - (needs a second attacker without Delusions) | - | U | = (check) | - |
| JD14 | Shade: a hexed victim's threat -100 % | sj:60-68 | 1498604 | needs the Shade's victim hexed at once | - | - (needs the Shade's victim hexed at once) | - | U | = | - |
| JD15 | Shade: Shadow Shock 24458 every 2 s | sj:68-75 | 1498605 | combat log | The shade shocks | wire: start 24458 by 14986  | One alone at Jin'do (`.go creature`); `premise = true`: Jin'do attacks One | M | = | zg-jindo |

## Hakkar (HK) - part 3

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| HK1 | Aggro: slot 9 in progress, yell -1309020 | hk:123-130 | 1483432 | yell (309402), slot | He yells, slot started | chat: yell 309402; chat: Instance data 9 = 1 | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | = | zg-hakkar |
| HK2 | Reset: slot 9 not started | hk:101-121 | 1483431, 1483444 | slot 9 after a wipe | After a wipe slot 9 is not started | chat: Instance data 9 = 0 | `.die` on One (god off); `premise = true`: god back on | M | = | zg-hakkar |
| HK3 | Death: slot 9 done | hk:132-136 | 1483433 | slot 9 | Slot 9 done at his death | chat: Instance data 9 = 3 | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | = | zg-hakkar |
| HK4 | Height leash: z above 57.28 or below 45.8 evades | hk:144-148 | 1483434 | no route out of the band | - | - (no route out of the z band) | - | E | = | - |
| HK5 | Blood Siphon 24324, 90 s (first 90 s) | hk:179-186 | 1483436 | combat log at 90 s | Blood Siphon at 90 s | wire: start 24324 by 14834  | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK6 | Corrupted Blood 24328 on a random attacker, 14-16 s (first 15 s) | hk:188-199 | 1483437 | aura on One | A random attacker has corrupted blood | wire: spell 24328 by 14834  | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK7 | Cause Insanity 24327 on the victim, 20-25 s (first 17 s); his threat stored, restored 4 s after the mind control ends | hk:150-173, 201-218 | 1483435 -> 3091050, aura event 24327 -> 3091051 | the mind control needs a second player to hit and its end is not readable with One alone; RANDOM | - | - (the mind control needs a second player to hit, its end is not readable with One) | - | U | = | - |
| HK8 | Berserk 27680 after 10 min | hk:220-228 | 1483438 | a 10-min wait no run affords | - | - (a 10-min wait no run affords) | - | E | = | - |
| HK9 | Aspect of Jeklik 24687, 10-14 s (first 4 s), while slot 2 not done | hk:230-240 | 1483439 | combat log | Jeklik's aspect strikes | wire: start 24687 by 14834  | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK10 | Aspect of Venoxis 24688, 8 s (first 7 s), while slot 3 not done | hk:242-252 | 1483440 | combat log | Venoxis's aspect strikes | wire: start 24688 by 14834  | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK11 | Aspect of Mar'li 24686, 10 s (first 12 s), while slot 4 not done | hk:254-264 | 1483441 | combat log | Mar'li's aspect strikes | wire: start 24686 by 14834  | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK12 | Aspect of Thekal 24689 on himself, 15 s (first 8 s), while slot 6 not done | hk:266-276 | 1483442 | aura on him | Thekal's aspect on himself | wire: aura+ 14834 24689 | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK13 | Aspect of Arlokk 24690 on himself, 10-15 s (first 18 s), while slot 1 not done | hk:278-288 | 1483443 | aura on him | Arlokk's aspect on himself | wire: aura+ 14834 24690 | One + Two (Two tanks, Cause Insanity takes the victim); all priests alive (fresh instance); `premise = true`: Two near | M | D20 | zg-hakkar |
| HK14 | No aspect once its priest is done | hk:231, 243, 255, 267, 279 | 1483439-43 slot conditions | no aspect lines with slots 1-4, 6 set done (`.debug instancedata`) | No aspect once its priest is done | wire: no start 24686-24690 by 14834 (slots 1-4, 6 set done) | slots set done by `.debug instancedata`, Hakkar respawned; `premise = true`: slots read first | M | = | zg-hakkar-aspects |

## Trash (T) - parts 1 and 2

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Berserker: the zone at aggro | tr:112-115 | 1135211 | the pack in combat | The berserker pack attacks together | wire: attack start by 11352 on player [ | One alone, `.go` a trash pack; `premise = true`: the unit attacks One | M | = | zg-berserker |
| T2 | Berserker: Knock Away 11130 + threat wiped, 10 s | tr:122-131 | 1135212 | combat log | A knock-away hits | wire: start 11130 by 11352  | One alone, `.go` a trash pack; `premise = true`: the unit attacks One | M | = | zg-berserker |
| T3 | Berserker: Thunderclap 15588, 14-16 s (first 5 s) | tr:133-139 | 1135213 | combat log | Thunderclap hits | wire: start 15588 by 11352  | One alone, `.go` a trash pack; `premise = true`: the unit attacks One | M | = | zg-berserker |
| T4 | Berserker: Intimidating Roar 16508 + threat wiped, 25-30 s (first 15 s) | tr:141-150 | 1135214 | aura on One | One is intimidated by a roar | wire: aura+ player 16508 | One alone, `.go` a trash pack; `premise = true`: the unit attacks One | M | = | zg-berserker |
| T5 | Berserker: Enrage 8269 below 50 % | tr:152-156 | 1135215 (HP 49) | aura after `.damage` to 45 % | The berserker enrages when wounded | wire: aura+ 11352 8269 after `.damage` to 45 percent | One alone, `.go` a trash pack; `premise = true`: the unit attacks One, `.damage` push | M | D1 | zg-berserker |
| T6 | Witch Doctor: Malefice 24053 on the farthest at 10-20 yd, 20-40 s (first 5 s) | tr:209-218 | 1183101 | aura on the player 15 yd out | A player 15 yd out is cursed | wire: aura+ player 24053 | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | D17 | zg-witch-doctor |
| T7 | Witch Doctor: four Jungle Toads 15010 at the farthest at 10-20 yd, 10-40 s (first 15 s) | tr:220-230 | 1183103 | 4 x 15010 in `.npc near` | Four toads appear | wire: seen 15010 hp x4 | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | D17 | zg-witch-doctor |
| T8 | The nearest toad within 40 yd freed (24065, gone) every 1 s | tr:232-242 | 1183104 | toads gone one by one | The toads vanish one by one | wire: gone 15010 | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | = | zg-witch-doctor |
| T9 | Witch Doctor: Shadow Shock 17289 on the farthest at 10-20 yd, 5-20 s (first 4 s) | tr:244-253 | 1183102 | combat log | A shadow shock hits a player | wire: start 17289 by 11831  | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | D17 | zg-witch-doctor |
| T10 | Witch Doctor death: a Voodoo Spirit 15009 on the killer | tr:258-261 | 1183105 | 15009 in `.npc near` | A voodoo spirit appears when the doctor dies | wire: seen 15009 hp | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | = | zg-witch-doctor |
| T11 | Voodoo Spirit: unselectable; within 5 yd its victim casts 24050 and it is gone | tr:270-295 | 1500901-02 | combat log 24050 | The spirit casts on the killer and vanishes | wire: spell 24050 by player | One 15 yd out + Two tanks (witch doctor); `premise = true`: Two near | M | = | zg-witch-doctor |
| T12 | Bat Rider: Demoralizing Shout 23511 at aggro | br:41-45 | 1475011 | aura on One | A shout demoralizes One | combat: afflicted by Demoralizing Shout | One alone, `.go` a bat rider; `premise = true`: it attacks One | M | = | zg-bat-rider |
| T13 | Bat Rider below 40 %: one of two emotes, fear immune, Unstable Concoction 24024 | br:52-61 | 1475012 (HP 39) | emote, combat log | The rider emotes and throws a concoction below 40 percent | chat: rider emote; wire: start 24024 by 14750  | One alone, `.go` a bat rider; `premise = true`: it attacks One, `.damage` push | M | D1 | zg-bat-rider |
| T14 | Bat Rider: Battle Command 5115, 25 s (first 8 s) | br:63-70 | 1475013 | aura | Battle command is cast | wire: aura+ 14750 5115 | One alone, `.go` a bat rider; `premise = true`: it attacks One | M | = | zg-bat-rider |
| T15 | Bat Rider: Infected Bite 16128, 15 s (first 6.5 s) | br:71-78 | 1475014 | aura on One | One is bitten by infection | wire: aura+ player 16128 | One alone, `.go` a bat rider; `premise = true`: it attacks One | M | = | zg-bat-rider |
| T16 | Bat Rider: Thrash, 6 s | br:79-85 | 1475015 | combat log "gains 2 extra attacks through Thrash" (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks) | The rider swings extra times | combat: gains 2 extra attacks through Thrash | One alone, `.go` a bat rider; `premise = true`: it attacks One | M | = | zg-bat-rider |
| T17 | Axe Thrower: script not registered | tr:16-79, 362-367 | - | base | - | - (script not registered) | - | E | = | - |
| T18 | Son of Hakkar: script not registered | tr:302-352, 377-382 | - | base | - | - (script not registered) | - | E | = | - |

## Hoodoo piles (PL) - part 3

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| PL1 | A pile used within 5 yd, not yet active: a 2-in-3 roll; on success a Gurubashi 15047 for 20 s, rooted | pd:15-21 | gameobject_scripts (17 piles) -> 3091110-11 | 15047 in `.npc near` after a use; RANDOM: the 66 % roll | A Gurubashi rises from the pile for a short time | wire: seen 15047 hp after a use | One + Two; `.go` a pile, a troll pack within 45 yd for PL3; `premise = true`: pile used within 5 yd; RANDOM step (66 percent roll), several uses | M | D19 | zg-piles |
| PL2 | Other live non-GM players within 60 yd in sight: threat on them, Will of Hakkar 24178 on the user, it attacks one of them | pd:23-46 | 3091111-13 | with the bot Two near: 24178 on One, 15047 on Two | Will of Hakkar is cast on One and the Gurubashi attacks Two | wire: aura+ player 24178; wire: attack start by 15047 on player [ | One + Two; `.go` a pile, a troll pack within 45 yd for PL3; `premise = true`: pile used within 5 yd, Two near | M | D19 | zg-piles |
| PL3 | Alone: a hostile troll from the list within 45 yd, the faction swap, 24178 | pd:47-93 | 3091114-15 | 15047 attacks the troll | The Gurubashi attacks a nearby troll | wire: attack start by 15047 on a troll | One alone, a troll pack within 45 yd | M | = | zg-piles |
| PL4 | A GM is not counted among the others | pd:23-30 | ZG4 delta: a player-state condition (2026-12-01) | a GM using the pile is not counted | A GM user does not count as another player | wire: no aura+ 24178 on the GM user | GM using the pile; `premise = true`: GM on | M | D19 | zg-piles |
| PL5 | One use per pile: the flag set only on success (a failed roll leaves the pile usable) | pd:95 | ZG4 delta: object data for the one-use flag, set only on success (2026-12-01) | the pile stays usable after a failed roll and is spent after a success | A failed roll leaves the pile usable, a success spends it | wire: seen 15047 after a repeat use only after a failed roll | several uses; `premise = true`: each use read | M | D19 | zg-piles |

## Instance (I)

| # | Mechanic | C++ | Rows | Card reads | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | Hakkar Power 24692 stacks = the priests (slots 1, 2, 3, 4, 6) not done; recounted at his create and at each priest's death (24693) | in:77-115 | 1483401 -> 3090005, 3090006 | UnitBuff stack count on Hakkar with two slots set done | Hakkar carries stacks of Power, one per live priest | wire: aura+ 14834 24692 xN | slots set done by `.debug instancedata`; `premise = true`: slots read | M | = | zg-hakkar-aspects |
| I2 | Done bosses removed at create (Lor'Khan, Thekal, Hakkar, Venoxis, Arlokk, Mar'li; Jeklik and Zath unchecked, in:160-162) | in:125-184 | instance_hook_script 11347, 14599, 14834, 14507, 14515, 14510 -> 3091002 | needs the grid created again after a done slot (instance reload) | - | - (needs the grid created again after a done slot) | - | U | = | - |
| I3 | Save by type; the legacy save loaded by position; in-progress slots back to not started at load | in:67-75, 276-319 | instance_data_slot flags 3 / 11 | named gap B221 (old saves): a save across the module switch, not runnable on fixed worlds | - | - (a save across the module switch, not runnable on fixed worlds (named gap B221)) | - | U | D18 | - |
| I4 | IsEncounterInProgress | in:117-123 | slot flags | - | - | - (no log line) | - | E | = | - |
| I5 | Jin'do not in progress clears the hex store; the hex threat restored on update | in:248-256, 355-376 | aura event 17172 -> 3091091 | covered by JD4 | - | - (covered by JD4) | - | E | = | - |
| I6 | Thekal_GetUnitThatCanRez | in:446-458 | 3091080 | covered by TK2 | - | - (covered by TK2) | - | E | = | - |
| I7 | The Enable switch and the module-off path | ld, rd | - | the mode itself | - | - (the mode itself) | - | E | = | - |

## Parity D

| D | Rows | Kind | What | Fix |
|---|---|---|---|---|
| D1 | JK10, VX7, VX12, TK13, RN9, OG4, T5, T13 | rows wrong | HP events 49 / 49 / 19 / 10 / 29 / 19 / 49 / 39 vs C++ < 50 / < 50 / < 20 / < 11 / < 30 / < 20 / < 50 / < 40 (off by one at the exact percent) | R1 in the part's rows wip |
| D2 | JK4 | rows differ | Jeklik's Charge: the rows pick a random player out of melee, the C++ the nearest at 10-40 yd (as_rows line 11) | R2 rows wip (nearest in a window), else accept as A25 did |
| D3 | JK9 | rows cannot | no 1 s cooldown between her phase-1 casts (line 12) | accepted in A25; no card claims it |
| D4 | JK17 | rows differ | the bomb bat throws at its own random attacker; the C++ at Jeklik's | rows wip; the card reads the GO, not the target |
| D5 | ML3 | rows differ (check) | her trash joins within 200 yd in the rows; area 3379 in the C++ | read 3091003's conditions; R3 if wider |
| D6 | ML5 | decided | the spawn's level ladder stops at 99 (spec Q5); the C++ is uncapped | none; no card waits 120 s |
| D7 | TK2 | closed, equal | read: C++ raises at 7 s with a raiser, 15 s in all if it died, 10 s tiger with none (tk:169-181); rows 3091080 raise at 7 s and 15 s (condition 10309651), 3091081 tiger at 10 s when no raiser stands (309658) | none; R4 dropped |
| D8 | TK5 | rows (ZG3) | C3, the 20 s combat timer on Thekal's phase-1 death, built in the rows (about 4 rows) | owner decided 2026-12-01: built |
| D9 | TK10, MD10 | rows differ | the farthest selectors become random in the window (spec Q7) | accepted default (Q7); cards read "a Charge on a unit in the window" |
| D10 | AR1 | rows differ | the gong's event runs and is stopped at once; the C++ blocks the use | none: the outcome (no second Arlokk) is equal |
| D11 | RN3, RN4 | rows differ | the C++ pauses the vanish timer while he is invisible (rn:95-108), the rows keep it running (Q7) | route in COVERAGE-PLAN.md "inventory" |
| D12 | EM1, EM2 | core + rows (zg-core1, ZG3) | command 53 mode 1 disables an event in memory; three rows in 3091001 | owner decided 2026-12-01: built |
| D13 | EM3 | rows differ | the recipe learned as the tablet's text shows; the C++ before the text, even with none (line 15) | none |
| D14 | MD9 | rows differ | movement read from 250 ms IS_MOVING samples, not 2 yd from the stored spot (Q8) | accepted default; the card walks well over 2 yd |
| D15 | OG1 | rows differ | Ohgan asks for Mandokir's victim every 1 s, the C++ every update (line 19) | none |
| D16 | OG5 | rows differ | the Mandokir within 100 yd of Ohgan, the C++ the one nearest the player (line 17) | none: one Mandokir per instance |
| D17 | T6, T7, T9 | rows differ | the Witch Doctor aims at a player out of melee; the C++ at the farthest within 10-20 yd (line 22) | rows wip (a 10-20 yd window), else accept |
| D18 | I3 | rows cannot | the save layout differs; an old C++ save loads permuted (B221, spec Q1) | the core fix (by-type save) is in; a cross-mode card needs a toggle world |
| D19 | PL1, PL2, PL4, PL5 | rows (ZG4) | the pile's GM check and one-use flag built in the rows (about 25 rows) | owner decided 2026-12-01: built |
| D20 | HK5, HK6, HK9-HK13 | rows differ | the C++ holds his spell timers while he casts; EventAI's casts fail and rearm (Q7) | accepted default; windows wide enough for both |
| D21 | JK8 | rows differ | the six cave bats: C++ a square (-12294..-12289, -1382..-1377) facing 5.483 (jk:172-174); rows a centre (-12291.5, -1379.5) with a random radius 4, facing 3.5 (as_rows:633-638, header 11-12) | rows fix (radius 2.5, o 5.483) in the ZG2 rows wip (R7); see COVERAGE-PLAN.md "inventory" |

Routes (no divergence accepted; expect_fail is only a bridge): the per-D route and owner is in COVERAGE-PLAN.md, section "inventory". Every "accepted" in the Fix column above is a bridge until that inventory is answered.

## Objects

| GO | What | Rows | Card | Consequence | Observable | Premise |
|---|---|---|---|---|---|---|
| 180526 | Gong of Bethekk | AR1, AR3 | zg-arlokk | The gong rings and Arlokk comes | wire: go~ 180526 state | One alone, GO click (the card of its rows); `premise = true`: as that card |
| 180497 | Arlokk's forcefield | AR2, AR3, AR17 | zg-arlokk | A barrier rises and falls around Arlokk | wire: go~ 180497 state | One alone, Arlokk pulled (the card of its rows); `premise = true`: as that card |
| 179985 | Mar'li's spider eggs | ML1, ML2, ML8 | zg-marli | Eggs stand ready and then hatch | wire: go~ 179985 state | One alone, Mar'li pulled (the card of its rows); `premise = true`: as that card |
| 177764 | Liquid Fire (the bomb bat's inferno) | JK17 | zg-jeklik-priest | A fire pool burns where the bomb falls | wire: go~ 177764 appears | One alone, bomb bat thrown (the card of its rows); `premise = true`: as that card |
| 180252 | the brazier's lightning | EM5 | zg-edge-of-madness | Lightning strikes around the brazier | wire: go~ 180252 appears | One alone, brazier lit (the card of its rows); `premise = true`: as that card |
| 180358 | Gri'lek's tablet (+987654) | EM3, EM4 | zg-edge-of-madness | Gri'lek's tablet teaches and talks | chat: gossip text; Gurubashi Mojo Madness | One alone, event 29 active (the card of its rows); `premise = true`: as that card |
| 180364 | Hazza'rah's tablet (+987655) | EM4 | zg-edge-of-madness | Hazza'rah's tablet talks | chat: gossip text | One alone, event 30 active (the card of its rows); `premise = true`: as that card |
| 180365 | Renataki's tablet (+987656) | EM4 | zg-edge-of-madness | Renataki's tablet talks | chat: gossip text | One alone, event 31 active (the card of its rows); `premise = true`: as that card |
| 180393 | Wushoolay's tablet (+987657) | EM4 | zg-edge-of-madness | Wushoolay's tablet talks | chat: gossip text | One alone, event 32 active (the card of its rows); `premise = true`: as that card |
| 180228 | Jinxed Hoodoo Pile | PL1-PL5 | zg-piles | A hoodoo pile calls a Gurubashi | wire: seen 15047 hp | One alone, pile used (the card of its rows); `premise = true`: as that card |
| 180229 | Jinxed Hoodoo Pile | PL1-PL5 | zg-piles | A hoodoo pile calls a Gurubashi | wire: seen 15047 hp | One alone, pile used (the card of its rows); `premise = true`: as that card |

## Layer-2 delta (L2) - rows delta 20261218120000

The layer-2 delta (package `Claude outputs/d6-wip/zg-layer2`, triage `layer2-zg-triage.md` section 3) moves five rows items nearer to
the C++. Each row below is proved by a card run on w1 after the delta is applied; the world-neutral cards (every row but LA3) also run on w2
(C++), where the claim is observable behaviour and the C++ line is the reference; LA3 is judged on both worlds by what the wire shows (thirty prowlers at most, a death frees a place: a new pair comes; C++ boss_arlokk.cpp:53, :291, :397-401 against rows event 1510135). Row ids are LA2, LA3, LJ2, LR1, LH2, LT1 (the delta's A2, A3, J2, R1, H2, T1; the plain ids collide with other rows).
A1 (Mark of Arlokk abort) is carded by `zg-lab-castfail-mark` (`.lab castfail 14515 24210 out_of_range 1`): class M, green on w1 and w2 (231 exe F7063FA9). LT1 retry is `zg-lab-castfail-retry`, green on w1 (w1-20261203-102010, pin 54a6ffbea) and w2. T1 (Jin'do's totem abort) is the same path as LT1: `zg-lab-castfail-retry` covers it (M). H1 (Cause Insanity) is carded by `zg-lab-castfail-hakkar` (`.lab castfail 14834 24327 out_of_range 2`: two refused tries, then one cast): class M, green on w1 and w2 (231 exe 4CBD8D00, cd82e0667: w1 two refusals then ok, one `start 24327`; w2 the same). P row LJ3 (Jeklik, Charge retry after a refusal): the C++ retries Charge after 2000 ms (`Charge_Timer = 2000`; Screech reaches the next update, its `Charge_Timer = 1000` is a typo), the rows retry Charge at the next update once the J1 delta (`zg-jeklik-retry`, abortRetry 0) lands; closing it needs a per-event retry in the core; Observable: trace `cast_try 14517 24408 ...` spacing (class P, cost M, uncovered until then). J1 (Jeklik's refused-spell retry) is class M, closed: `zg-lab-castfail-jeklik` (Pierce Armor, `.lab castfail 14517 12097 out_of_range 2`) green on w1 and w2 after core 661a29614 + delta 20261219120000 (231 exe 4CBD8D00): the first refusal to the ok is 124 ms on w1 (rows, one update per retry; was about 5.3 s) and 1058 ms on w2. `zg-jeklik-charge-refused` (Charge, `.lab castfail 14517 24408 out_of_range 6`, Mago in the window) is M, green on w1 and w2: the first casts Swoop, Pierce Armor and Sonic Burst come on time with the Charge refused and the swing goes on. LJ3 stays P (Charge: C++ retries after 2000 ms, rows at the next update).

| # | What | C++ | Rows | Observable | Consequence | Observable | Premise | Class | Parity | Card |
|---|---|---|---|---|---|---|---|---|---|---|
| LA2 | Arlokk returns from the vanish 35-50 s after it (uniform), not at four fixed points | ar:306-319 | 1451543 (new, mask 5, 35000-50000) | Panther Form 24190 inside the 35-50 s bound | Arlokk returns as a panther 35-50 s after vanishing | wire: aura+ 14515 24190 inside 35-50 s of the vanish | w1 and w2; One + Two past 35 s; `premise = true`: vanish read | M | = (after the delta); w1 and w2 | zg-arlokk-return |
| LA2d | Arlokk's return time is spread over 35-50 s, not stepped at 5000 / 1000 ms points | ar:306-319 | 1451543 (35000-50000) | not a multiple of 5000 or 1000 in the trace ms | Her return time is a different number each fight | trace: `eai_timer by 14515 1451543 <ms> set` with `num_after = { not_multiple_of = 1000 }` on w1; w2: ms from the trace between `aura_add 24190`-vanish pair (the C++ writes no eai_timer) | w1 and w2; One + Two past 35 s; `premise = true`: vanish read -- zg-arlokk-return green 8/0 on w1 (w1-20261203-125244, dcde99047, judge 89c5f27f8): `eai by 14515 on 0 1451543 0 fire 1451543 1 44636`, num_after 44636 inside 35000-50000 and not a multiple of 1000; w2 keeps the bound clause | M | = (after the delta) | zg-arlokk-return (clause to add once 231 has judge b51fb61c4; proposed line exists: `eai_timer`; core: none; cost S) |
| LA3 | A prowler's death takes one off the panther count (slot 13) | ar:397-401 | 1510135 (new) -> script 1510135 `37, 13, 1, 2` | after thirty prowlers no more come; one prowler killed: a new pair comes within 8 s | No more than thirty prowlers; a death brings a new pair | wire: seen 15101 hp cap 30; a new pair within 8 s after one dies  | w1 and w2; One + Two; 95 s of pairs, one prowler killed; `premise = true`: count read | M | = (after the delta); judged on both (the wire shows the cap and the refill) | zg-arlokk-prowlers |
| LJ2 | The cave bats run on her health above 50 %, the timer standing below | jk:167-185 | 1451715 + condition 309772, flags 0x4000 | no bats while at or below half; they come again after a heal | No bats at half health; they come again after a heal | chat: calls her bats absent below 50 percent; present after `.modify hp 500000` | w1 and w2; One + Two (One); push under 30 percent; `premise = true`: health read | M | = (after the delta); w1 and w2 | zg-jeklik-cavebats |
| LJ2d | The cave bats' wait is frozen below half health and resumes counting after a heal | jk:167-185 | 1451715 + condition 309772 (flag 0x4000) | trace: `eai by 14517 1451715 ... held` / `released` around the heal, delay frozen vs counting | The bats come a fixed time after the heal, not at once | trace: `eai ... held` below 50 percent, `released` after `.modify hp`; `dt` from the release to the call (needs a controllable heal on the vanished-free Jeklik) | One + Two; push under 30 percent, heal; `premise = true`: health read -- zg-jeklik-cavebats green on w1 and w2 (w1-20261203-124703, w2-20261203-124703, 075427615): no bats in the below-half window, the emote and six bats 21 s (w1) / 20 s (w2) after the heal | M | = (after the delta) | zg-jeklik-cavebats (clause to add after 231 runs the held hook: the legacy-loop hook covers it; cost S) |
| LR1 | Renataki's Enrage is tested every update, in every phase | rn:90-91 | 1508432 (mask 0, repeat 500, flags 1) | Enrage once below 30 %; cast again after the aura is taken off | Renataki enrages again after the aura is removed | wire: aura+ 15084 8269 twice | One alone, ALONE on the event clock; `.unaura`; `premise = true`: event 31 on | M | = (after the delta); w1 and w2 | zg-renataki-enrage |
| LR1v | A vanished Renataki under 30 % with a victim and no Enrage aura casts Enrage again, on both worlds (the check does not wait for the vanish to end) | rn:90-91 | 1508432 (mask 0, repeat 500, flags 1) | closed by reading: no clause (she is unselectable while vanished: no `.unaura`, no way to take the aura off her) | She enrages while out of sight, as visible | none (R): C++ `boss_renataki.cpp:90-91` tests `GetHealthPercent() < 30` and casts 8269 (`CF_AURA_NOT_PRESENT`) before the `if (Invisible)` branch (:93-105); rows event 1508432 (mask 0, repeat 500 ms, flags 1) runs in every phase, vanished (phase 1) too. Open: what a vanished Renataki does with an empty threat list (the rows wipe her threat at the vanish; the C++ event needs `SelectHostileTarget()` to hold a victim) | reading only (six conditions met). Second reader 230: yes on both worlds (C++ :87 returns on no victim, :90-91 Enrage before `if (Invisible)`; rows event 1508432 runs under `if (Combat)`, CreatureEventAI.cpp:223-231, :2135-2146); an empty threat list: neither world keeps casting, both evade. The vanish wipe: `ThreatManager::modifyThreatPercent(-100)` only removes the reference below -100 (ThreatManager.cpp:264-276), at -100 the threat is 0 and the reference stays; `getHostileTarget` -> `selectNextVictim` (:300-) has no threat > 0 test, so a zero-threat entry is still a victim and the Enrage check runs while vanished | R | = (after the delta) | none (closed by reading; zg-renataki-enrage covers the visible recast)
| LH2 | Hakkar's timers are held while he casts; the aspects carry an AND condition | hk:176-177, 230-288 | 1483435-38 + 5500918; 1483439-43 + 10309653-57 | a regression of the cadence and of the slot half | Hakkar's aspects keep their rhythm and slot condition | wire: start 24687 by 14834 cadence | One + Two; slots 1 and 2 set done; `premise = true`: slots read | M | = (after the delta); w1 and w2 | zg-hakkar-castfreeze |
| LH2f | Hakkar's aspect timers wait while their priest is done or he is casting | hk:176-177, 230-288 | 1483435-43 + 5500918, 10309653-57 (flag 0x4000) | trace: `eai by 14834 <id> 0 held` / `released` on w1 (core held hook, legacy loop, exe F7063FA9) | Jeklik's aspect stays away while her slot is done and comes about 4 s after it opens | trace: `eai by 14834 1483439 0 held` (0-5 s), `released` (9-13 s), `held` again (19-23 s); w2: the wire clauses of the same card (C++ writes no eai line) | One + Two; slots 1 and 2 set done, slot 2 toggled mid-fight; `premise = true`: slots read | M | = | zg-hakkar-eai-held (green on w1 and w2, 231 exe F7063FA9; the cast-in-progress half has no honest observable: every cast is instant) |
| LT1 | Jin'do's totem cast is retried every 500 ms and aborts when refused | jd:172-180 | 1138031 (repeat 500) + script 3091094 abort | no totem with one unit on his list; the totem within seconds of the second | A totem follows within seconds of the second unit on his list | wire: seen 15112 hp none with one unit; trace: 24262 try out_of_range  | One + Two; `.lab castfail 11380 24262 out_of_range 2`; `premise = true`: `lab castfail ... x2` | M | = (after the delta); w1 and w2 | zg-jindo-totem-retry |

## 2. Existing cards

All 33 are the old way (C++ / rows twins or module-toggling split cards, `eyes` clauses, `.aoedamage` setups, i1/i2/i3
world lines); none is converted (cards single, mode-agnostic). Every clause maps to a row above; no old card is kept as
it is.

| Old card | Covers | Measures? | Fate |
|---|---|---|---|
| a25 (whole raid, 7 steps) | VX7, JK2, JK10, T1-T11, JD5-JD6, MD4-MD5 | partly (3 eyes, expect_fail i2) | retired, merged into the part cards |
| a25k1 (a25 Krok 1 alone) | VX1-VX8 | yes | retired, merged into zg-venoxis |
| a25w1 / a25w1c | VX1-VX16 | yes | retired, merged into zg-venoxis |
| a25w2 / a25w2c | JK1-JK19 | partly (1 eye) | retired, merged into zg-jeklik-bat, zg-jeklik-priest |
| a25w3 / a25w3c | T12-T15 | yes | retired, merged into zg-bat-rider |
| a25w4 / a25w4c | JD1-JD8, JD12, JD15 | partly (1 eye) | retired, merged into zg-jindo |
| a25w5 / a25w5c | MD1-MD5, OG1-OG6 | yes | retired, merged into zg-mandokir, zg-ohgan |
| a25k3 / a25k3-bot | T6-T11 | partly (1 eye) | retired, merged into zg-witch-doctor (the bot-tank way) |
| ar25 | GZ1-GZ7, T12-T15, JD9 | partly (7 eyes) | retired, merged into zg-gahzranka, zg-bat-rider, zg-jindo-totem |
| ar25b | MD7, MD13, MD14 | partly (4 eyes) | retired, merged into zg-mandokir-spirits |
| a25e1 / a25ed1 | EM1, ML1-ML3, ML5 | partly (1 eye) | retired, merged into zg-edge-of-madness, zg-marli, zg-marli-trash |
| a25e2 / a25ed2 | AR1-AR17 | partly (1 eye) | retired, merged into zg-arlokk, zg-arlokk-vanish |
| a25e3 / a25ed3 | RN1-RN9 | partly (2 eyes) | retired, merged into zg-renataki |
| a25e4 / a25ed4 | HK1, HK7, HK9-HK14, I1 | yes | retired, merged into zg-hakkar, zg-hakkar-aspects |
| a25e5 / a25ed5 | TK1-TK16 | partly (1 eye) | retired, merged into zg-thekal, zg-thekal-tiger |
| a25e6 / a25ed6 | JD4, JD9, JD10 | partly (1 eye) | retired, merged into zg-jindo, zg-jindo-totem |
| a25e7 / a25ed7 | MD8, MD9, MD13, MD14 | yes | retired, merged into zg-mandokir-watch, zg-mandokir-spirits |
| a25e8 / a25ed8 | PL1-PL3 | yes | retired, merged into zg-piles |
| b221 | I3 | yes (toggles the module) | parked: not run on w1 / w2 (no card toggles a module); retired at ZG9 unless a toggle world comes back (section 9 question) |

Retired 32 (merged), parked 1 (b221), kept 0, new 25.

## 3. Gap classes

E (25): JK20, VX13, AR4, AR18, RN1, RN2, RN10, EM2, EM6, EM7, EM9, EM10, EM11, EM12, MD15, JD11, HK4, HK8, T17, T18,
PL4, I4, I5, I6, I7.
**owner OK 2026-12-04 for these ten U rows (accepted as U, no card claims them; via the reviewer).** U (10, recounted 2026-12-03; TK10 is P, TK5 M with a U half, PL5 M): JK9, TK3, TK24, AR6, RN8, JD13, JD14, HK7, I2, I3 (VX9, ML15, AR13, OG3, T16 are M: the Thrash line is read as the extra-attacks log line).
RANDOM steps (`random_steps.toml`): JK8, ML4, AR7, AR8, AR11, RN4, JD10, PL1 (JK16, JK17, MD8, MD9, JD4, JD9 dropped: deterministic in their card's party);
HK7 is RANDOM and U (no step).

## 4. Party

Lead One (Zul'Gurub is neutral, Zandalar content; the old cards ran One). One alone where a single target suffices;
One + bots of the slot's own names where the C++ needs a second player:
- the tank bot Two: zg-marli (ML4: a second target for the spawn), zg-arlokk and zg-arlokk-vanish (AR7, AR8, AR11: a second candidate), zg-hakkar (Cause Insanity takes the victim), zg-mandokir-watch (MD8: random not top), zg-mandokir-spirits (a bot dies), zg-ohgan (OG5),
  zg-jindo-totem (JD9: 2 on the list), zg-renataki (RN6), zg-witch-doctor (the Doctor's farthest 10-20 yd), zg-piles
  (PL2), zg-mandokir (MD12: the victim under 50 %).
- the caster bot Mago: zg-thekal (TK9 Silence), zg-jeklik-bat (JK4: a player 10-40 yd off), zg-mandokir (MD10: the
  farthest 8-40 yd), zg-thekal-tiger (TK10: a moving unit).
At most 3 bots per card. GM + god for the setup only; `.damage` on the boss stands in for the raid; no `.aoedamage`
(kill one by one).

## 5. Card plan

### Part 1 (ZG2) - Jeklik, Venoxis, Mar'li (+ the bat riders and witch doctors)

| Card | Folder | Lead | Rows covered | Setup | Lab need | Est |
|---|---|---|---|---|---|---|
| zg-jeklik-bat | Jeklik | One | JK1-JK8 | unbind, `.go creature` Jeklik, Mago 15 yd out (Mago god, so the cave bats cannot kill him and hide JK4) | One + Mago | l (65 s bats) |
| zg-jeklik-priest | Jeklik | One | JK10-JK19 | as above, `.damage` to 45 % | any world | m |
| zg-jeklik-cavebats | Jeklik | One | LJ2 | zg-jeklik-priest's setup; push under 30 % at 46 s, `.modify hp 500000` at 108 s | One | l (w1 and w2) |
| zg-venoxis | Venoxis | One | VX1-VX12, VX14-VX16 | `.go creature` Venoxis | any world | l (35 s Dispel) |
| zg-marli | Marli | One | ML1, ML2, ML4-ML9, ML15, ML16 | `.go creature` Mar'li, Two near | One + Two | m |
| zg-marli-spider | Marli | One | ML10-ML14 | as above, past 35 s | One + Two (ML12 top attacker) | m |
| zg-marli-trash | Marli | One | ML3 | her trash alive, pull from the room | any world | s |
| zg-bat-rider | _trash | One | T12-T16 | `.go` a bat rider | any world | s |
| zg-witch-doctor | _trash | One | T6-T11 | `.go` a doctor, Two tanks, One 15 yd out | One + Two | m |

### Part 2 (ZG3) - Thekal, Arlokk, Renataki + the gong, the Edge of Madness, Gahz'ranka (+ the berserkers)

| Card | Folder | Lead | Rows covered | Setup | Lab need | Est |
|---|---|---|---|---|---|---|
| zg-thekal | Thekal | One | TK1, TK2, TK4, TK8, TK9, TK16-TK23, TK25, TK26 | G1 first; `.go creature` Thekal | One + Mago | l |
| zg-thekal-tiger | Thekal | One | TK6, TK7, TK11-TK15 | G1 first; the three down within 10 s by `.damage` | One + Mago | l |
| zg-arlokk-return | Arlokk | One | LA2 | zg-arlokk-vanish's setup; the vanish polled, the return timed from the poll | One + Two | m (w1 and w2) |
| zg-arlokk-prowlers | Arlokk | One | LA3 | zg-arlokk-vanish's setup; 95 s of prowler pairs to the cap, one prowler killed | One + Two | m (w1 and w2) |
| zg-renataki-enrage | EdgeOfMadness | One | LR1 | zg-renataki's setup (event 31, brazier), One alone; push under 28 %, `.unaura` | One | m (w1 and w2; ALONE on the event clock) |
| zg-arlokk | Arlokk | One | AR1-AR3, AR5, AR7-AR9 | the gong used by a GO click, Two near (two candidates for the mark) | One + Two | l (35 s mark) |
| zg-arlokk-vanish | Arlokk | One | AR10-AR17 | as above, past 35 s | One + Two | l |
| zg-renataki | Renataki | One | RN3-RN9 | G1 first; `.event start 31`, the boss summoned at the brazier | One + Two; ALONE on the world (event clock) | l |
| zg-edge-of-madness | _events | One | EM1, EM3, EM4, EM5, EM8 | no event 29-32 active, enter; `.setskill 171 300`; `.event start 30` for EM8 | ALONE on the world (event clock) | m |
| zg-gahzranka | Gahzranka | One | GZ1-GZ7 | `.additem` the Mudskunk Lure, the pool | any world | m |
| zg-berserker | _trash | One | T1-T5 | `.go` a berserker | any world | s |

### Part 3 (ZG4) - Mandokir, Jin'do, Hakkar + the instance and the piles

| Card | Folder | Lead | Rows covered | Setup | Lab need | Est |
|---|---|---|---|---|---|---|
| zg-mandokir | Mandokir | One | MD1-MD5, MD10-MD12 | the Speaker killed by `.damage` (MD1 before / after) | One + Two + Mago | l |
| zg-mandokir-watch | Mandokir | One | MD8, MD9 | Speaker dead, Two tanks, One second on the list | One + Two | l (33 s first Watch) |
| zg-mandokir-spirits | Mandokir | One | MD7, MD13, MD14 | Two killed by Mandokir (not released) | One + Two | m |
| zg-ohgan | Mandokir | One | MD6, OG1-OG6 | Mandokir pulled, Ohgan up; OG4 on w2 needs MD12 fixed, else expect_fail on w2 | One + Two | m |
| zg-jindo | Jindo | One | JD1-JD8, JD12, JD15 | `.go creature` Jin'do | any world | l |
| zg-jindo-totem | Jindo | One | JD9, JD10 | as above | One + Two | m |
| zg-jindo-totem-retry | Jindo | One | LT1 | as zg-jindo-totem; one unit 33 s, then One's token hit | One + Two | m (w1 and w2) |
| zg-hakkar | Hakkar | One | HK1-HK3, HK5, HK6, HK9-HK13 | all priests alive (a fresh instance); Two tanks, because Cause Insanity (hk:201-218, first at 17 s) mind-controls the victim and with One alone Hakkar loses his last hostile target and evades before the 90 s Siphon | One + Two | l (90 s Siphon) |
| zg-hakkar-aspects | Hakkar | One | HK14, I1 | slots 1-4, 6 set done by `.debug instancedata`, Hakkar respawned | any world | m |
| zg-hakkar-castfreeze | Hakkar | One | LH2 | slots 1 and 2 set done, Two pulls; the freeze itself is a named gap | One + Two | m (w1 and w2) |
| zg-piles | _events | One | PL1-PL3 | `.go` a pile, a troll pack within 45 yd for PL3, Two near for PL2 | One + Two | m (several uses for the roll) |

The backlog split stands (ZG2 Jeklik, Venoxis, Mar'li; ZG3 Thekal, Arlokk, Renataki + gong, Edge of Madness,
Gahz'ranka; ZG4 Mandokir, Jin'do, Hakkar + instance + piles). The only cross-part link is Hakkar's aspects and power
stacks (HK9-HK14, I1), read from slots set by GM in zg-hakkar-aspects, so no part waits on another. Part 2 waits on
G1 (Thekal, Renataki); every part on G2.

### 5.1 Card spec (every card)

Single card for both modes (w2 = C++, w1 = rows); `.npc aiinfo` class names the mode; no `eyes` clauses (chat, combat
log, `.npc near` / `.gobject near`, `.list threat`, UnitBuff / UnitLevel reads, `.debug instancedata` only); a forbid
has its chat line and a window inside its step; a "lead faction" line; card-stages "reviewed" by the Opus review. A RANDOM step is listed in `random_steps.toml` as soon as this SHEET marks it, before the card exists; the card must carry a step of that name. Only steps where the card's party gives two or more candidates are RANDOM (a roll or a one-candidate pick is not).

## 6. Open checks (read-only SELECTs for the lab, w1 and w2)

1. `SELECT entry,ai_name,script_name FROM creature_template WHERE entry IN (14599,14509,11347,11348,15084); SELECT creature_id,COUNT(*) FROM creature_ai_events WHERE creature_id IN (14599,14509,11347,11348,15084) GROUP BY creature_id;` - G1 sized on the troll entry 14599 (the lab’s note read 14509, the tiger).
2. `SELECT guid,id,position_x,position_y,position_z FROM creature WHERE map=309 AND id IN (14517,14507,14510,14599,14515,11382,11380,14834,11391,14750,11831,11352);` - the `.go creature` guids.
3. `SELECT guid,id FROM gameobject WHERE map=309 AND id IN (180526,180497,179985,180228,180229,180358,180364,180365,180393,180252);` - the objects a card clicks or reads.
4. `SELECT entry,start_time,occurence,length FROM game_event WHERE entry IN (29,30,31,32); SELECT * FROM game_event_creature WHERE event IN (29,30,31,32);` - the madness clock and how 15082-15085 stand (the brazier summon path is base data, not module).
5. `SELECT id,creature_id,event_type,event_param1 FROM creature_ai_events WHERE id IN (1451706,1450705,1450706,1459942,1508432,1498805,1135215,1475012);` on w1 - the HP thresholds as applied (D1).
6. `SELECT COUNT(*),MIN(id),MAX(id) FROM generic_scripts WHERE id BETWEEN 3090001 AND 3091199; SELECT COUNT(*) FROM creature_ai_events WHERE id BETWEEN 1134731 AND 1516331; SELECT COUNT(*) FROM gameobject_scripts WHERE id BETWEEN 28673 AND 28743;` on w1 - a version fingerprint against the package for G2.
7. `SELECT * FROM conditions WHERE condition_entry BETWEEN 309000 AND 309999 AND type IN (69,105);` on w1 - the core condition ids 69 / 105 the rows use exist in the world.

## 7. Notes for the lab

- G2 first: no ZG card is judged on w1 before the first ZG rows package re-applies cleanly with the delta guard.
- zg-edge-of-madness and zg-renataki start game events 29-32: ALONE on the world (the event clock); nothing else of
  ZG in parallel on that world.
- zg-hakkar-aspects sets slots by GM in its own instance; it may run next to the priest cards (each card unbinds).
- Kill one by one with `.damage`; the old cards' `.aoedamage` is gone.
- ERR baselines w1 2520 / w2 1203: a console-red clause compares against them.

## 8. Coverage check

### 8.1 Row -> card

Every M row names one card in its table; every card covers at least one M row (zg-marli-trash one, ML3). Recounted 2026-12-03: 177 M rows name 32 distinct
cards (zg_cards.py writes 42: the rest are trace/lab proof cards, among them zg-jeklik-charge-nobody and zg-lab-walk-thekal-farthest for LJ3 / TK10 farthest); no M row without a card.

Uncovered after this pass (not M, whatever the card says): (**LJ3 is M**, see section LJ3/LJ4 below), **LJ4** (P, decided: like the C++; rows retry a refused CHECKED cast, the C++ does not; spec then core + card), **TK10 farthest** (P: core UPC_FARTHEST, delta zg-thekal-charge-farthest, card zg-lab-walk-thekal-farthest red four runs, no fifth; proven by reading; M only by a selector unit test, 230, if the owner wants it), **TK5 `was_in_combat 0` half** (U), and the E and U rows listed under section 3. ZG is not closed as "all M".

Layer 2 adds six M rows (LA2, LA3, LJ2, LR1, LH2, LT1) and six cards: five on w1 and w2 (zg-arlokk-return, zg-jeklik-cavebats,
zg-renataki-enrage, zg-hakkar-castfreeze, zg-jindo-totem-retry) and one more (zg-arlokk-prowlers) that is judged on both; every one of the six names its card. Named gaps: the uniform
distribution of LA2 (one run proves the bound only), the freeze window of LH2 (no observable), the vanished half of LR1.

### 8.2 Defects

Module defects (fork C++, no task tokens in the fix):
- MD1 superseded by MD12 (the wording here, "the next cast comes at once", was wrong).
- MD2 `ar:123-129` Arlokk's Aggro writes no slot: only the gong sets 1 = in progress (AR18).
- MD3 `rn:99` Renataki's Ambush ASSERTs on no target (a lone GM after `.gm on` can crash the world).
- MD4 `bt:58-63` the brazier's `else if (Var < 10)` / `else` branches are dead after `Var > 3`.
- MD5 `jk:385` a failed Screech rearms the Charge timer, not its own.
- MD6 `ml:195-207` SpellHitTarget's parameter misnamed (harmless).
- MD7 `in:431-444` SpawnRandomBoss returns at once.
- MD8 `jd:160-165` DoSummonSkeleton never called.
- MD9 `pd:95` the pile's Actif set only on success.
- MD10 `md:575-577` m_uiChargeCasted_Timer underflows.
- MD11 `rd` README still says the pre-B291 module-off story.
- MD12 `oh:117-120` Ohgan's Execute timer: with the victim above 20 % the else branch still does `m_uiExecute_Timer -= uiDiff`, the 1000 ms timer wraps to ~4.29e9 within the first second, and Execute never fires again (rows 1498805 fire every 10 s on condition 309401, as_rows:395). Fix: decrement only inside the < 20 % branch. Until it is fixed OG4 is expect_fail on w2 only, as a bridge. Prerequisite of ZG4 (zg-ohgan).
- MD13 `ml:70, 299` Mar'li's `m_uiCharge_Timer` is never set in Reset and is decremented while she is not webbed, so it underflows; harmless because `ml:268` sets it to 1000 before every use. UB only, no card impact.

Rows package R-items: R1 HP thresholds (D1); R2 Jeklik's charge window (D2); R3 Mar'li's trash range (D5, check); R4
Thekal's second raise (D7, closed equal); R5 the Witch Doctor's window (D17); R6 read the "check" rows (JK3, VX14, TK9, AR8,
RN10, JD13) in the rows; R7 the cave bats (D21).

Generator header, stale lines for the next package (not a SHEET defect): as_rows:21 says Venoxis keeps his size (1450705 sets 2.0); as_rows:23 says the bat rider is not made fear-immune (1475012 step 2, as_rows:600, does it); the header says Mar'li stops "at 73" (3091070 caps at 99).

Prerequisites: G1 (Thekal, Renataki) before part 2's cards; G2 before any w1 judgement.

### 8.3 Gaps checklist

1. Every boss has a row per C++ timer: yes. 2. Every summon counted: cave bats, bomb bats, cobras, serpents, spawn,
tigers, prowlers, Ohgan, spirits, shades, totems, wards, toads, voodoo spirits, the pile's Gurubashi, Gahz'ranka,
illusions. 3. Every GO: yes (Objects). 4. Every text: aggro / death / transform yells and emotes; GRATS in MD7.
5. Every HP threshold: D1. 6. Every phase: Jeklik 50 %, Venoxis 50 %, Mar'li 35 s, Thekal fake death / tiger, Arlokk
vanish / panther, Renataki vanish. 7. Reset / evade: JK3, VX14, ML1, TK16, AR3, MD3, JD2, HK2. 8. Instance slots:
1-12 (+13-15 rows-only). 9. The named gaps:
- Thekal's corpse unlootable: TK3 (U).
- The pile GM exclusion / one use: PL4 (E), PL5 (U), D19.
- Q2 the madness disable: EM2 (E), D12.
- C3 Thekal's 20 s timer: TK5 (U), D8.
- Thekal's caster pick: TK9 (M with Mago, check).
- A25's second pass (per-player threat snapshots, a visibility command, a level command): built in B291's fifth pass as
  rows (threat slots command 98, visibility 103, level field writes) and C2 69; carded in JD4, JD10, MD9, AR10, RN3,
  MD7, ML5.
- B221 old saves: I3 (U), D18; b221 parked.
10. Module-off path: rows cited per row; D lists the divergences.

## DECISIONS

- Card prefix `zg-` (free on tc/cards-new-way 53f074168).
- Part split as the backlog; no boss moves between parts.
- Gri'lek, Hazza'rah, Wushoolay have no module C++ (not registered): E; only the module's madness pieces (EM1, EM3-EM5,
  EM8) and Renataki are carded.
- Hakkar's mind control (HK7) is U: one player cannot read it.
- b221 parked, not retired, until the maintainer answers the toggle-world question.


Trace cards of 2026-12-03 (all green on w1 and w2 unless said): zg-lab-castfail-retry (LT1), zg-lab-castfail-mark (A1 abort), zg-lab-castfail-jeklik (J1), zg-jeklik-charge-refused (J1, the Charge), zg-hakkar-eai-held (LH2f, now M), zg-lab-combat-timer-thekal (TK5; its `was_in_combat 0` half stays open). New M rows: A1, J1, LH2f, TK5 (the combat-timer part). Rows split by the template and still P (uncovered until their card is green): LA2d, LR1v, LJ2d (judge `num_after`, dist b51fb61c4, not yet installed on 231), LJ3 (Charge retry), TK10 (walker), H1 and T1 (abort paths, no card). Cards total 38 (the 36 of the generator plus zg-lab-castfail-jeklik and zg-jeklik-charge-refused).
LJ3 and LJ4 (2026-12-03, owner: build, not accept; core specs `docs/spec-event-retry-delay.md` and `docs/spec-type36-farthest.md`, Opus-reviewed, 230). **LJ3 (M, 2026-12-03)**: green on w1 and w2 (231 w1-/w2-20261203-173133, card zg-jeklik-charge-nobody pin fe231416b, delta zg-jeklik-retry-delay applied on w1): w1 10 `eai aborted` lines, w2 8 `try no_target` lines, every gap ~2.05 s (min 2045, the first gap 2.9 s), step-out 22.9 s, no Charge before it, Charge after it on both. Jeklik flies, so the card judges the pacing of the refusal series that exists, not the geometry (four earlier runs: 164517, 165916, 171234, 172430). Jeklik's Charge with nobody 10-40 yd off retries after 2000 ms in the C++ (`boss_jeklik.cpp:242`, `Charge_Timer = 2000`); rows retry at the next update. Not data-only (the queue's `abortRetry` is per queue and her four spells share it; a second queue splits the one `GlobalCooldown`; an aborted pop runs no later step): core option on command 102 (`dataint3` ms, `dataint4` event id) + a dated delta (prepared, 2000 / 1451711) + card `zg-jeklik-charge-refused` rebuilt on the REAL refusal (party inside 10 yd, Mago steps out: `start 24408` within 2.4 s on both worlds, `eai 1451711 aborted` 3-7 per 12 s on w1; w2 writes no try line for it). Her Screech is equal: the C++ `Charge_Timer = 1000` after a refused Screech is dead code (read only in bat form), so the retry is the next update on both. **LJ4 (P, own row; decided 2026-12-03 by the owner: like the C++, spec in progress)**: on rows a refused CHECKED cast (line of sight, out of range, forced by `.lab castfail`) aborts and is retried after the retry delay; in the C++ a refused cast after a successful target search is NOT retried early (`CastSpellOnNearestVictim` returns true whenever a unit stands 10-40 yd off: 15-30 s and the 1 s cooldown). `.lab castfail` never reaches the C++ Charge (its hook is in `DoCastSpellIfCan`/`TryToCast`). Rows differ from the C++ here; no proposal yet, open for the Jeklik inventory. **TK10 farthest (P)**: core option UPC_FARTHEST on target type 36 (exact farthest, strict `>`, `<= 35`), card with two movers in the SAME 5 yd band (21 and 24 yd).

Batch of 2026-12-03 (LA2d and LJ2d now M, green; H1 M; LR1v R): LA2d has its clause in zg-arlokk-return (`eai by 14515 on 0 1451543 0 fire 1451543 1`, `num_after` min 35000, max 50000, not_multiple_of 1000, guarded by `when` on the rows line: w1 only; the C++ draw stays the bound clause); needs dist b51fb61c4. LJ2d: zg-jeklik-cavebats ran red on both worlds with a forbid after the GM heal; the cause was the card (Jeklik's own Great Heal lifts her over half again at 59 % before the GM heal; the batch came exactly 50 s after, the 65 s timer less the 15 s counted above half: frozen, on both worlds). The forbid is dropped; the window 49-107 s (a counting timer is due at about 105 s) stays and proves the freeze; closes when that card is green again. LR1v is reworded to the true behaviour (both worlds enrage while vanished) and closed as R, second reader pending; the reading: the C++ (boss_renataki.cpp:90-91) checks the Enrage before the `if (Invisible)` branch, so a vanished Renataki below 30 % with a victim and no aura casts it again; the rows event 1508432 (mask 0, repeat 500 ms) runs in the vanished phase too. "She does not enrage while out of sight" is therefore not the C++ behaviour; the row is to be rewritten (what the vanished Renataki does with an empty threat list is the open question) or closed as U; it stays P.

TK10: the layer-1 proof card `zg-lab-walk-thekal` (`.lab walk`, core f91e22269) is written, not run; TK10 stays P until it is green and the Charge step is folded back into zg-thekal-tiger.

TK10 after zg-lab-walk-thekal (green 8/0 both, aa9574672): a Charge on a moving unit is proven on both worlds (w1 `try ok`, w2 `ai ok`), so the part "the tiger charges a mover" is M. The TARGET differs: C++ `ChargeUnitSelector` (boss_thekal.cpp:71-106) takes, from the threat list, the FARTHEST unit that moves and stands 5-35 yd off; rows 3091086 (scripts/tier2/zulgurub.py:1364) draws four times a RANDOM player within 35 yd (`SPIR_RANDOM`, not the threat list) that moves and is 5 yd off or more, and the LAST draw that passes is charged: with two movers it is a random one, not the farthest. w1-20261203-131127: Force Punch (24189) hit One 84 ms before the Charge (knockback = a mover) and the Charge went to One (0x35) while Mago walked 20 yd off (0x38); w2 charged the walker. Row TK10 splits: M for the Charge on a mover; P for "the farthest mover" (a rows target defect, fix = a delta, see the maintainer answer). Fix: delta 20261220120000 (package zg-thekal-charge-far, trt 9d10f2e55): six draws ordered by distance (a mover at least 5, 10, ... 30 yd off, the last draw that finds one decides = a random mover in the 5 yd band of the farthest). Accepted residual: two movers inside the same 5 yd band stay random; the pick is on the threat list.

TK10 closing (2026-12-03, after six runs of the card, exe C1F2C9FD): "the tiger charges a mover" stays **M** (card `zg-lab-walk-thekal`, premises moving 1 + reissue >= 1, clause: a Charge attempt `cast_try 24408` ok or refused:50 while the walker moves; the target clauses are removed from the card). "The farthest mover" is **R, closed by reading, second reader requested**: the rows delta 20261220120000 (Opus GO x3, landed 1181dev ff64397c6, w1 apply clean) draws type 36 (threat list, 35 yd, random) by distance bands, the last band that finds a mover decides, which is the C++ rule up to two movers in one 5 yd band. Direct evidence, quoted: w1-20261203-143825 (rows) `start 24408 by 14509 at player-56` = the walker Mago at 12.2 s; w1-20261203-144538 (rows) first try at 12180 on the walker Mago (refused 50, line of sight); w2-20261203-143825 (C++) first try 12043 on the walker Mago (refused 50). The runs that look like a different pick are One, not a rows/C++ difference: w2-20261203-144538 (C++) picked One at 11996: Force Punch had flung One north at 5.1 s (wire 14:48:53.8), the tiger ran north after him (to y -1960) and One walked back in under his melee hold, a mover about 19 yd off against Mago's 16 yd at his stay spot, so One was the FARTHEST mover and the C++ rule gives One; w1-20261203-131127 and -133825/-134649/-135506 charged One right after a Force Punch for the same reason or with the walker inside 5 yd (the tiger meleeing him after a Charge/threat wipe) or not moving (the stayed bot's AI cancelled the spline before core fix/lab-walk-2). The pick between two movers therefore depends on where Force Punch lands One; a card cannot fix it (Force Punch is not controllable), so the card does not judge the target. TK10 (4), after the second reader (2026-12-03): after the Charge the C++ leaves all threat 0 and the tiger turns back to his old victim; delta 20261221120000 removes the rows' ADD_THREAT step. Card `zg-lab-walk-thekal` carries two clauses on it (`attack start by 14509 on player [` within 4 s, no `melee by 14509 on player-` 3-7 s after) that judge ONLY WHEN THE CHARGE LANDED (wire `start 24408`; w1 refuses about half with no_los): the row is M for (4) only on a run where a Charge landed. "Farthest" is P until the core option UPC_FARTHEST (docs/spec-type36-farthest.md) is built. Not proven by a run: a rows pick of a NEARER mover while a farther one exists (no such line in any of the six w1 runs). The "no Charge while nobody moves" half is not judged (Force Punch makes One a mover within seconds of every stop).

## Counts

212 mechanic rows (Parity D and Objects apart; recounted 2026-12-03 from the Class column: the 205 of parts 1-3 plus the 6 of layer 2): M 178 (171 + 6 + LJ3), E 23, U 10, P 1 (TK10) = 212 rows with LJ3; LJ4 is its own P row, not counted. U: JK9, TK3, TK24, AR6, RN8, JD13, JD14, HK7, I2, I3; TK5 is M with its `was_in_combat 0` half U (owner’s dated OK 2026-12-03). LJ3 (M) and LJ4 (P) are described below, not in the tables. Part 1: JK 20, VX 16, ML 16, T6-T18 13 (65); part 2:
TK 26, AR 18, RN 10, EM 12, GZ 7, T1-T5 5 (78); part 3: MD 15, OG 6, JD 15, HK 14, PL 5, I 7 (62). Parity D 21 (D7 closed equal). Cards: 25 new (part 1: 8, part 2: 8, part 3: 9), 32 old retired (merged), 1 parked. Layer 2: 6 M rows (L2) and 6 cards (5 on w1 and w2, 1 rows-only).

## Review

Opus review done (`zg-sheet-review.md`, 21 findings); its blocking and fix-before-cards findings are applied here. The routes in COVERAGE-PLAN.md go to the reviewer.

## Known rows difference (console noise only)

- LA3 prowler pick: the rows' ATTACK_START on the marked player logs a console ERROR ("for an invalid attack target") when that player is not a valid attack target (GM mode in the lab; in a real fight only when the marked player dies before the Mark is gone, a code read, not tested). The C++ AttackStart is silent. No visible consequence; no guard added (accepted by the reviewer 2026-12-03). The card's End leaves the instance before GM on.

## Cells pass (2026-12-03)

Every mechanic row now carries Consequence, Observable and Premise cells after "Card reads" (the Objects table at the end of the row). Observables of
rows the cell pass did not check clause by clause against their card are inferred from the generator's literal forms: the gone/seen lines (JK18, ML1,
ML8, VX15), HK14, the object and tablet rows, T13 and PL2-PL5; they are checked when each card is next touched. Rows split by the template rule
(an M row with a named gap becomes an M row and a P row): LA2 + LA2d, LR1 + LR1v, LH2 + LH2f, LJ2 + LJ2d; TK5 and TK10 reopened as P (the
reopened-rows table of the port notes). New P rows count as uncovered until their card is green.

zg-lab-walk-thekal, 231 (pin d937bbae9): w1 green 8/0, two Charges on the walker; after the first the tiger attacks the walker and One at the same instant and melees One again from +1.5 s (rows with delta 20261221120000 = the C++ reading). w2 red on E only: Mago was already the tiger's victim 0.9 s BEFORE the Charge (Mago's wand shots, spell 5019, turned him by threat; wire `attack stop` on One + `attack start` on Mago at 15:30:07.631, cast 15:30:08.514), so there was no old victim to return to: a missing premise, not a difference. The E and F clauses are now n/a when the first `attack start ... on player-` of the window is followed by a `start 24408` within 6 s (the tiger's victim was already the walker). Evidence for "back on One" is therefore w1 plus every w2 landing with One as victim (w2-20261203-151001 15:13:38 landed on One, no attack start). Not proven on w2 yet: the w2 landing-on-walker with One as victim awaits a run in which the walker's threat stays below One's.

## Retired probe (2026-12-03)

`zg-jeklik-los-probe` (Jeklik: `.los` from eight spots, judged only that each read was answered) is retired from the runnable set: its four reads are PASSED on w1 and w2 (the spots 12 and 16 yd north of her home answer "Target is NOT in line of sight", the others in line of sight); its one CANNOT-JUDGE was a premise (`mago combat=no`) that cannot hold at her home (Mago is in combat there). The reads stay as the line-of-sight source of the LJ4 proof card; the card is not rebuilt. zg_cards.py now writes 41 cards.

JD9 in `zg-jindo` (2026-12-03): the w1 trace (w1-20261202-073015) has no readable threat list, so JD9 is judged by the gate read (T_SECOND_AGGRO + ABORT_ON_FAILURE, `zulgurub.py` TOTEM_CALL) and `zg-jindo-totem`, green on both worlds; the duplicate forbid is gone from `zg-jindo`.

LJ4 (2026-12-03, P until measured): spec `docs/spec-checked-cast-refusal.md` (Opus review, three conditions applied), rows delta `zg-checked-cast-refusal` 20261223120000 (five events: Jeklik Charge, Thekal Silence slot 1, Witch Doctor Malefice and Shadow Shock, Zath Kick; fold identical, gate PASS; own Opus GO), proof card `zg-jeklik-charge-los` (Mago out of line of sight, `spell_fail by 14517 on 0 24408`, no second one within 10 s; needs the delta on w1; nelze without any refusal). `zg-jeklik-charge-refused` premises lowered from two refusals to one (a refused cast after a found target no longer repeats). LJ4 turns M with the green pair of runs.

TK10 selector (2026-12-03): card `zg-lab-selector` (w1 only, layer 1) drives the lab’s `.lab selector 20` at a rabbit on open ground (guid 44472) and judges the three rounds from the trace (`lab_selector_sum`: i B 20, ii A and B drawn and C/D/E/other/none 0, iii X or Y 20, `done`). Scope: creatures around the source, not the threat list. TK10 farthest stays P until it is green; then P -> M with the run id.

LJ4 (M, 2026-12-03, 231 pin 39d9d882d, judge eee7bfb7c, delta 20261223120000 live on w1): zg-jeklik-charge-los green 6/0 on w1 (w1-20261203-185542/zg-jeklik-charge-los__pc__w1__20261203-185548: `spell_fail 24408` + `cast_try no_los`, next tries 27.6 s and 25.5 s later, none within 10 s) and on w2 (w2-20261203-185443/zg-jeklik-charge-los__pc__w2__20261203-185450: `spell_fail 24408` twice, the C++ never retried early); zg-jeklik-charge-refused green 6/0 on both worlds (w1-20261203-185959, w2-20261203-185859). Proven by a run: the Jeklik Charge. The other four events (Thekal Silence slot 1, Witch Doctor Malefice and Shadow Shock, Zath Kick) are proven by the delta's shape (fold check identical, gate PASS, Opus GO-review) and by the existing cards staying green, as the spec said; no card clause can force a refusal there.
Counts after LJ4: M 179 of 212 rows with LJ3 and LJ4 counted as one M (LJ4 was its own P row); P 1 (TK10 farthest, waits for zg-lab-selector in ZG map 309).
zg-lab-selector (2026-12-03, 231): the first run was nelze, no trace file: the server trace writes dungeon maps only (ServerTrace.cpp:162), Tirisfal is map 0. The card now runs in ZG (a fresh instance at Gurubashi Axe Thrower guid 49733 as the source S, the lab’s spot). zg-lab-walk-thekal: the two landed-Charge clauses had a condition window that started after the Charge (w2-20261203-190902: the Charge at player-66 19:12:31.844, the window from the first `attack start ... on player-` 19:12:32.627); now the window is lw..ch+0.5 (marks) with `unless` = a walker's `attack start`; a Charge at One (w1-20261203-190906) is still nelze: the card cannot force the pick.
zg-lab-selector (2026-12-03, 231): the fetch asked for map 0 (the card named no map: now a `.go xyz` on map 309 like the other ZG cards); the real sums were i `A 0 B 0 C 0 D 0 E 0 other 20`, ii `A 4 B 4 C 0 D 0 E 0 other 12`, iii `X 0 Y 0 other 20`, `done`: a real ZG unit inside the 35 yd radius (34.09 yd, 30.65 yd) is a candidate and farther than B/X/Y. The card now judges that the nearer units are never drawn (round i), A and B drawn and C/D/E not (round ii); the round-iii tie order is not judged. TK10 farthest stays P: the selector draws the FARTHEST real candidate but no run shows the equal-distance tie, so the pair-pick part is not proven by a run. zg-lab-walk-thekal: kept, not rerun; TK10 `a mover is charged` stays M by the earlier green w1 run (8/0).

TK10 farthest, selector run (2026-12-03, 231 pin 707bd12bc, judge eee7bfb7c): zg-lab-selector w1 green 2/0, run w1-20261203-194128 (S an Axe Thrower in ZG map 309). **Still P: shown with a real unit, controlled pair and tie not isolated.** the lab read the trace (trace-309-109-20261203-184156.tsv): a real MOVING ZG creature inside the 35 yd radius won every round-i draw (dist 28.83, 20/20) over B (23.44) and A (20.45), and in round iii it (23.67) beat X (23.466) and Y (23.451): so FARTHEST over nearer units is shown with a real unit, but B over A and the equal-distance tie are NOT. Default mode drew A and B, never C/D/E. The card (pin below) now uses the Frog (guid 49028, no wanderer within 45 yd in the DB) with a `.npc near 40` premise; expected: round i B 20/20, round iii X or Y only. One w1 run follows; TK10 becomes M only on that run. Counts stay: 212 rows with LJ3, LJ4 M: M 179, E 23, U 10, P 1 (TK10).

TK10 farthest, controlled run (2026-12-03, pin e9314aa31): zg-lab-selector w1 PASSED 2/0, run w1-20261203-194615 (S = Frog guid 49028). **"Controlled farthest B over A, C out, D standing, E under 5" = M**: round i A 0 B 20 C 0 D 0 E 0 other 0 none 0 (setup dists A 20.616, B 23.615, C 41.492, D 23.566 standing, E 3.001), round ii (random) A 14 B 6. **"Tie at equal distance" stays P, by reading** (strict `>`, the first in walk order stays; round iii drew an unmapped unit 33.9 yd away 20/20 and X 23.651 / Y 23.712 are not equal; mirrored spawns differ by 0.06 yd, equal float distances cannot be built). The card no longer judges round iii (its old clause was an `any` whose primary text passed alone: `any` is OR; new trt lint `any-redundant`, f647e7766). TK10 is now two rows: farthest M, tie P. Counts: 213 rows, M 180, E 23, U 10, P 1 (the tie).

Old flat/folder cards deleted (2026-12-03, owner via the reviewer): the 30 a25* folders in this tree and the 27 tracked flat a25 files + generators in trt main. The table above stays as the record of what covered what. Not M and not covered by a zg-* card, by the old table: E/U/P rows (VX13 E, JK9 U, AR4 E, AR6 U, RN1/RN2 E, RN8 U, HK7 U, TK3 U, TK10 tie P); and a25's Krok 7 / Krok 1 C++ (module off/on toggle = b221, parked). The a25 docs: docs/a25-zg-module-off-rows-spec.md and b227-a25-split-design.md describe the old split.

zg-lab-selector is rows-only by design (2026-12-03, via the reviewer): no C++ half is built. The C++ Thekal selector (ChargeUnitSelector, farthest mover, strict `>`) is covered by reading, boss_thekal.cpp:71-106.
