-- SCALED, LAB ONLY (DECISIONS A39, skill scaled-constant-testing; trt sprint-6 D8, audit naxx-boss-audit.md section 4, card a30p6n).
-- Never into database_updates/, never into a d6 branch. Apply to the LAB rows world only (mod-naxxramas not loaded: i3 or
-- w1), AFTER the final naxxramas_as_rows.sql (scripts/tier2/naxxramas.py; ids read on w1_world 2026-10-30).
-- One ratio, x0.3 (audit Q4: 0.3, the knob's floor), as the C++ conf key mod-naxxramas.Noth.TimerScale = 0.3
-- (fork trt/naxx-knob-pw-grob f3c8274c3: TP_BALC 90/110/180 s, TP_GROUND 70+25n s, the second wave's offset).
-- scaled = what: Noth to the balcony first, final: 90000, test: 27000, where: db (creature_ai_events 1595414 params 1-2)
-- scaled = what: Noth back from balcony n (70+25n s, 270 s from the 9th), final: 70000-270000, test: x0.3, where: db (creature_ai_scripts 1595414 priorities 6-14 datalong2)
-- scaled = what: Noth's second wave after the first (25-30 / 44-49 / 57-62 s), final: 25000-62000, test: x0.3, where: db (creature_ai_scripts 1595415 priorities 1-3 datalong2/datalong4)
-- scaled = what: Noth's next balcony (110 s, then 180 s), final: 110000/180000, test: 33000/54000, where: db (creature_ai_scripts 1595418 priorities 10-11 datalong2)
-- dataint4: on a core with whole seconds (35683b24d, e.g. 9bcdef439) a30-whole-seconds.sql sets 0x2 on 1595415 priorities 1-3;
-- the scaled bounds are not whole seconds, so the loader would drop the three steps (no second wave): the apply sets
-- dataint4 0 (the C++ knob draws ms, Milliseconds(Scaled(25 + urand(0, 5)))), the RESTORE sets 2 back ( item 1).
-- On a core without that package dataint4 is 0 already and the restore's 2 must then be left out (the 115 loader of a core
-- without 35683b24d refuses 0x2 as an unknown flag).
-- Not scaled: the first wave's 5-7 s (1595414 priority 5), the 2 s vulnerability (1595417), the 2-10 s re-arm, Curse, Blink, Warriors.

-- APPLY (before the run; idempotent), then the precondition SELECTs, quoted in the verdict:
--   expect 1595414 27000 27000 3600000 3600000
--   expect 1595414/6 21000 0 0 | 1595414/7 28500 0 0 | 1595414/8 36000 0 0 | 1595414/9 43500 0 0 | 1595414/10 51000 0 0 | 1595414/11 58500 0 0 | 1595414/12 66000 0 0 | 1595414/13 73500 0 0 | 1595414/14 81000 0 0 | 1595415/1 7500 9000 0 | 1595415/2 13200 14700 0 | 1595415/3 17100 18600 0 | 1595418/10 33000 0 0 | 1595418/11 54000 0 0
UPDATE `creature_ai_events` SET `event_param1` = 27000, `event_param2` = 27000 WHERE `id` = 1595414 AND `creature_id` = 15954;
UPDATE `creature_ai_scripts` SET `datalong2` = 21000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 6 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 28500, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 7 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 36000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 8 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 43500, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 9 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 51000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 10 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 58500, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 11 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 66000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 12 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 73500, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 13 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 81000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 14 AND `command` = 115 AND `datalong` = 1595417;
UPDATE `creature_ai_scripts` SET `datalong2` = 7500, `datalong4` = 9000, `dataint4` = 0 WHERE `id` = 1595415 AND `priority` = 1 AND `command` = 115 AND `datalong` = 1595416;
UPDATE `creature_ai_scripts` SET `datalong2` = 13200, `datalong4` = 14700, `dataint4` = 0 WHERE `id` = 1595415 AND `priority` = 2 AND `command` = 115 AND `datalong` = 1595416;
UPDATE `creature_ai_scripts` SET `datalong2` = 17100, `datalong4` = 18600, `dataint4` = 0 WHERE `id` = 1595415 AND `priority` = 3 AND `command` = 115 AND `datalong` = 1595416;
UPDATE `creature_ai_scripts` SET `datalong2` = 33000, `datalong4` = 0 WHERE `id` = 1595418 AND `priority` = 10 AND `command` = 115 AND `datalong` = 1595414;
UPDATE `creature_ai_scripts` SET `datalong2` = 54000, `datalong4` = 0 WHERE `id` = 1595418 AND `priority` = 11 AND `command` = 115 AND `datalong` = 1595414;
SELECT `id`, `event_param1`, `event_param2`, `event_param3`, `event_param4` FROM `creature_ai_events` WHERE `id` = 1595414;
SELECT `id`, `priority`, `datalong`, `datalong2`, `datalong4`, `dataint4` FROM `creature_ai_scripts` WHERE `command` = 115 AND ((`id` = 1595414 AND `priority` BETWEEN 6 AND 14) OR (`id` = 1595415 AND `priority` BETWEEN 1 AND 3) OR (`id` = 1595418 AND `priority` IN (10, 11))) ORDER BY `id`, `priority`;

-- the lab overlay mark (trt B330): `.trace state` lists it in "overlays" until the RESTORE deletes it; a card run
-- on a world holding an overlay the card does not declare (or missing its own) is judged nelze posoudit
CREATE TABLE IF NOT EXISTS `lab_overlay` (`name` VARCHAR(64) NOT NULL PRIMARY KEY, `applied` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP);
REPLACE INTO `lab_overlay` (`name`) VALUES ('d8-a30p6n');

-- RESTORE (after the run, also after a red): re-apply the final naxxramas_as_rows.sql (it rewrites the rows), or at least:
-- UPDATE `creature_ai_events` SET `event_param1` = 90000, `event_param2` = 90000 WHERE `id` = 1595414 AND `creature_id` = 15954;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 70000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 6 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 95000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 7 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 120000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 8 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 145000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 9 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 170000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 10 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 195000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 11 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 220000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 12 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 245000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 13 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 270000, `datalong4` = 0 WHERE `id` = 1595414 AND `priority` = 14 AND `command` = 115 AND `datalong` = 1595417;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 25000, `datalong4` = 30000, `dataint4` = 2 WHERE `id` = 1595415 AND `priority` = 1 AND `command` = 115 AND `datalong` = 1595416;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 44000, `datalong4` = 49000, `dataint4` = 2 WHERE `id` = 1595415 AND `priority` = 2 AND `command` = 115 AND `datalong` = 1595416;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 57000, `datalong4` = 62000, `dataint4` = 2 WHERE `id` = 1595415 AND `priority` = 3 AND `command` = 115 AND `datalong` = 1595416;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 110000, `datalong4` = 0 WHERE `id` = 1595418 AND `priority` = 10 AND `command` = 115 AND `datalong` = 1595414;
-- UPDATE `creature_ai_scripts` SET `datalong2` = 180000, `datalong4` = 0 WHERE `id` = 1595418 AND `priority` = 11 AND `command` = 115 AND `datalong` = 1595414;
-- and always, however the rows above were put back: the lab overlay mark (trt B330) that `.trace state` reports
-- DELETE FROM `lab_overlay` WHERE `name` = 'd8-a30p6n';
-- then the proof ("restore: final value confirmed"):
--   expect 1595414 90000 90000 3600000 3600000
--   expect 1595414/6 70000 0 0 | 1595414/7 95000 0 0 | 1595414/8 120000 0 0 | 1595414/9 145000 0 0 | 1595414/10 170000 0 0 | 1595414/11 195000 0 0 | 1595414/12 220000 0 0 | 1595414/13 245000 0 0 | 1595414/14 270000 0 0 | 1595415/1 25000 30000 2 | 1595415/2 44000 49000 2 | 1595415/3 57000 62000 2 | 1595418/10 110000 0 0 | 1595418/11 180000 0 0
-- SELECT `id`, `event_param1`, `event_param2`, `event_param3`, `event_param4` FROM `creature_ai_events` WHERE `id` = 1595414;
-- SELECT `id`, `priority`, `datalong`, `datalong2`, `datalong4`, `dataint4` FROM `creature_ai_scripts` WHERE `command` = 115 AND ((`id` = 1595414 AND `priority` BETWEEN 6 AND 14) OR (`id` = 1595415 AND `priority` BETWEEN 1 AND 3) OR (`id` = 1595418 AND `priority` IN (10, 11))) ORDER BY `id`, `priority`;
