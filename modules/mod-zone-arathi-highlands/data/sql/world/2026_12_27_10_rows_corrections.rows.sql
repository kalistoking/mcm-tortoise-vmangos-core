-- Shakes O'Breen (2610): the naga of his waves leave no loot and no money, as SummonedCreatureJustDied does with loot.clear() in
-- arathi_highlands.cpp. His event "a summoned creature died" fires for his own summons only, the naga of the coast keep their loot.
-- The step swaps source and target: the dead naga is the one that cannot be looted. Safe to run twice.
DELETE FROM `creature_ai_events` WHERE `id` IN (4500053, 4500054);
INSERT INTO `creature_ai_events` (`id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script`, `action3_script`, `comment`) VALUES
(4500053, 2610, 0, 25, 0, 100, 1, 2595, 0, 0, 0, 4500053, 0, 0, 'Shakes - a Daggerspine Raider of his waves died: no loot'),
(4500054, 2610, 0, 25, 0, 100, 1, 2596, 0, 0, 0, 4500053, 0, 0, 'Shakes - a Daggerspine Sorceress of his waves died: no loot');
DELETE FROM `creature_ai_scripts` WHERE `id` = 4500053;
INSERT INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) VALUES
(4500053, 0, 0, 110, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'the dead naga of the wave - no loot (arathi_highlands.cpp:257)');
