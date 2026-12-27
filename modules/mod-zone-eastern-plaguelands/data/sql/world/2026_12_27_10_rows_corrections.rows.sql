-- Guard Didier (16226) or a Caravan Mule (16232) is struck: the calm members of its creature group join the fight, as
-- DoForAllMembers does in eastern_plaguelands.cpp, one step for the whole group in guid order. The rows still held Tortoise's
-- older two searches by entry within 40 yd, which missed a member farther off and took a mule of no group. Safe to run twice.
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5500760, 5500765) AND `delay` = 0 AND `command` = 68 AND `datalong` = 5500761;
INSERT INTO `creature_ai_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`) VALUES
(5500760, 0, 3, 68, 5500761, 262, 0, 0, 0, 0, 0, 0, 5500742, 0, 0, 0, 0, 0, 0, 0, 0, 'Didier - the calm members of his creature group join, by guid'),
(5500765, 0, 3, 68, 5500761, 262, 0, 0, 0, 0, 0, 0, 5500742, 0, 0, 0, 0, 0, 0, 0, 0, 'mule - the calm members of its creature group join, by guid');
