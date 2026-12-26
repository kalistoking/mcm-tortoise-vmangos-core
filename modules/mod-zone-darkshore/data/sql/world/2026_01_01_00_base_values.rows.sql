-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_ai_events` SET `event_chance`=100, `event_flags`=137, `event_param1`=5000, `event_param2`=5000, `event_param3`=60000, `event_param4`=60000, `comment`='Rabid Thistle Bear - Rabies, first in 5 s, then 60 s' WHERE `id`=216401;
DELETE FROM `creature_ai_scripts` WHERE `id`=216401;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(216401,0,0,15,3150,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Rabid Thistle Bear - Rabies on the victim (darkshore.cpp:1027-1028)');
DELETE FROM `quest_end_scripts` WHERE `id`=994;
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(994,0,0,32,5500569,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Terenthis - a Selarin within 40 yd: no script (darkshore.cpp:1222-1223)'),
(994,0,1,10,3694,120000,0,0,0,0,0,8,1,0,-1,9,6409.009765625,381.59698486328125,13.799699783325195,1,230121,'Sentinel Selarin - at the camp, 2 min, runs: no script without her (darkshore.cpp:1224-1234)'),
(994,0,2,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,230121,'Terenthis - no quest giver for 1 s (darkshore.cpp:1226)'),
(994,0,3,39,5500514,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,230121,'Terenthis - a quest giver again in 1 s (darkshore.cpp:1229-1233)'),
(994,0,4,39,5500519,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Terenthis - the show of 994 as generic script 5500519: a later turn-in that stops leaves it running (darkshore.cpp:1220-1236)');
DELETE FROM `quest_end_scripts` WHERE `id`=985;
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(985,0,0,32,5500571,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Terenthis - a Grimclaw within 40 yd: no script (darkshore.cpp:1242-1243)'),
(985,0,1,39,5500518,0,0,0,0,0,0,0,100,0,0,0,0,0,0,0,0,'Terenthis - the show of 985 as generic script 5500518: a later turn-in that stops leaves it running (darkshore.cpp:1240-1245)');
DELETE FROM `quest_start_scripts` WHERE `id`=945;
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(945,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - the module loaded: its hook did it'),
(945,0,1,0,0,0,0,0,0,0,0,0,1189,0,0,0,0,0,0,0,0,'Therylune - the start line to the player (darkshore.cpp:657)'),
(945,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - faction 79 (darkshore.cpp:658)'),
(945,0,3,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - IMMUNE_TO_NPC off (darkshore.cpp:659)'),
(945,0,4,32,999,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - in a fight: no start (ScriptedEscortAI Start)'),
(945,0,5,32,5500555,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - an escort on: no second'),
(945,0,6,2,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - no npc flags while escorting (ScriptedEscortAI Start)'),
(945,0,7,61,5500504,4294967295,0,3,0,0,0,0,0,0,230130,5500507,0,0,0,0,0,'Therylune - the escort, failed at the death or the loss of the escort'),
(945,0,8,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - walks (Start)'),
(945,0,9,60,2,0,2500,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - the path, the first move after 2.5 s'),
(945,0,10,115,358401,1001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Therylune - the player check, first at 1 s (ScriptedEscortAI.cpp:523)');
UPDATE `spell_template` SET `effect2`=77, `effectImplicitTargetA2`=38 WHERE `entry`=9439;
