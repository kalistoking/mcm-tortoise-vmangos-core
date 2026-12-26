-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3568030,3568031,3568032,3568033,3568034,3568035,3568036,3568037);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3568030,9,938,1,0,0,1),
(3568031,-2,230126,3568030,0,0,0),
(3568032,36,3568020,0,0,0,0),
(3568033,1016,3519,0,0,0,2),
(3568034,-1,3568032,3568033,0,0,0),
(3568035,1025,2,0,0,0,0),
(3568036,1025,4,100,0,0,1),
(3568037,-1,3568035,3568036,999,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3568001,3568,3568034,10,0,100,1,256,10,1000,1000,3568001,0,0,'Mist - Arynia 3519 seen within 10 yd out of combat while map event 3568020 runs: the arrival (teldrassil.cpp:62-71)'),
(3568002,6909,0,4,0,100,0,0,0,0,0,3568002,0,0,'Sethir the Ancient - the pull: 66151 and six minions on the aggressor'),
(3568003,3568,3568032,1,0,100,2177,2501,2501,301,301,3568003,0,0,'Mist - the lost check, 2.5 s after the accept and then every 300 ms out of combat while map event 3568020 runs');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3568001,3568002,3568003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568001,0,0,39,3568011,0,0,0,3519,10,10,16,100,0,0,0,0,0,0,0,0,'Mist - the nearest live 3519 within 10 yd found: the arrival, with Arynia as the target (teldrassil.cpp:66-71)'),
(3568002,0,0,0,0,0,0,0,0,0,0,0,66151,0,0,0,0,0,0,0,0,'Sethir the Ancient - says 66151 (teldrassil.cpp:107)'),
(3568002,0,1,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 1 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,2,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 2 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,3,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 3 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,4,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 4 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,5,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 5 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568002,0,6,10,6911,1000,0,0,0,0,0,0,589824,0,0,2,8,0,0,0,0,'Sethir the Ancient - minion 6 of 6: 6911 within 8 yd, gone 1 s after death, attacks the aggressor (teldrassil.cpp:108-112)'),
(3568003,0,0,62,3568020,0,0,0,3568020,0,23,16,0,0,0,0,0,0,0,0,3568031,'Mist - the player dead or farther than 100 yd, or 938 no longer incomplete: map event 3568020 fails into 3568012 (ScriptedFollowerAI.cpp:211-271)');
DELETE FROM `generic_scripts` WHERE `id` IN (3568011,3568012);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3568011,0,0,0,0,0,0,0,0,0,0,18,1330,0,0,0,0,0,0,0,0,'Arynia - says 1330 (swapped: she speaks, teldrassil.cpp:70)'),
(3568011,0,1,0,0,0,0,0,0,0,0,0,1340,0,0,0,0,0,0,0,0,'Mist - emote 1340 (teldrassil.cpp:78)'),
(3568011,0,2,7,938,0,2,0,3568020,0,23,16,0,0,0,0,0,0,0,0,0,'the starter - GroupEventHappens 938, Mist the event object (teldrassil.cpp:80-83)'),
(3568011,0,3,62,3568020,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'map event 3568020 ends in success: no failure check after the credit'),
(3568011,0,4,20,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - stops: idle, the follow cleared (teldrassil.cpp:87, ScriptedFollowerAI.cpp:384-386)'),
(3568011,0,5,18,300,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - gone 300 ms later, back at her respawn (ScriptedFollowerAI.cpp:215-218, :271)'),
(3568012,0,0,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1000,'Mist - the player dead, gone or away, or 938 no longer incomplete: gone, the quest left to its timer (ScriptedFollowerAI.cpp:262-267)');
DELETE FROM `quest_end_scripts` WHERE `id` IN (1142);
INSERT INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1142,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - over at once while a script holds her name (the module loaded: its reward hook cries)'),
(1142,0,1,1,18,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Treshala Fallowbrook - cries (teldrassil.cpp:157)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (938);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(938,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over at once while a script holds her name (the module loaded: its accept hook does all this)'),
(938,0,1,32,3568032,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - over while map event 3568020 runs (she follows already)'),
(938,0,2,22,79,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - faction 79, back at respawn (teldrassil.cpp:136)'),
(938,0,3,4,147,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - npc flags 0: the quest giver flag off (ScriptedFollowerAI.cpp:344)'),
(938,0,4,20,15,0,0,0,0,0,0,0,0,0,0,0,2,0,0,1.5707963705062866,0,'Mist - follows the player at 2 yd, angle pi/2 (ScriptedFollowerAI.cpp:348)'),
(938,0,5,61,3568020,600,0,0,0,0,0,0,0,0,3568037,3568012,0,0,0,0,0,'Mist - map event 3568020 with the player: fails by 3568037 (the player off the map) into 3568012'),
(938,0,6,115,3568003,2501,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Mist - the lost check 2.5 s on (ScriptedFollowerAI.cpp:24, :213)');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(230126,1025,2,100,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3568,6909) AND `ai_name`='';
UPDATE `quest_template` SET `CompleteScript`=1142 WHERE `entry` IN (1142) AND `CompleteScript`=0;
UPDATE `quest_template` SET `StartScript`=938 WHERE `entry` IN (938) AND `StartScript`=0;
