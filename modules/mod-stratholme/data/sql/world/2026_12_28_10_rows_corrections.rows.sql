-- Aurius (10931) at Baron Rivendare: the fight no longer sets UNIT_FLAG_IMMUNE_TO_NPC on him. That flag also refuses his own
-- attack on a creature, so the attack step failed every second. The C++ (npc_Aurius) sets no flag; its faction 1080 is neutral
-- to the Baron, so the Baron never takes him as a victim. The rows need faction 250 for the attack step, so the Baron drops
-- Aurius from his threat list instead. Runs twice safely; a world without these rows gets nothing.
DELETE FROM `generic_scripts` WHERE `id` = 3291012 AND `command` = 4 AND `datalong` = 46 AND `datalong2` = 512;
DELETE FROM `creature_ai_events` WHERE `id` = 1044004;
DELETE FROM `creature_ai_scripts` WHERE `id` = 1044004;
INSERT INTO `creature_ai_events`
(`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`)
SELECT 1044004, 10440, 0, 0, 0, 100, 1, 200, 200, 200, 200, 1044004, 0, 0, 'Baron Rivendare - Aurius is never his victim: his threat off the list'
FROM DUAL WHERE EXISTS (SELECT 1 FROM `generic_scripts` WHERE `id` = 3291012);
INSERT INTO `creature_ai_scripts`
(`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`)
SELECT 1044004, 0, 0, 29, 0, 0, 0, 0, 10931, 100, 8, 16, 0, 0, 0, 0, -101, 0, 0, 0, 43001, 'Baron Rivendare - Aurius off his threat list'
FROM DUAL WHERE EXISTS (SELECT 1 FROM `generic_scripts` WHERE `id` = 3291012);
