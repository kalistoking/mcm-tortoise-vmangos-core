-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=1353302;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1353302,0,0,37,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10349018,'Spewed Larva - Set Instance Data'),
(1353302,0,1,39,1353303,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,349002,'Spewed Larva - back in 4 s while the spewer works (A7)');
