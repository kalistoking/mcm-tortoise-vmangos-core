-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=9026110;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9026110,0,0,2,148,64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Yenniku - emote state stun'),
(9026110,0,1,73,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Yenniku - combat stopped (threat list with it)'),
(9026110,0,2,22,83,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Yenniku - horde generic faction'),
(9026110,0,3,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Yenniku - phase 1'),
(9026110,0,4,39,4900030,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Yenniku - the reset in 60 s');
