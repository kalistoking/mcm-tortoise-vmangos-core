-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `spell_template` SET `effect2`=77, `effectImplicitTargetA2`=6 WHERE `entry`=52713;
DELETE FROM `spell_scripts` WHERE `id` IN (52713);
INSERT INTO `spell_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(52713,0,0,14,52712,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,9420011,'Dragonfire Bomb - removes Skardyn Darkshield from Thromrar Darkflame (npc_thromrar_darkflame)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(9420001,1062,0,0,0,0,7),
(9420002,1016,62725,0,0,0,0),
(9420011,-1,9420002,9420001,0,0,0);
