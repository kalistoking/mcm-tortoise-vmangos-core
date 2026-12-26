-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `faction`=54 WHERE `entry`=5089;
DELETE FROM `quest_start_scripts` WHERE `id`=1957;
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1957,0,0,0,0,0,0,0,0,0,0,0,2624,0,0,0,0,0,0,0,0,'Mana Surges - Tabetha: Say text 2'),
(1957,0,0,15,9079,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mana Surges - Tabetha: Cast spell "Create Rift" (Not coupled with the event ATM)'),
(1957,0,10,39,5500960,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,230121,'Tabetha - the surges, at every accept (dustwallow_marsh.cpp:793)');
