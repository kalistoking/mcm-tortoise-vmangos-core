-- Baron Rivendare (10440) evades when pulled outside his room: event and step 1044004 of the base database. Two rows
-- files of this module used the same id for a threat rule of their own and delete it. Runs twice safely.
DELETE FROM `creature_ai_events` WHERE `id` = 1044004;
INSERT INTO `creature_ai_events`
(`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`)
VALUES (1044004, 10440, 10440, 0, 0, 100, 1, 1, 1, 1, 1, 1044004, 0, 0, 'Baron Rivendare - Evade if pulled outside of room');
DELETE FROM `creature_ai_scripts` WHERE `id` = 1044004;
INSERT INTO `creature_ai_scripts`
(`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`)
VALUES (1044004, 0, 0, 33, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'Baron Rivendare - Evade');
