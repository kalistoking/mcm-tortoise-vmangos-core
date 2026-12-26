-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `event_scripts` WHERE `id`=6721;
INSERT INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6721,0,0,32,230121,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,'over when the module holds the name go_foulweald_totem_mound on the mound: its C++ runs the event (ashenvale.cpp:1046-1054)'),
(6721,0,1,32,3310091,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while the event runs (ashenvale.cpp:797-798)'),
(6721,0,2,61,3310090,480,0,0,0,0,0,1,0,0,0,3310099,0,0,0,0,0,'the event on the mound, 480 s, its end takes the banner (ashenvale.cpp:825-833)'),
(6721,0,3,10,12921,120000,0,0,0,0,0,1,0,3310069,-1,1,2237.47998046875,-1524.449951171875,89.78269958496094,0,0,'Enraged Foulweald 1 by the mound at spot 0, timed or dead 120 s (ashenvale.cpp:804-818)'),
(6721,0,4,10,12921,120000,0,0,0,0,0,1,0,3310069,-1,1,2202.159912109375,-1544.47998046875,87.7959976196289,0,0,'Enraged Foulweald 2 by the mound at spot 1, timed or dead 120 s (ashenvale.cpp:804-818)'),
(6721,170,0,65,3310090,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,3310092,'phase 2 at 170 s: no more new Foulwealds (ashenvale.cpp:876-885)'),
(6721,180,0,10,12918,300000,0,0,0,0,0,1,0,3310098,-1,1,2260.89990234375,-1547.9100341796875,89.17330169677734,0,3310093,'phase 3 at 180 s: Chief Murgut by the mound at spot 3, timed or dead 300 s (ashenvale.cpp:887-897)'),
(6721,180,1,76,178207,120,4,0,178205,100,13,19,0,0,0,0,0,0,0,0,3310093,'the light 178207 at the banner within 100 yd of the mound for 120 s (ashenvale.cpp:899-903)');
DELETE FROM `quest_start_scripts` WHERE `id`=6482;
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6482,0,0,11,48166,30,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,''),
(6482,0,1,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_ruul_snowhoof: its C++ runs the escort (ashenvale.cpp:391-402)'),
(6482,0,2,22,33,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 33 until he respawns (ashenvale.cpp:395, ScriptedEscortAI.cpp:190)'),
(6482,0,3,28,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he stands up (ashenvale.cpp:396)'),
(6482,0,4,32,3310031,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the escort already runs (the C++ Start is refused while it escorts, ScriptedEscortAI.cpp:476)'),
(6482,0,5,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while he is in combat (the C++ Start is refused then, ScriptedEscortAI.cpp:470)'),
(6482,0,6,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no quest giver flag while he walks (ScriptedEscortAI.cpp:513)'),
(6482,0,7,61,3310030,3600,0,3,0,0,0,0,0,0,230130,3310032,0,0,0,0,0,'the escort: one hour, ends at the last point, fails when he dies, the lost check is event 3310181, the starter marked as escorting (ScriptedEscortAI.cpp:524), in the escort state: the pull, the assist, home at the fight start'),
(6482,0,8,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks (ashenvale.cpp:399 Start(false), ScriptedEscortAI.cpp:519)'),
(6482,0,9,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'walks the path of his entry from point 1, the first wait 2.5 s (ScriptedEscortAI.cpp:30)'),
(6482,0,10,115,3310181,1001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the first lost check 1 s after the start (ScriptedEscortAI.cpp:28)');
