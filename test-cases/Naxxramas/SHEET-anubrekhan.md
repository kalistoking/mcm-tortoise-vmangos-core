# SHEET: Anub'Rekhan (15956, guid 88346) with two Crypt Guards (16573)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_anubrekhan.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| AR-M1 | two Crypt Guards stand in the room and join the pull | :96-111, :178-186 | naxx-anubrekhan-guards (green on w1, q452), naxx-anubrekhan-impale | green on w1 (run 20261208-161858) |
| AR-M2 | Impale 28783 at a random player, first at 12..18 s, again 12..18 s | :62, :288-306 | naxx-anubrekhan-impale-first (green on w1, q453), naxx-anubrekhan-impale | green on w1 (run 20261208-162145) |
| AR-M3 | Locust Swarm 28785 at 80..120 s, again 90..110 s, with a third Crypt Guard | :64-66, :329-352 | naxx-anubrekhan-locust (one card for both worlds at the world factor 4.00, no SQL window; the Swarm casts only, not the third guard; green on w2, q501, 8/0/0, 2026-12-09; w1 not run yet) | newest results: naxx-anubrekhan-locust w1 q730 8/0/0 / w2 q730 8/0/0 (all green, chain tables, 2026-12-12). Earlier: U: w2 green |
| AR-M4 | Corpse Explosion of a dead guard: 10 Corpse Scarabs, 20..80 s | :315-327, :213-243 | naxx-anubrekhan-corpse (green on w1, q512, 7/0/0, 2026-12-09) | newest results: naxx-anubrekhan-corpse w1 q980 8/0/0 / w2 q980 8/0/0 (all green, chain tables, 2026-12-12). Earlier: U: green on w1 Green on both worlds (w2 q682, w1 q683, 7/0/0, pin 8831773ea); the guard's death is read from the wire (`hp- 16573 0/`), not from the client's target, because the melee loop re-targets within 0.3-1.4 s of the kill (q679, q680). Extended (q975, pin 30cd2281c): a second guard killed at 110 s explodes on its own (ten more scarabs). The first build also forbade scarabs in the 9 s after its death; that was wrong: once the 20..80 s timer has run out with no dead guard the module retries every 10..20 s (boss_anubrekhan.cpp:331-339), so the explosion can come at any moment from 0 to about 28 s after the death, on both worlds (w1 2.4 s, w2 23 s). The forbid is gone. |
| AR-M5 | wipe: home sets FAIL, the guards respawn | :114-135 | naxx-anubrekhan-reset (green on w1, q483, 8/0/0, 2026-12-09) | newest results: naxx-anubrekhan-reset w1 q730 8/0/0 / w2 q730 8/0/0 (all green, chain tables, 2026-12-12). Earlier: U: green on w1 |
| AR-M6 | the pull (slot 0 = 1, door 533008 shut); the first player he kills: slay line and scarab burst 28864 | :183-189, instance_naxxramas.cpp:1195-1224 | naxx-anubrekhan-slay-done | green w1+w2 (q719, b20edd3d1) |
| AR-M7 | the wipe by a death (slot 0 = 2, door open); his death (slot 0 = 3, door open) | :114-135, :191-195 | naxx-anubrekhan-slay-done | green w1+w2 (q719, b20edd3d1) |
| AR-L1 | Locust Swarm brings a third Crypt Guard (the old a30-d6 Krok 2) | :329-352 | naxx-anubrekhan-locust (reads the Swarm cast only) | LIMIT: the third guard's arrival is not read by a clause; the rows' 'a third at each Locust Swarm' is a SHEET statement, not a judged one |
| AR-L2 | With the module on only the two C++ guards stand, the rows add none (the old a30-d6 Krok 16) | :64-66 | naxx-anubrekhan-guards (at least 2 guards, no maximum) | LIMIT: an extra rows guard on the module world would not be caught; HB-L2 covers the console only |
