-- The area triggers that do by rows what the module's C++ does. The core runs a trigger's rows before its C++
-- script, so they are only there with the C++ off.
REPLACE INTO `areatrigger_generic_script` (`trigger_id`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
(171,3800001,3800002,3,'Loch Modan - Huldar and Miran ambushed while 273 is incomplete');
-- The conditions only these rows use.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3800002,9,273,1,0,0,0);
-- The scripts those rows call, and the scripts those start.
DELETE FROM `generic_scripts` WHERE `id` IN (3800001,3800010);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3800001,0,0,7,273,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'273 complete for him, before any check (loch_modan.cpp:212-213)'),
(3800001,0,1,31,2057,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over with no living Huldar 2057 within 60 yd of him (loch_modan.cpp:216-223)'),
(3800001,0,2,31,1379,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over with no living Miran 1379 within 60 yd of him (loch_modan.cpp:226-230, :243-244)'),
(3800001,0,3,32,3800004,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while the escort runs (loch_modan.cpp:238-239)'),
(3800001,0,4,32,119,0,0,0,1379,60,10,24,0,0,0,0,0,0,0,0,0,'over while Miran is in combat (loch_modan.cpp:247-248)'),
(3800001,0,5,32,119,0,0,0,2057,60,10,24,0,0,0,0,0,0,0,0,0,'over while Huldar is in combat (loch_modan.cpp:247-248)'),
(3800001,0,6,31,1380,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over with no living Saean 1380 within 60 yd of him (loch_modan.cpp:251-254)'),
(3800001,0,7,32,3800005,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over while the ambush runs, the C++ m_eventStarted (loch_modan.cpp:260)'),
(3800001,0,8,61,3800040,8640000,0,0,1380,60,10,26,0,0,230130,0,0,0,0,0,0,'the ambush runs on Saean until he dies (loch_modan.cpp:263, :183-191)'),
(3800001,0,9,22,54,1,0,0,1380,60,10,24,0,0,0,0,0,0,0,0,0,'Saean hostile 54 until he respawns (loch_modan.cpp:266)'),
(3800001,0,10,10,1981,25000,0,0,1380,60,10,26,0,0,-1,1,-5759.85009765625,-3441.280029296875,305.572998046875,2.1740200519561768,0,'Saean summons Dark Iron Ambusher 1, timed or dead 25 s, no attack order (loch_modan.cpp:273)'),
(3800001,0,11,10,1981,25000,0,0,1380,60,10,26,0,0,-1,1,-5757.6298828125,-3437.679931640625,304.2650146484375,2.6102700233459473,0,'Saean summons Dark Iron Ambusher 2, timed or dead 25 s, no attack order (loch_modan.cpp:274)'),
(3800001,0,12,39,3800010,0,0,0,1380,60,10,26,100,0,0,0,0,0,0,0,0,'Saean attacks Miran (loch_modan.cpp:276)'),
(3800010,0,0,26,0,0,0,0,1379,60,10,272,0,0,0,0,0,0,0,0,0,'Saean attacks the Miran nearest the player within 60 yd (loch_modan.cpp:226, :276)');
