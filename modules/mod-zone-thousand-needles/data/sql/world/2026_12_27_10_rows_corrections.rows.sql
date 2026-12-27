-- Grenka Bloodscreech (4490): the Screeching Harpies she summons leave no loot and no money, as SummonedCreatureJustDied does with
-- loot.clear() in thousand_needles.cpp. Her event "a summoned creature died" fires for her own summons only, other harpies keep their
-- loot. The step swaps source and target: the dead harpy is the one that cannot be looted. Safe to run twice.
DELETE FROM `creature_ai_events` WHERE `id` = 4000077;
INSERT INTO `creature_ai_events` (`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`) VALUES
(4000077, 4490, 0, 25, 0, 100, 1, 4100, 0, 0, 0, 4000077, 0, 0, 'Grenka - a Screeching Harpy she summoned died: no loot');
DELETE FROM `creature_ai_scripts` WHERE `id` = 4000077;
INSERT INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) VALUES
(4000077, 0, 0, 110, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'the dead harpy - no loot (thousand_needles.cpp:431)');
