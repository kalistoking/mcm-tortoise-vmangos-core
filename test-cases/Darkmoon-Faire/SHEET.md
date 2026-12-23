# Darkmoon Faire (Elwynn and Mulgore, maps 0 and 1): the audit sheet

Opus 5.5 (the coverage check of the event, task DF1 under EPIC10.95). Same structure as `test-cases/Fireworks-Show/SHEET.md` and
`test-cases/Ostarius/SHEET.md`. the owner’s rule: an event is done like a dungeon, by its module and not by the flat cards;
measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong). the owner’s decision of 2026-11-23 (brief the port notes, team notes):
the faire becomes its own C++ module **`mod-event-darkmoon-faire`**, then the rows twin, then the cards. Section 9 is the module
plan. Row ids (G2, S3, T4 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of 1.11.

**What the faire is today (fork/1181dev 0172789d5, the audit; the module since, see "Since the audit" below).** There was no
faire module yet. The faire's C++ sat in three places:

- the core's scheduler `DarkmoonFaire` (`HE:411-461`, `HEh:139-169`), a hardcoded `WorldEvent` that starts and stops the four
  `game_event` rows 4, 5, 23, 24 by the server's local calendar week;
- four registered scripts in `mod-miscellaneous`: `go_darkmoon_faire_music` (`gos:443-499`), `npc_sayge` (`rs0:725-857`) and the
  Steam Tonk trio `npc_tonk_mine`, `npc_tonk_mortar`, `npc_steam_tonk` (`rs0:551-689`);
- core spell code: six named spell scripts (`si`, `ss`) and five case blocks inside the core's spell switches (`SE`, `SA`, `Sp`).

Everything else is rows: 55 creatures and 225 objects in events 4 and 5, 15 carnies and 229 objects in the installations 23
and 24, 47 quests, five vendors, four EventAI creatures, gossip conditions. The two "fortune" chests live in
`mod-deadmines` and `mod-wailing-caverns` and stay there.

**The calendar.** `GetDarkmoonState` (`HE:445-461`): `week = ((tm_yday - tm_wday + 7) / 7) + 1` from `localtime` (weeks start
on Sunday); an even week is Horde (Mulgore, event 5), an odd week is Alliance (Elwynn, event 4); on a Wednesday the
installation of the week's side runs instead (24 or 23) and the faire itself is down. The faire is never off: one of the four is
always up. Today, Monday 2026-11-23, is week 48: Horde, event 5 up; Wednesday 2026-11-25 is 24; the Alliance week starts Sunday
2026-11-29. The year boundary keeps the alternation through 2028; on **Sunday 2028-12-31** (and 2034-12-31) the formula gives
week 54 (Horde) for one day between two Alliance weeks (G5).

**Count:** 63 mechanic rows: M 36, E 24, U 3. **Cards: 6** new (`df-` prefix, free in `test-cases/`, `MAP.tsv`, `INDEX.md` and
the flat cards), all of them start or stop `game_event` 4 / 5 / 23 / 24 and run only on lab worlds (i1 C++, i3 rows; i2 as a
spare C++ world), never w1 / w2. **Old cards:** none of the flat cards touches the faire; three fork cards touch its fortune
chests (dm-dmfchest, dm-dmfquest, wc-dmf-chest) and stay as they are. **Rows today:** the scheduler is still the core's, so
every world (rows ones too) runs the week's faire; once it moves into the module, a module-off world has nothing that starts
the faire (D1). On a world with `mod-miscellaneous` off, Sayge offers no fortune (D3, D4), the music is silent (D5) and the tonk trio is inert:
an unridden tonk never dies, the mortar never fires, the mine never blows (D6). **D: 13** (rows wrong 5, open 2, accepted 1, equal on
both 5). A rows package is needed (R1, section 8.2, free ids **5504001-5504099**) and two core requests (C1 a calendar rule
for `game_event`, C2 a spell-cooldown condition).

**Since the audit (fork/1181dev 9f351f570, the card review).** `mod-event-darkmoon-faire` exists (afe976da7): it registers the
music, the Steam Tonk trio and Sayge behind `mod-event-darkmoon-faire.Enable`, its only conf key; **the scheduler stays in the
core** (`HE:416-461`, `HE:1549`), so it runs on every world, rows worlds too. The core can now take a module's `WorldEvent`
(aaf3ad732), and `.event <id>` prints a second line, `Driven by: <owner>; hardcoded <n>` (`<core>`, a module's name, or
`window/schedule` when nobody drives the event); a build older than aaf3ad732 prints no such line. There is no lab knob; the
cards freeze the scheduler with `.event disable 4` only while that line names a driver (1.4, DECISIONS 1).

## Sources

Code on fork/1181dev (0172789d5); rows on fork/1181dev `sql/base/tw_world_*.sql` with every dated update in
`sql/database_updates/world/` read for the faire's ids.

- `HE` = `src/game/HardcodedEvents.cpp` (1556 lines): `DarkmoonFaire::Update` `:416-433`, `Enable` `:435-438`, `Disable`
  `:440-443`, `GetDarkmoonState` `:445-461`, `LoadHardcodedEvents` `:1543-1555` (`new DarkmoonFaire()` `:1549`).
- `HEh` = `src/game/HardcodedEvents.h` (356 lines): `DarkmoonState`, `DMFValidEvent`, `struct DarkmoonFaire` `:139-169`
  (`FindMonthFirstMonday` declared, never defined).
- `GE` = `src/game/GameEventMgr.cpp`: `StartEvent` `:73-106`, `StopEvent` `:108-130`, `EnableEvent` `:132-170` (writes
  `game_event.disabled` `:149-150`; a hardcoded event in the list gets its `Disable()`, any other active event is stopped
  `:155-169`), `Update` `:622-683` (a hardcoded `WorldEvent` runs only while its event is not disabled `:628-630`; hardcoded
  events skip the window loop `:645`). `GEh` = `GameEventMgr.h` (`WorldEvent` `:84-95`, `max_ge_check_delay` `:30`).
- `W` = `src/game/World.cpp:2820-2825` (the event timer: the next pass at the smallest delay any event returns, + 1 s).
- `Cmd` = `src/game/Commands/Commands.cpp`: `.event list` `:12929-12971`, `.event info` `:12973-13010`, `.event start`
  `:13012-13056` (refuses an active or a **disabled** event), `.event stop` `:13058-13095`, `.event enable` `:13097-13134`,
  `.event disable` `:13136-13175`; `.cooldown` `:644`.
- `gos` = `modules/mod-miscellaneous/src/gameobject_scripts.cpp`: `go_darkmoon_faire_music` `:443-499`, registration `:627-631`.
- `rs0` = `modules/mod-miscellaneous/src/random_scripts_0.cpp` (2818 lines): `npc_tonk_mine` `:551-606`, `npc_tonk_mortar`
  `:608-649`, `npc_steam_tonk` `:651-689`, `npc_sayge` `:725-857`, registrations `:2692-2705` and `:2713-2717`, ContentData `:41`.
- `si` = `src/scripts/spells/spell_item.cpp`: `spell_item_cannon_fire` `:1151-1161`, `spell_item_jubling_cooldown` `:1163-1174`,
  `spell_sayges_dark_fortune` `:1453-1460`, registrations `:1563-1564`, `:1581`.
- `ss` = `src/scripts/spells/spell_special.cpp`: `spell_darkmoon_steam_tonk_cannon` `:315-325`,
  `spell_darkmoon_vehicle_mana_drain` `:345-363` (registered twice, as `spell_activate_mg_turret` and `spell_flamethrower`),
  `spell_controlling_steam_tonk` `:416-439`, registrations `:748`, `:750-751`, `:755`.
- `SE` = `src/game/Spells/SpellEffects.cpp:3776-3811` (24936 RC Tank Control); `SA` = `src/game/Spells/SpellAuras.cpp`
  `:1269-1272` (Cannon Prep triggers Fire Cannon), `:1316-1336` (Nitrous Boost drain, Steam Tank Passive), `:4210-4220` (Cannon
  Prep animation); `Sp` = `src/game/Spells/Spell.cpp:7855-7860` (27745 and 25099 never hit players); `Pl` =
  `src/game/Objects/Player.cpp:154-170` (the eight Sayge buffs in the world-buff list).
- `Obj` = `src/game/Objects/Object.cpp:2556-2566` (`PlayDistanceSound`: SMSG_PLAY_OBJECT_SOUND to the visibility set).
- `idm` = `modules/mod-deadmines/src/instance_deadmines.cpp:156-173` (chest 180024, quest 7938); `iwc` =
  `modules/mod-wailing-caverns/src/instance_wailing_caverns.cpp:91-109` (chest 180055, quest 7944).
- `SM` = `src/game/ScriptMgr.h` (PLAY_SOUND 16 `:153` with flags `:1300-1306`, DEAL_DAMAGE 48 `:257`, GAME_EVENT 53 `:272`,
  ADD_SPELL_COOLDOWN 57 `:288`); `Cnd` = `src/game/Conditions.h` (ACTIVE_GAME_EVENT 12, LOCAL_TIME 53 hours and minutes only,
  SCRIPT_LOADED 62, IS_CHARMED 79, TIME_IN_HOUR 112; **no weekday, week or spell-cooldown condition**).
- Rows: `ge` = `game_event` 4 'Darkmoon Faire (Elwynn)' (holiday 374), 5 'Darkmoon Faire (Mulgore)' (375), 23 'Darkmoon Faire
  Building (Elwynn) (TODO)', 24 'Darkmoon Faire Building (Mulgore) (TODO)': all `hardcoded` 1, `disabled` 0, occurence 525600,
  length 2592000, no start or end date. `gec` / `geg` = `game_event_creature` / `_gameobject`. No negative event rows, no
  `game_event_quest`, no event mail. Updates: the templates are re-imported (`20260510092659`, `20260508192404`) with the same
  script names; `20260507165648` replaces the quest rows (8223's base `PrevQuestId` 8223 becomes 0); `20261031221500` adds the
  Deadmines chest conditions on 7938. No update touches a faire spawn or `game_event` row.

## 1. Inventory

### 1.1 Units, objects, texts

| Site | Event | Creatures | Objects | Notes |
|---|---|---|---|---|
| Elwynn, map 0, about -9560, 80, 59 (Goldshire's field) | 4 | 30 | 130 | Silas 14823 (EventAI, gossip 6182), Sayge 14822 (`npc_sayge`), Selina 10445 (Elwynn only), Burth 14827, Gelvas 14828, Yebb 14829, Kerri 14832, Chronos 14833, Rinling 14841, Sylannia 14844, Stamp 14845 (EventAI), Lhara 14846, Paleo 14847, Carnie 14849 x2 (waypoints), Flik 14860 with frogs 14866, rams 14864 x2, Felinni 14865, Jubjub 14867 (EventAI), Hornsley 14868, cockatrices 14869 x4, Morja 14871 (EventAI), Cannon Trigger 15218, Maxima 15303; barker Melnan 14842 in Ironforge (-4982.7, -963.7, 501.7, waypoints) |
| Elwynn objects | 4 | | | Music Doodad 180335 (guid 28594), 14 Tonk Control Consoles 180524 (type 1, lock 1634, linked trap 180525 spell 24935), Cannon 180515 (type 10, spell 24832, at -9569.7, -13.0, 63.5), Cannon Target 180573, Burning Coals trap 181029 (spell 7897), Brazier 180053, tents and banners |
| Mulgore, map 1, about -1570, 150, -8 (below Thunder Bluff) | 5 | 25 | 95 | the Elwynn set without Selina, cockatrices x2; barker Kruban 14843 in Orgrimmar (1651.3, -4422.5, 15.9); Cannon 180452 (spell 24743) with Maxima and the trigger on top of Thunder Bluff (-1324.7, 87.0, 129.7); **no** consoles, no Burning Coals, no music doodad in the event |
| Mulgore, permanent | none | | 1 | Music Doodad 180335 guid **21** (-1563.9, 157.1, -7.8), no event link: it stands all year |
| Elwynn installation | 23 | 9 (carnies) | 69 | "Coming Soon" signs 179964 / 186253, crates, wagons |
| Mulgore installation | 24 | 6 (carnies) | 160 | the same kind |
| Summons | | Steam Tonk 15328 (`npc_steam_tonk`, faction 35, 100 hp / 100 mana, aura 27747), Tonk Mine 15368 (`npc_tonk_mine`), Mortar 16121 (`npc_tonk_mortar`) | | |

Texts: Silas's says 10153-10158, Stamp's 10133-10136, Morja's 10170; Sayge's gossip texts 7339, 7340, 7341, 7361, 7362, 7363,
7364, 7365, 7393; the carnies' 7354 / 7382 (menu 6201); Maxima's menu 6575; Morja's text 7401.

### 1.2 The way in

Both sites are open fields: Elwynn's on the road east of Goldshire, Mulgore's at the foot of Thunder Bluff, the Mulgore cannon
on the bluff's top (the lift). The barkers walk their capital's streets. Nothing is gated; the subject is the faire, so the cards
hop to each subject by `.go creature` / `.go object` on its spawn (gaps layer 2 FALLBACK, one hop per spot); the Thunder
Bluff lift is not walked.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | who drives the faire's scheduler: `.event 4`'s `Driven by:` line (`<core>` today, the module's name after the move) | `GE` (aaf3ad732) | the same line | the line, recorded; a forbid on `window/schedule` (nobody drives it) | M | equal today (D13) | df-week |
| W2 | Sayge's and the Steam Tonk's AI class (`.npc aiinfo`) tells the mode | `rs0` names | none (gossip / EventAI) | `.npc aiinfo` on Sayge, recorded per world | M | equal | df-sayge |

### 1.4 The scheduler, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | the four events are hardcoded; their windows (525600 / 2592000) are never read | `GE:645` | `ge` | | E | equal | |
| G2 | the week's state: even week Horde, odd week Alliance, Wednesday the installation, from the host's local time | `HE:445-461` | the core today; none after the move | `.event info 4/5/23/24`: exactly the week's one active, against the card's own computed state | M | D1 | df-week |
| G3 | every pass starts the week's event if down and stops the other three if up | `HE:416-433` | the core today; none after the move | after `.event stop <week's>`, it is back within one pass; after `.event start <other>`, it is gone within one pass | M | D1 | df-week |
| G4 | the scheduler runs only while event 4 is not disabled; `.event disable 4` freezes both sides and writes `game_event.disabled` to the DB | `GE:628-630`, `:149-150` | the core | | E | D9 | |
| G5 | the year boundary: Sunday 2028-12-31 (and 2034-12-31) is week 54, one Horde day between two Alliance weeks | `HE:452-456` | none | | U | D2 | |
| G6 | the pass cadence: the faire returns the default 86400 s; the pass comes at whatever other event's boundary is first (+1 s) | `GEh:30`, `GE:622-683`, `W:2820-2825` | the core | each pass time from the stop / start, recorded | M | equal | df-week (open check 6.1) |
| G7 | a GM `.event start` / `.event stop` of 4 / 5 / 23 / 24 does not stick: the next pass undoes it | `HE:416-433`, `Cmd:13012-13095` | the core today; after the move none (sticks) | as G3 | M | D1 | df-week |
| G8 | the calendar is the host's time zone (`localtime`) | `HE:449-451` | none | | E | equal | (open check 6.1) |
| G9 | the scheduler's `Enable` / `Disable` are empty; `FindMonthFirstMonday` is declared and never defined; 23 and 24 are named "(TODO)" | `HE:435-443`, `HEh:139-169`, `ge` | | | E | equal | (module defect 3) |
| G10 | a start spawns the event's creatures and objects, a stop despawns them | `GE:73-130` | `gec`, `geg` | `npc+` / `go+` of Silas, Sayge, the cannon at the start; `npc-` / `go-` at the stop | M | equal | df-elwynn, df-mulgore |

**The event in the lab** (the brief's questions):

- **Start and stop.** The scheduler forces its state at every pass (G3), so a card's `.event start 4` in a Horde week is undone
  within one pass. The freeze is `.event disable 4`: the scheduler runs only while 4 is not disabled (`GE:628-630`); with 4
  active and hardcoded the disable calls the empty `Disable()` (4 stays up), with 4 down it only sets the flag. `.event start`
  refuses a disabled event (`Cmd:13046-13051`), so a frozen card starts 4 as `.event enable 4`, `.event start 4`,
  `.event disable 4` (4 is down then: the enable and the disable only flip the flag). The disable is a DB write
  (`game_event.disabled`) that the Restore undoes with `.event enable 4`.
- **Mode-agnostic.** The site cards' Setup reads `.event 4` and freezes only while its `Driven by:` line names a driver (a build
  without the line: the core's scheduler, so it freezes). After the move a module-off world prints `window/schedule`: nothing
  drives the faire, the card does not freeze, and a plain `.event start` sticks. No conf knob (DECISIONS 1).
- **Already running.** One of the four is always up while a scheduler drives them. The Setup records the four as it found them
  (after the freeze), stops what the card does not want and starts what it does.
- **By itself.** On a world whose scheduler drives the faire: the week's event at boot and at every pass. On a rows world after the move: never (today the core's scheduler runs there too).
- **Nothing left running.** The Restore stops every active one of the four, undoes the freeze (`.event enable 4`), starts again
  what the Setup found and compares the four with that record (and 4 no longer disabled). A broken run's freeze is undone by
  the next card's Setup (`.event enable 4` first, answered `Event 4 is already enabled!` on a clean world).
- **Alone on the world.** Every card here is **alone on its world for `game_event` 4, 5, 23, 24** (global state: the events and
  the scheduler, and the site cards' freeze, a DB write that stops the scheduler for every player). They are "not with" each other and not with any card that starts those events.

### 1.5 The grounds, "L" (rows; equal on both modes)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Elwynn's 30 creatures and 130 objects come with 4 | the core | `gec4`, `geg4` | `npc+` Silas / Sayge / Selina, `go+` 180515 and 180335 | M | equal | df-elwynn |
| L2 | Mulgore's 25 and 95 come with 5 | the core | `gec5`, `geg5` | `npc+` Silas / Sayge, `go+` 180452 | M | equal | df-mulgore |
| L3 | the installations: carnies and crates with 23 / 24, the faire's NPCs absent | the core | `gec23/24`, `geg23/24` | `go+` 179964 or 186253, `npc-` Sayge | M | equal | df-elwynn (23), df-mulgore (24) |
| L4 | the barkers in Ironforge and Orgrimmar give 7905 (Alliance races 589) and 7926 (Horde races 434), both ended by Gelvas for tickets | the core | quest rows | the quest accepted at the barker, turned in at Gelvas, 5 tickets 19182 | M | equal | df-elwynn (7905), df-mulgore (7926) |
| L5 | Silas says one of 10153-10158 every 30-150 s | EventAI | `creature_ai_*` | a Silas chat line within 160 s | M | equal | df-elwynn |
| L6 | Stamp's food calls 10133-10136 | EventAI | rows | | E | equal | |
| L7 | the carnies' gossip: text 7382 while 4 or 5 is up (condition 946 = OR 944 / 945), else 7354; each text draws one of four broadcast texts | conditions | rows | the text at a carnie under 23 (one of 7354's four) and under 4 (one of 7382's four) | M | equal | df-elwynn |
| L8 | Selina's information gossip (Elwynn only) | rows | rows | | E | equal | |
| L9 | the vendors: Sylannia 4, Stamp 6, Lhara 25 (with the limited Darkmoon Ring 19302 and Necklace 19303), Paleo 30, Flik 3 | rows | `npc_vendor` | | E | equal | |
| L10 | limited items restock | the core | rows | | E | equal | |
| L11 | Mulgore lacks the consoles, Selina, the Burning Coals; 2 cockatrices against 4 | | rows | | E | equal | (rows note 2) |
| L12 | Burning Coals 181029 burns (spell 7897) | trap | rows | | E | equal | |

### 1.6 Tickets and quests, "Q" (rows; equal on both modes)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | the repeatable ticket turn-ins: Chronos 7881-7885, 7941; Kerri 7889-7893, 7939; Rinling 7894-7898, 7942; Yebb 7899-7903, 7943, 8222 / 8223 | the core | quest rows | one turn-in at Yebb with the items given by `.additem`, the tickets counted | M | equal | df-elwynn |
| Q2 | Gelvas's redemptions 7930-7936, 7940, 7981 | | rows | | E | equal | |
| Q3 | the four deck quests 7907, 7927-7929 at Paleo (the Darkmoon Card trinkets 19287-19290) | | rows | | E | equal | |
| Q4 | the fortune quests 7938 (Deadmines chest 180024) and 7944 (Wailing Caverns chest 180055): the chest hidden, shown for the whole instance once a player with the quest complete enters | `idm:156-173`, `iwc:91-109` | the dungeons' rows | the existing cards | M | per their sheets | dm-dmfchest, dm-dmfquest, wc-dmf-chest |
| Q5 | 7937 (Eastvale haystack 180025) and 7945 (Mulgore stump 180056), reward Mysterious Lockbox 19425 | | rows | | E | equal | |
| Q6 | 8223 follows 8222 (8222's `NextQuestId` 8223; the base's self-reference fixed by `20260507165648`) | | rows | | E | equal | |
| Q7 | Torta's Egg 40302 (Turtle's, Silas, 18-20; Swift Riding Turtle 23720, Darkmoon Faire +250) | | rows | | E | equal | |

### 1.7 Jubjub, "J" (rows and one core spell script)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| J1 | Morja hit by 14813 (the Dark Iron Ale Mug 11325) casts 23845 Attract Jubjub | EventAI | rows | the cast in the log after One uses the mug on her | M | equal | df-jubjub |
| J2 | Jubjub walks to point 8; Morja says 10170, gains the quest-giver flag; start script 10002 takes it away after 120 s; Jubjub idles and leaves after 10 s | EventAI, script | rows | the chat line, the quest offer, the flag gone after 120 s | M | equal | df-jubjub |
| J3 | Morja's text 7401 only while she is a quest giver (condition 14871) | conditions | rows | the text id before and after J1 | M | equal | df-jubjub |
| J4 | 7946 Spawn of Jubjub gives the egg 19462 and casts 23852 (`spell_item_jubling_cooldown`): Jubling Cooldown, no aura and no visual, the 7-day category cooldown (1071) of the egg's Hatch Egg 23851 | `si:1163-1174` | rows | the item; the egg used at once does not hatch (19462 kept, no 19450) | M | equal (core) | df-jubjub |

### 1.8 Sayge, "S" (`npc_sayge`, `rs0:725-857`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the hello: quest menu, then text 7393 if any of the eight buffs is on cooldown, else "Yes" and text 7339 | `rs0` GossipHello | none | the text id and the option count, fresh and after a fortune | M | D3, D4 | df-sayge |
| S2 | the questions: 7340 (four answers), then 7341 / 7361 / 7362 / 7363 (three answers each), mapping to eight buffs | `rs0` SendAction | none | each of the eight paths' texts | M | D4 | df-sayge |
| S3 | each answer casts its buff (23768 damage, 23769 resistance, 23767 armor, 23738 spirit, 23766 intellect, 23737 stamina, 23735 strength, 23736 agility) and puts a 2 h cooldown on it | `rs0` GossipSelect | none | the aura on One; the gate of S1 at the next hello; `.cooldown` between paths | M | D4 | df-sayge |
| S4 | "Thanks" casts 23765 and gives the fortune 19422; text 7365 | `rs0` | none | the item in the bags | M | D4 | df-sayge |
| S5 | the buffs' second effect (a missing spell 23770) is skipped | `si:1453-1460` | the core | | E | equal | |
| S6 | the buffs are world buffs | `Pl:154-170` | the core | | E | equal | |
| S7 | the cooldown outlives a logout (saved with the character) | the core | | | U | D3 | |

### 1.9 The music, "M" (`go_darkmoon_faire_music`, `gos:443-499`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| M1 | while 4 or 5 is up, the doodad plays 8440 to the players around it every 300 s | `gos` | none | `sound object 8440 at Darkmoon Faire Music Doodad` within 310 s | M | D5 | df-elwynn |
| M2 | the first play 1 s after the doodad loads | `gos` | none | | U | D5 | |
| M3 | the permanent Mulgore doodad (guid 21) plays whenever 4 **or** 5 is up: in Alliance weeks the empty Mulgore field has music | `gos`, rows | none | with 4 up and 5 down, the sound at guid 21 | M | D5 | df-mulgore |
| M4 | who comes after a tick waits up to 300 s | `gos` | | | E | equal | |

### 1.10 Steam Tonks, "T", and the cannon, "C"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | a console 180524 fires its trap 180525: 24935 Summon RC Tank casts 24934 and, 2 s later, 24936 | trap | `spell_scripts` 24935 | 24935's root on the lead, the tonk 15328 seen (24934 and 24936 are triggered without a visual: not on the wire) | M | equal | df-tonk |
| T2 | 24936 finds a Steam Tonk within 5 yd, sets its bar (24933, 25003, 27746 and one of 25026 / 25027 / 27759 / 25024 at random) and charms it with 24937 (the aura sits on the tonk) | `SE:3776-3811` | the core | the pet bar's slot names (Cannon, Mortar, Nitrous Boost, one of Activate MG Turret / Flamethrower / Shield Generator / Drop Mine; the 1.12 API gives names, not ids), 24937 on the tonk | M | equal | df-tonk |
| T3 | a tonk without a controller kills itself (checked every tick after 3 s) | `rs0:651-689` | none | the tonk's `hp- 0/` or `gone` within 5 s of the release (a GM `.unaura 24937`) | M | D6 | df-tonk |
| T4 | losing 24937: the tonk casts 27771, the player is stunned (9179), 24935 is removed, the console is ready again | `ss:416-439` | the core | 27771, the stun, the root gone, a second tonk from the same console | M | equal | df-tonk |
| T5 | 24933 Cannon casts 27766 on the target | `ss:315-325` | the core | the press recorded only: 24933's targets are Steam Tonks (15328) in a 60° front cone, so one lead's lone tonk fires at nothing (section 3) | M | equal | df-tonk (recorded) |
| T6 | 25003 summons a Mortar 16121 that casts 27745 at 1.5 s and leaves 5 s later | `rs0:608-649` | none | the summon, the cast, the despawn | M | D6 | df-tonk |
| T7 | 25024 drops a Mine 15368: armed after 3 s, it blows (25099) on a Steam Tonk within 2 yd and leaves | `rs0:551-606` | none | the mine seen, 25099 cast on the tonk standing on it (25024 drops it under the caster), the mine gone; the bar's Drop Mine when drawn, else the tonk casts 25024 by a GM `.cast self` | M | D6 | df-tonk |
| T8 | 25026 / 25027 drain 10 mana a tick and drop at no mana | `ss:345-363` | the core | the aura on the tonk, gone at no mana (the bar's slot when drawn, else 25027 by a GM `.cast self`) | M | equal | df-tonk |
| T9 | Nitrous Boost drains, the passive regenerates | `SA:1316-1336` | the core | | E | equal | |
| T10 | 27745 and 25099 never hit a player | `Sp:7855-7860` | the core | One's health unchanged by the own mortar | M | equal | df-tonk |
| T11 | the tonk: faction 35, 100 hp, 100 mana | rows | rows | | E | equal | |
| T12 | the tonk ignores aggro, line of sight and attacks | `rs0` | none | | E | D6 | |
| T13 | the 3 s timer is never reset (a check every tick after it) | `rs0` | | | E | D11 | (module defect 4) |
| C1 | the cannon (type 10) casts Cannon Prep (24832 Elwynn, 24743 Thunder Bluff); after 3.2 s the custom animation and 24731 Fire Cannon | `SA:1269-1272`, `:4210-4220` | the core | Cannon Prep's aura on the lead; 24731 is triggered without a visual (never on the wire), read through C2's wings | M | equal | df-elwynn, df-mulgore |
| C2 | 24731 hits the Faire Cannon Trigger 15218, which casts 24742 Magic Wings on the player | `si:1151-1161` | the core | the wings on the lead, the trigger's cast and the landing point recorded | M | equal | df-elwynn, df-mulgore |
| C3 | Maxima's "How do I use the cannon?" (menu 6575) | rows | rows | | E | equal | |
| C4 | the Cannon Target 180573 | rows | rows | | E | equal | |

### 1.11 Parity differences (D)

| D | What | C++ | Rows today | R1 | Class |
|---|---|---|---|---|---|
| D1 | the scheduler (G2, G3, G7) | the week's event, forced every pass | the core's scheduler until the move (equal today: df-week carries no `expect_fail`); then nothing starts the faire | not expressible: no weekday, week or parity condition (`Cnd`); a creature-held timer only runs while its grid is loaded | rows wrong after the move, until C1 |
| D2 | the year-boundary day (G5) | week 54 on 2028-12-31 | | C1 copies the formula | open (DECISIONS 3) |
| D3 | Sayge's gate on any of eight cooldowns (S1, S7) | `HasSpellCooldown` | | no cooldown condition; an aura condition differs once a buff is cancelled | rows wrong until C2 |
| D4 | Sayge's questions, buffs, cooldown, fortune (S2-S4) | `rs0` | quest menu only | `gossip_menu_option` rows, CAST and ADD_SPELL_COOLDOWN 57 scripts | rows wrong (R1) |
| D5 | the music (M1-M3) | every 300 s while 4 or 5 is up | silent | a spawn-state loop on guids 28594 and 21: PLAY_SOUND 16 flag 0x2 (`Obj`, the same call) under ACTIVE_GAME_EVENT 4 or 5 | rows wrong (R1) |
| D6 | the tonk trio (T3, T6, T7, T12) | `rs0` | inert summons (the tonk never dies, the mortar never fires, the mine never blows) | EventAI rows: tonk a repeat timer, IS_CHARMED 79 reversed, DEAL_DAMAGE 48; mortar a timer cast and despawn; mine a timer arm and OOC_LOS on entry 15328 within 2 yd (open check 6.5) | rows wrong (R1) |
| D7 | the core's named spell scripts (S5, T4, T5, T8, J4, C2) | the core | the core | | equal on both |
| D8 | the core's spell switches (T2, T9, T10, C1) | the core | the core | | equal on both |
| D9 | the GM freeze (G4) | `.event disable 4` freezes the scheduler | the same today; after the move `.event disable 4` stops 4 | the cards freeze only while `Driven by:` names a driver (1.4) | accepted (the cards' gated freeze) |
| D10 | the grounds, quests, vendors, EventAI, conditions (L, Q, J) | rows | rows | | equal on both |
| D11 | the tonk's self-kill timing (T3, T13) | within a tick after 3 s | | a 3 s first timer then 500 ms repeats | accepted (within 0.5 s) |
| D12 | the fortune chests (Q4) | the dungeon modules | per their sheets | | equal on both |
| D13 | the world proof (W1) | `Driven by: <core>` | the same today; after the move, module off: `window/schedule` | | equal on both today |

### 1.12 Out of scope

- Speedy's Jukebox (GO 1000055) option "Play 'Darkmoon Faire'" (`random_scripts_1.cpp:720`): a jukebox track, not the faire.
- The Darkmoon Card items, the Darkmoon Faire Tabard 23710 and the Darkmoon Dancing Bear 81102 (item rows): player items.
- The holiday ids 374 / 375 (`SharedDefines.h:1051-1053`), the quest sort 364 (`:1087`): shared enums.
- Leprithus, Moonbrook and Toasting Goblets (the brief's other events): their own tasks.

### 1.13 Under the loaded module (what R1's rows do on a C++ world)

Every R1 loop and EventAI row is gated by SCRIPT_LOADED 62 **reversed** on its subject (the Fireworks pattern): with
the module loaded, `npc_sayge`, `go_darkmoon_faire_music` and the tonk names answer, so no row runs. The gossip options of S2-S4
carry the same condition. Nothing doubles; a wip check on i1 proves it (one sound per 300 s, one buff per answer, 7.4).
C1's calendar rule, once it exists, must stand down on a C++ world while the module's scheduler runs (DECISIONS 2).

## 2. Existing cards (read)

| Card | Where | Touches | Verdict |
|---|---|---|---|
| none of the flat cards | `Claude outputs/karty/test/*.toml` | grep for Darkmoon, faire, Sayge, Tonk, 14822, 180335, 180524, 180024, 180055, 7938, 7944: only false hits (a29 / b294p* `.go creature 87938` = Viscidus's guid) | no overlap |
| dm-dmfchest | `test-cases/Deadmines/_events/dm-dmfchest` | chest 180024 hidden without 7938 | keep (Deadmines' module, Q4) |
| dm-dmfquest | `test-cases/Deadmines/_events/dm-dmfquest` | chest 180024 shown with 7938 complete | keep (Q4) |
| wc-dmf-chest | `test-cases/Wailing-Caverns/_events/wc-dmf-chest` | chest 180055 with 7944 | keep (Q4) |
| at-felstone | `test-cases/Alahthalas/...` | the token `sayget` (a "say get" check) | false hit |

## 3. Gap classes (every E and U line)

| Class | Rows | Why |
|---|---|---|
| unreachable by a card | G5, M2, S7 | a date in 2028, a tick at the doodad's load, a logout across 2 h |
| reachable only in part | T5 | 24933 hits only a second Steam Tonk in its front cone; one lead has one tonk, so the press is recorded and 27766 is not judged (equal on both modes: core spell code) |
| equal by reading | G1, G4, G8, G9, L6, L8, L9, L10, L11, L12, Q2, Q3, Q5, Q6, Q7, S5, S6, M4, T9, T11, T12, T13, C3, C4 | the same rows or the same core code on both modes; no clause can fall on one only (G4 is a DB write on a shared world; T12 and T13 are folded into T3's check) |

## 4. Party

One character per card, no bot party: nothing is fought. Steam Tonks fight each other, not players (T10). Judging under
**`.gm off`**: with `.gm on` the server shows a GM unspawned objects, so every `go+` / `go-` and `npc+` / `npc-` check waits 2 s
after `.gm off`.

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| df-week | **One** | GM commands only, no site; One by default |
| df-elwynn, df-sayge, df-tonk, df-jubjub | **One** | Elwynn and Ironforge: Alliance content (7905 is Alliance races only) |
| df-mulgore | **Orko** | Mulgore, Thunder Bluff, Orgrimmar: Horde content (7926 is Horde races only; Thunder Bluff's guards) |

## 5. Card plan (6 cards)

| Card | Title | Folder | Lead | Starts / stops game_event | C++ run | Rows run | Measures | Est |
|---|---|---|---|---|---|---|---|---|
| df-week | Darkmoon Faire: the week's faire, kept by the scheduler | `_events` | One | **yes**: stops and starts 4 / 5 / 23 / 24, the scheduler running (never frozen) | i1 | i3: none today (D1 equal); `expect_fail` after the move (D1, until C1) | W1, G2, G3, G6, G7 | 21 min |
| df-elwynn | Darkmoon Faire: the Elwynn grounds, the barker, the cannon and the music | `Elwynn` | One | **yes**: 23, then 4 (frozen) | i1 | i3 (M1 `expect_fail`, R1) | G10, L1, L3, L4, L5, L7, Q1, M1, C1, C2 | 19 min |
| df-sayge | Darkmoon Faire: Sayge's fortunes | `Elwynn` | One | **yes**: 4 (frozen) | i1 | i3 (`expect_fail`, R1 / C2) | W2, S1, S2, S3, S4 | 13 min |
| df-tonk | Darkmoon Faire: the Steam Tonks | `Elwynn` | One | **yes**: 4 (frozen) | i1 | i3 (T3, T6, T7 `expect_fail`, R1) | T1-T8, T10 | 11 min |
| df-jubjub | Darkmoon Faire: Morja and Jubjub | `Elwynn` | One | **yes**: 4 (frozen) | i1 | i3 | J1-J4 | 7 min |
| df-mulgore | Darkmoon Faire: the Mulgore grounds, the barker, the bluff's cannon | `Mulgore` | Orko | **yes**: 24, then 5, then 4 for M3 (frozen) | i1 | i3 (M3 `expect_fail`, R1) | G10, L2, L3, L4, M3, C1, C2 | 16 min |

One card per subject for both modes: no `-cpp` twin. Every clause expects the C++ value. **Event ids:** 4 (Elwynn), 5 (Mulgore),
23 (Elwynn installation), 24 (Mulgore installation). **Worlds:** lab only (i1 C++, i2 as its spare; i3 rows); never w1 / w2: a
world-wide event on a shared world. **Within one world** every card is alone for `game_event` 4, 5, 23, 24 (1.4); the six run
one after another. **Split across worlds:** yes; the C++ and the rows run share nothing.

**The site cards' Setup (both modes, one world config):** `.event enable 4` (a broken run's freeze undone); read `.event 4`;
`.event disable 4` while its `Driven by:` line names a driver (1.4); read the four and record them; `.event stop` each active one
the card does not want; `.event start` the one it wants (4 frozen: enable, start, disable); read the four again; `.gm off`; wait
2 s; `npc+` / `go+` in the steps. **Restore:** read the four; stop every active one; `.event enable 4` when the card froze it;
start what the Setup found; read the four and compare with the record (and 4 not disabled).

**df-week (i1, never frozen):** the Setup undoes a left freeze (`.event enable 4`) and, if it had to, waits up to 130 s for a
pass to put the week back; the Lua computes the week's state from `date("*t")` (yday, wday; the formula of `HE:452`), the Setup
reads the four; clause 1: exactly that one is active; clause 2: `.event stop` it, then `.event info` shows it active again within
one pass (anchor on the stop; the wait is open check 6.1); clause 3: `.event start` another, gone within one pass. On a Wednesday
the card reads 23 / 24. W1: `.event 4`'s `Driven by:` line recorded and never `window/schedule`. On i3 the steps carry no
`expect_fail` today (the core's scheduler runs there); after the move they carry one naming D1 (until C1).

### 5.1 Card spec (for the Sonnet builder)

- **df-elwynn:** start 23 → `go+` 179964 / `npc+` carnie, `npc-` Sayge, carnie text 7354 (L3, L7); stop 23, start 4 → `npc+`
  Silas, Sayge, Selina, `go+` 180515, 180335 (G10, L1); carnie text 7382 (L7); a Silas chat line within 160 s (L5); `sound object
  8440 at Darkmoon Faire Music Doodad` within 310 s (M1); one Yebb turn-in with `.additem` of its items (Q1); hop to Ironforge,
  walk to Melnan, accept 7905, hop back, turn in at Gelvas, 5 tickets (L4); use the cannon: 24832, 24731, 24742 on One (C1, C2);
  stop 4 → `npc-` Silas (G10).
- **df-sayge:** start 4; `.npc aiinfo` Sayge recorded (W2); hello: 7339 and the "Yes" option (S1); for each of the eight paths:
  `.cooldown` clears One's cooldowns (`Cmd:644`, open check 6.7), the path's texts (S2), the buff (S3), the next hello's 7393
  (S1); finally "Thanks": 19422 in the bags, text 7365 (S4).
- **df-tonk:** start 4; hop to a console, use it: 24935's root, the tonk seen, 24937 on it (T1, T2); the bar's slot names
  (T2); the bar's Cannon pressed, 24933 recorded (T5: no second tonk); Mortar: 16121 seen, 27745, gone, never on One (T6, T10);
  Drop Mine (the bar's when drawn, else the tonk casts 25024 by `.cast self`): 15368 seen, 25099 on the tonk, gone (T7, T10);
  the drain (the bar's MG Turret / Flamethrower when drawn, else 25027 by `.cast self`): the aura on the tonk, gone at no mana
  (T8); release by `.unaura 24937` on the tonk: 27771, 9179 on One, 24935 gone (T4), the tonk dead within 5 s (T3); the console
  again: a second tonk, released too (T4).
- **df-jubjub:** start 4; Morja's text 7401 absent; `.additem 11325`; use it on Morja: 23845 (J1); Jubjub walks, Morja's 10170,
  the quest offer (J2, J3); turn in 7946: 19462; the egg used at once stays unhatched (23852's cooldown, J4); 120 s later the offer
  gone (J2). The Setup clears 7946 (`.quest remove`) and a past run's eggs.
- **df-mulgore (Orko):** start 24 → `go+` 186253, carnies (L3); stop 24, start 5 → `npc+` Silas, Sayge (G10, L2); hop to
  Orgrimmar, walk to Kruban, 7926 (L4), turn in at Gelvas; a hop to the bluff's cannon 180452: 24743, 24742 (C1,
  C2); stop 5, start 4 → at guid 21 `sound object 8440` within 310 s (M3); the Restore stops 4.
- **Timers:** no scaled timer; the longest waits are the 300 s music tick and the 120 s Jubjub flag.

## 6. Open checks (the lab, read-only)

1. On i1, i2, i3: the host's time zone of `mangosd` (the calendar of G2, G8) and the event pass cadence (`W:2820-2825`): which
   event sets the smallest delay on a lab world today (df-week's waits).
2. Whether i3 loads `mod-miscellaneous` (`.npc aiinfo` on Sayge and a summoned Steam Tonk): if it does, D3-D6 are not visible
   there today and the i3 run is not a rows run (memory "rows world module Enable").
3. `game_event` 4, 5, 23, 24 on each lab world: `hardcoded` 1 and `disabled` 0 (a past `.event disable 4` would have frozen the
   faire), and their `game_event_status` rows.
4. The faire's spawn counts on i1 and i3 against the base (30 / 130, 25 / 95, 9 / 69, 6 / 160; guid 21 present).
5. EventAI's OOC_LOS (`EVENT_T_OOC_LOS` 10) on a summoned mine: can it be narrowed to entry 15328 by a condition (R1's mine row).
6. Whether the wire tap prints `sound object 8440` for the doodad (SMSG_PLAY_OBJECT_SOUND, as Fireworks' C2).
7. `.cooldown` (SEC_DEVELOPER, `Chat.cpp:929`) clears One's Sayge cooldowns on the lab account; `.quest remove` and
   `.cast self <id> triggered` (both SEC_DEVELOPER) work there too.
8. Whether the lab builds print `.event <id>`'s `Driven by:` line (fork/1181dev aaf3ad732 or later); without it the site cards
   freeze anyway (the core's scheduler) and df-week's W1 has nothing to read.
9. Whether `CastPetAction` presses a pet-bar slot under benilla's protected-call gate (no green card uses it yet); df-tonk's
   Cannon / Mortar steps and the `df pet` lines show it.

## 7. Notes for the first runs

1. Run the six alone per world, one after another, any order; no conf change between them.
2. A red on a site card in the first minute is the scheduler first: read `.event 4`'s `Driven by:` line and the `df freeze` /
   `df found` lines in the log.
3. df-tonk's slot 4 is a random draw: the bar line records it; the mine and the drain are cast by GM `.cast self` when not drawn.
4. A run that broke before its Restore leaves 4 disabled: the next card's Setup undoes it (`Event 4 is enabled!` in its log).
5. The wip check of R1 on i1 (1.13): one sound per 300 s at guid 28594, one buff per answer.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| df-week | W1, G2, G3, G6, G7 |
| df-elwynn | G10, L1, L3, L4, L5, L7, Q1, M1, C1, C2 |
| df-sayge | W2, S1, S2, S3, S4 |
| df-tonk | T1, T2, T3, T4, T5, T6, T7, T8, T10 |
| df-jubjub | J1, J2, J3, J4 |
| df-mulgore | G10, L2, L3, L4, M3, C1, C2 |
| existing (dm-dmfchest, dm-dmfquest, wc-dmf-chest) | Q4 |

All 36 M rows are read by a card.

### 8.2 Module defects and rows defects

**Module defects** (today's C++, to carry into the module as written unless DECISIONS say otherwise):

1. (low) The music checks 4 **or** 5, and the Mulgore doodad (guid 21) is permanent: Mulgore has music in Alliance weeks (M3).
2. (low) The music plays only to who stands there at the 300 s tick (M4): an arrival waits up to five minutes.
3. (doc) The scheduler's empty `Enable` / `Disable`, the undefined `FindMonthFirstMonday`, the "(TODO)" event names (G9).
4. (low) `npc_steam_tonk`'s timer is never reset: after 3 s the check runs every tick (T13); harmless.
5. (medium, lab) `.event disable 4` is the scheduler's only off switch, it freezes both sides and writes the DB (G4, D9).
6. (note) The year-boundary day 2028-12-31 (G5, D2).

**Core notes** (not counted): `GameEventScript` is looked up by the event id, not a script id (`GE:99`, `:123`, `:633`); no
module can attach to a hardcoded event through it today.

**Rows defects:**

1. (high) D1, D3-D6: the rows have no faire behaviour beyond spawns, quests and EventAI (R1, C1, C2).
2. (low, rows content) Mulgore lacks the Steam Tonk consoles, Selina and the Burning Coals, and has 2 cockatrices to Elwynn's 4
   (L11): equal on both modes, not a parity defect; recorded for the owner.

**The rows package plan R1** (`df-rows`, one package after the module, ids **5504001-5504099**, checked free in fork/1181dev
`sql/` and `modules/`, every fork branch's `test-cases/`, and the board; 5503901-5503999 is Easter's checked block):

| Ids | Rows |
|---|---|
| 5504001-5504019 | Sayge: `gossip_menu_option` for 7339, 7340, 7341, 7361, 7362, 7363, 7364 (18 options), conditions SCRIPT_LOADED 62 reversed |
| 5504021-5504029 | Sayge: eight answer scripts (CAST the buff, ADD_SPELL_COOLDOWN 57 for 7200 s, the 7364 menu) and the "Thanks" script (CAST 23765, menu 7365) |
| 5504031-5504035 | the music: spawn-state loops on guids 28594 and 21 (PLAY_SOUND 16 8440 flag 0x2, 300 s), condition OR(ACTIVE_GAME_EVENT 4, 5) |
| 5504041-5504049 | the tonk trio's EventAI (tonk: 3 s, then 500 ms repeats, IS_CHARMED 79 reversed, DEAL_DAMAGE 48 max health; mortar: 1.5 s CAST 27745, 5 s despawn; mine: 3 s arm, OOC_LOS 2 yd on 15328, CAST 25099, despawn) |
| 5504051-5504059 | conditions shared by the rows above |
| 5504061-5504069 | reserved for C1's calendar rows on 4 / 5 / 23 / 24 |
| 5504071-5504079 | reserved for C2's gate on Sayge's hello |

**Core requests:**

- **C1** a calendar rule for `game_event`: active by local week parity and weekday (the formula of `HE:452`, Wednesday
  excluded or alone), frozen by the same `.event disable 4` as the scheduler, standing down while the module's scheduler runs.
- **C2** a spell-cooldown condition: "the player has any of these spells on cooldown" (Sayge's gate, S1).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| # | Question | Answer for these cards |
|---|---|---|
| 1 | can a check fall? | yes: on i3 today the scheduler, Sayge, the music and the tonk trio are red; a wrong week or a missing NPC is red on C++ |
| 2 | GM-only setup? | the event start / stop (no player can start the faire); the scheduler's own start is df-week's subject |
| 3 | reachable places? | open fields, city streets, the bluff's cannon; one `.go creature` / `.go object` per spot |
| 4 | which world? | W1 and W2 recorded; i1 / i3 only (open check 6.2) |
| 5 | shortcuts? | `.additem` for a turn-in's items and the mug; `.cooldown` between Sayge's paths; `.quest remove` of the non-repeatable quests; `.cast self` for the tonk's undrawn mine / drain; `.unaura 24937` for the release; no fight |
| 6 | anchored? | on the `.event` replies, `npc+` / `go+`, the casts; the waits are the server's ticks, never the client's seconds |
| 7 | scaled? | no |
| 8 | what is not seen? | the cannon's flight arc, the music's loudness; no eyes clause: the wire carries the sound id and the casts |
| 9 | console? | `forbid_err` from the Setup |
| 10 | stale? | `depends` on the module, `HardcodedEvents.cpp` (until it leaves), `GameEventMgr.cpp` (the freeze, `Driven by:`), R1's update |
| 11 | setup work? | one hop per spot; the freeze (gated on `Driven by:`) and its undo; the lead's quests, eggs, buffs and cooldowns cleared |
| 12 | faction? | One for Elwynn and Ironforge, Orko for Mulgore, Thunder Bluff and Orgrimmar (4.1) |

## 9. Module plan (`mod-event-darkmoon-faire`)

The owner decided the module (2026-11-23). The plan follows the module pattern of `mod-event-fireworks-show`: the scripts
register under the names the world database gives, behind `mod-event-darkmoon-faire.Enable`; off, the names find no script.

### 9.1 What moves into the module

| Piece | From | Lines |
|---|---|---|
| `DarkmoonFaire` (`Update`, `Enable`, `Disable`, `GetDarkmoonState`) | `HE:411-461` | 51 |
| `DarkmoonState`, `DMFValidEvent`, `struct DarkmoonFaire` (without the dead `FindMonthFirstMonday`) | `HEh:139-169` | 31 |
| its line in `LoadHardcodedEvents` | `HE:1549`, `:1554` | 2 (removed) |
| `go_darkmoon_faire_music` and its registration | `gos:443-499`, `:627-631` | 62 |
| `npc_tonk_mine`, `npc_tonk_mortar`, `npc_steam_tonk` and their registrations | `rs0:551-689`, `:2692-2705` | 153 |
| `npc_sayge` and its registration | `rs0:725-857`, `:2713-2717` | 138 |
| the ContentData line | `rs0:41` | 1 |
| **total moved** | | **about 436** (82 from the core, 354 from `mod-miscellaneous`) |
| new: loader, conf (`Enable`; no lab knob, see DECISIONS 1), README | | about 60 |

### 9.2 What stays in the core, and why

| Piece | Where | Lines | Why |
|---|---|---|---|
| the `game_event` machinery (`StartEvent`, `StopEvent`, `EnableEvent`, `Update`, the spawn pools, `.event` commands) | `GE`, `Cmd` | shared | every event uses it |
| `WorldEvent` and the other hardcoded events (Elemental Invasion, Leprithus, Moonbrook, Dragons of Nightmare, Fireworks, Toasting Goblets, Scourge Invasion, War Effort) | `HE`, `HEh` | the rest of 1556 / 356 | other events; none of them has moved its scheduler yet |
| the named spell scripts: cannon fire, jubling cooldown, Sayge's dark fortune, steam tonk cannon, vehicle mana drain, controlling steam tonk | `si:1151-1174`, `:1453-1460`; `ss:315-325`, `:345-363`, `:416-439`; 7 registration lines | 92 | a rows world (module off) still needs them and rows cannot replace a spell script; they hold no faire state |
| the spell-switch cases: 24936 RC Tank Control, Cannon Prep, Nitrous Boost, Steam Tank Passive, the player immunity to 27745 / 25099 | `SE:3776-3811`, `SA:1269-1272`, `:1316-1336`, `:4210-4220`, `Sp:7855-7860` | 78 | inside the core's spell switches; not movable without a hook per spell |
| the eight Sayge buffs in the world-buff list; Twisting Nether | `Pl:154-170`, `:22132-22133` | 10 | player code |
| the holiday ids and the quest sort | `SharedDefines.h:1051-1053`, `:1087` | 4 | shared enums |
| **a new hook** to register and unregister a `WorldEvent` from a module | `GE`, `GEh` | about 20 (new) | the scheduler can leave only through it (9.4) |

### 9.3 What stays in the dungeon modules

| Piece | Where | Lines | Why |
|---|---|---|---|
| the Deadmines fortune chest 180024 (hidden, shown with 7938 complete) | `mod-deadmines`: `idm:156-173`, `mod_deadmines.h:28`, `:35` | about 20 | an instance script, keyed on the quest, not on the faire's events; dm-dmfchest / dm-dmfquest cover it |
| the Wailing Caverns fortune chest 180055 (with 7944) | `mod-wailing-caverns`: `iwc:91-109`, `def_wailing_caverns.h:28`, `:32` | about 20 | the same pattern; wc-dmf-chest covers it |

### 9.4 Risks of the move

1. **No event module holds a scheduler today.** Every event's scheduler is still in `HE` on fork/1181dev (the brief's "the way
   the other events did" holds for scripts, not schedulers). Two ways out: (H) a core hook that adds the module's `WorldEvent` to
   the core's hardcoded list (keeps the pass cadence and the `.event disable 4` freeze exactly); (W) a `WorldScript::OnUpdate`
   driver (`ScriptObjects.h:76`, `World.cpp:2943`) that calls `StartEvent` / `StopEvent` itself, with the four events left
   `hardcoded` 1: it runs every world tick instead of every pass, and `.event disable 4` then **stops** 4 instead of freezing it
   (`GE:166-169`). H keeps behaviour; Leprithus and Moonbrook (zone modules) need the same hook.
2. **Runtime unload.** `module unload` (DynamicModules) must take the `WorldEvent` out of the core's list before the library goes,
   or the next pass calls freed code.
3. **Windows exports.** The module calls `GameEventMgr` (`StartEvent`, `StopEvent`, `IsActiveEvent`, `IsValidEvent`) and the new
   hook: the exe must export them, or the world hangs at load (memory "Windows module exports"); ship the exe with the module.
4. **`hardcoded` must stay 1.** With 0 and no C1, the window (length 2592000 over occurence 525600) is always open: all four
   events would run at once.
5. **Double registration.** `mod-miscellaneous` must lose the four names in the same commit; a name registered twice binds one
   at random.
6. **Rows worlds.** `Enable = 0` on i3 and w1; a repoint resets the conf from `conf.dist` (memory), so the lab overlay sets
   `Enable` again after each repoint.
7. **The rows twin of the scheduler** needs C1; once the scheduler is the module's, D1 is "rows wrong" and df-week gets
   `expect_fail` on i3 (today it carries none: the core's scheduler runs there).
8. **Sayge's twin** needs C2 for the cooldown gate (D3).
9. **No task names** in the module's code, conf or SQL comments; the README states "local only, not for the core".

## DECISIONS (for the reviewer; the default first)

1. The lab switch for the site cards. **Settled at the card review:** the module has no knob (`Enable` only), so the cards
   use the freeze, made mode-agnostic: `.event disable 4` only while `.event 4`'s `Driven by:` line names a driver, undone by
   the Restore (`.event enable 4`) and healed by every Setup. df-week never freezes. One world config for all six.
   - (Was the default: a conf knob `mod-event-darkmoon-faire.Scheduler`, 0 on the lab overlay; not built.)
2. The scheduler's exit from the core.
   - Default: H, the register / unregister hook (about 20 core lines, shared with Leprithus and Moonbrook).
   - Alternative: W, a `WorldScript::OnUpdate` driver (no core change; the freeze becomes a stop).
3. The year-boundary day (D2).
   - Default: record it; the module and C1 copy the formula.
   - Alternative: count weeks from a fixed Sunday (the alternation holds across years), the module and C1 the same.
4. The Mulgore music in Alliance weeks (module defect 1).
   - Default: record; R1 copies it (OR of 4 and 5 on both doodads).
   - Alternative: the doodad checks its own site's event (4 for guid 28594, 5 for guid 21).
5. Mulgore's missing tonk consoles (rows defect 2).
   - Default: a note for the owner.
   - Alternative: a world update copying the Elwynn consoles to Mulgore.

## Counts

63 mechanic rows: M 36, E 24, U 3. All 36 M are read by a card (35 by the six new cards, Q4 by the three existing cards; W1
and G6 are recorded by df-week, T5's press by df-tonk).

| Class | Rows |
|---|---|
| M (36) | W1, W2, G2, G3, G6, G7, G10, L1, L2, L3, L4, L5, L7, Q1, Q4, J1, J2, J3, J4, S1, S2, S3, S4, M1, M3, T1, T2, T3, T4, T5, T6, T7, T8, T10, C1, C2 |
| E (24) | G1, G4, G8, G9, L6, L8, L9, L10, L11, L12, Q2, Q3, Q5, Q6, Q7, S5, S6, M4, T9, T11, T12, T13, C3, C4 |
| U (3) | G5, M2, S7 |

D: 13:

| Class | Count | D |
|---|---|---|
| rows wrong | 5 | D1, D3, D4, D5, D6 |
| open | 1 | D2 |
| accepted | 2 | D9, D11 |
| equal on both | 5 | D7, D8, D10, D12, D13 |

Module defects: 6 items (medium 1, low 3, doc 1, note 1). Rows defects: 2 (high 1, low 1). Rows wip: **needed** (R1, one
package `df-rows`, ids 5504001-5504099, after the module); core requests C1 (calendar rule), C2 (cooldown condition).

Old cards: none of the flat cards; three fork cards on the fortune chests, kept (section 2).

Open checks: 9 (6.1-6.9).

New cards: 6:

| Folder | Cards | Lead |
|---|---|---|
| `_events` | df-week | One |
| `Elwynn` | df-elwynn, df-sayge, df-tonk, df-jubjub | One |
| `Mulgore` | df-mulgore | Orko |
