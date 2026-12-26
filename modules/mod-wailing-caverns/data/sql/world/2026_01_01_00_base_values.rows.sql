-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=1720976;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1720976,0,0,37,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mutanus the Devourer - Set Instance Data'),
(1720976,0,1,68,367852,2,0,1000,0,0,0,0,0,0,0,0,0,0,0,0,43001,'Mutanus the Devourer - dead: every creature of the dungeon\'s nightmare despawns'),
(1720976,0,2,39,367864,0,0,0,18675,0,11,22,100,0,0,0,0,0,0,0,230000,'Mutanus the Devourer - dead: the Disciple awakes Naralex, if the C++ is gone'),
(1720976,0,3,68,367852,2,0,1000,35611,0,14,18,0,0,0,0,0,0,0,0,43001,'Mutanus the Devourer - dead: the nightmare\'s creatures past his grid search despawn, searched from the campfire 35611');
DELETE FROM `creature_ai_scripts` WHERE `id`=366907;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(366907,0,0,37,1,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lord Cobrahn - Set Instance Data'),
(366907,0,1,39,367850,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lord Cobrahn - dead: Serpentis warns, the first time (A36)'),
(366907,0,2,39,367851,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lord Cobrahn - dead: the event offered once the four are (A36)');
DELETE FROM `creature_ai_scripts` WHERE `id`=367004;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(367004,0,0,37,2,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lord Pythas - Set Instance Data'),
(367004,0,1,39,367850,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lord Pythas - dead: Serpentis warns, the first time (A36)'),
(367004,0,2,39,367851,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lord Pythas - dead: the event offered once the four are (A36)');
DELETE FROM `creature_ai_scripts` WHERE `id`=367104;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(367104,0,0,37,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Anacondra - Set Instance Data'),
(367104,0,1,18,0,0,0,0,3840,5,10,18,0,0,0,0,0,0,0,0,43001,'Lady Anacondra - out of combat: the Druid of the Fang within 5 yd vanishes (A36)');
DELETE FROM `creature_ai_scripts` WHERE `id`=367105;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(367105,0,0,37,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lady Anacondra - Set Instance Data'),
(367105,0,1,39,367850,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lady Anacondra - dead: Serpentis warns, the first time (A36)'),
(367105,0,2,39,367851,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lady Anacondra - dead: the event offered once the four are (A36)');
DELETE FROM `creature_ai_scripts` WHERE `id`=367304;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(367304,0,0,37,3,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Lord Serpentis - Set Instance Data'),
(367304,0,2,39,367851,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Lord Serpentis - dead: the event offered once the four are (A36)');
