-- Rows of this module that differ from its C++. Idempotent.
-- Galen Goodward at point 20 of his escort stays turned to the player, as the C++ leaves him. The turn came before the
-- wait's script, whose first step stops him: the stop cut the turn off and he kept the heading of his path, his back to
-- the player. The turn now follows the stop, in the wait's script.
DELETE FROM `creature_ai_scripts` WHERE `id`=5391002 AND `delay`=0 AND `priority`=0 AND `command`=35;
DELETE FROM `generic_scripts` WHERE `id`=5391012 AND `delay`=0 AND `priority`=2;
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5391012,0,2,35,0,0,0,0,5391020,0,23,16,0,0,0,0,0,0,0,0,5391032,'faces the player, after the stop (swamp_of_sorrows.cpp:110)');
