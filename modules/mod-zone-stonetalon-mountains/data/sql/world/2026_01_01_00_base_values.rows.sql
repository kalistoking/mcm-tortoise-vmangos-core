-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
DELETE FROM `creature_ai_events` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(4276012,4276,0,1,13,100,2176,60001,60001,60001,60001,4276012,0,0,'Piznik - phase 1, 60001 ms out of combat since the accept: the second wave'),
(4276013,4276,0,1,9,100,2176,120001,120001,120001,120001,4276013,0,0,'Piznik - phases 1 and 2, 120001 ms out of combat since the accept: the third wave'),
(4276014,4276,0,1,1,100,2176,180001,180001,180001,180001,4276014,0,0,'Piznik - phases 1-3, 180001 ms out of combat since the accept: the quest completes'),
(4276015,4276,4276001,6,0,100,0,0,0,0,0,4276015,0,0,'Piznik - dies in the event: the quest fails'),
(4276016,4276,0,11,0,100,1,2,0,0,0,4276016,0,0,'Piznik - a respawn: his flags and state as the module sets them');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (4276012,4276013,4276014,4276015,4276016);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276012,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 2: Windshear Vermin (stonetalon_mountains.cpp:110)'),
(4276012,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 2: Windshear Tunnel Rat (stonetalon_mountains.cpp:111)'),
(4276012,0,2,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 2: a second Windshear Vermin (stonetalon_mountains.cpp:112)'),
(4276012,0,3,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2 (stonetalon_mountains.cpp:113)'),
(4276013,0,0,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 3: Windshear Vermin (stonetalon_mountains.cpp:117)'),
(4276013,0,1,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 3: Windshear Tunnel Rat (stonetalon_mountains.cpp:118)'),
(4276013,0,2,10,4003,120000,0,0,0,0,0,0,0,4276050,-1,2,930.4215698242188,-266.4602966308594,-1.6689000129699707,0.5,0,'wave 3: Windshear Geomancer (stonetalon_mountains.cpp:119)'),
(4276013,0,3,44,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 3 (stonetalon_mountains.cpp:120)'),
(4276014,0,0,7,1090,0,2,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter and his group at reward distance of Piznik complete the quest (GroupEventHappens, stonetalon_mountains.cpp:124-125)'),
(4276014,0,1,4,46,4096,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag off (stonetalon_mountains.cpp:127)'),
(4276014,0,2,22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'his own faction back (RestoreFaction, stonetalon_mountains.cpp:128)'),
(4276014,0,3,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on again (AttackStart works once InEvent is false, stonetalon_mountains.cpp:91)'),
(4276014,0,4,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on again'),
(4276014,0,5,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:126)'),
(4276014,0,6,62,4276020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276014,0,7,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276015,0,0,70,1090,0,0,0,4276020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter fails the quest, and with him every incomplete member of his group (stonetalon_mountains.cpp:71-73)'),
(4276015,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event is over (stonetalon_mountains.cpp:74)'),
(4276015,0,2,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is let go'),
(4276016,0,1,114,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no event left'),
(4276016,0,2,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0'),
(4276016,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC back at a respawn (stonetalon_mountains.cpp:59)'),
(4276016,0,4,42,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'melee on'),
(4276016,0,5,43,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'combat movement on'),
(4276016,0,6,62,4276020,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'no starter kept after a respawn');
DELETE FROM `generic_scripts` WHERE `id` IN (4276050);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(4276050,0,0,3,0,0,1,2,0,0,0,0,2,0,0,0,959.9299926757812,-261.3900146484375,-5.75,0,0,'the summon walks to Piznik, point 2, pathfinding (stonetalon_mountains.cpp:65)'),
(4276050,0,1,34,0,0,0,0,0,0,0,0,0,0,0,0,959.9310302734375,-261.3900146484375,-5.7465901374816895,5.320000171661377,0,'and makes the spot beside him its home (stonetalon_mountains.cpp:66)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (1090);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1090,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_piznik: its C++ runs the event (stonetalon_mountains.cpp:145-153)'),
(1090,0,1,32,4276001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over if the event already runs (StartEvent returns, stonetalon_mountains.cpp:79-80)'),
(1090,0,2,61,4276020,4294967295,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the starter is kept by a map event, no time limit: the AI forgets a remembered unit at each evade and at his death'),
(1090,0,3,115,4276012,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the second wave at 60001 ms out of combat (stonetalon_mountains.cpp:83, :108)'),
(1090,0,4,114,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the event runs (stonetalon_mountains.cpp:81)'),
(1090,0,5,4,46,4096,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the PVP unit flag on (stonetalon_mountains.cpp:85)'),
(1090,0,6,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'IMMUNE_TO_NPC off, the kobolds can hit him (stonetalon_mountains.cpp:86)'),
(1090,0,7,22,495,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'faction 495 until he respawns (stonetalon_mountains.cpp:87)'),
(1090,0,8,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'he does not fight back (stonetalon_mountains.cpp:89-95 and :98-99)'),
(1090,0,9,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'and does not run at them (stonetalon_mountains.cpp:89-95)'),
(1090,0,10,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the clock counts toward the second wave (stonetalon_mountains.cpp:82)'),
(1090,0,11,10,3998,120000,0,0,0,0,0,0,0,4276050,-1,2,935.6929931640625,-262.0788879394531,-2.1552000045776367,0.5,0,'wave 1 at the accept: Windshear Vermin (stonetalon_mountains.cpp:104)'),
(1090,0,12,10,4001,120000,0,0,0,0,0,0,0,4276050,-1,2,931.6735229492188,-261.3966979980469,-2.0202999114990234,6.5,0,'wave 1 at the accept: Windshear Tunnel Rat (stonetalon_mountains.cpp:105)'),
(1090,0,13,115,4276013,120001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the third wave at 120001 ms out of combat (stonetalon_mountains.cpp:115)'),
(1090,0,14,115,4276014,180001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count from the accept: the credit at 180001 ms out of combat (stonetalon_mountains.cpp:122)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(4276001,1071,1,1,1,0,2);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (4276) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=1090 WHERE `entry` IN (1090) AND `StartScript`=0;
