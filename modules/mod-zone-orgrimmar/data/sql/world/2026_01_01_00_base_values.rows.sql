-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
DELETE FROM `conditions` WHERE `condition_entry` IN (3401010);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(3401010,9,2460,1,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3401001,3401,0,38,5,100,128,0,0,0,0,3401001,0,0,'Shenthul - phase 1, 6 s after the accept: his salute, the window opens'),
(3401002,3401,0,38,3,100,128,0,0,0,0,3401002,0,0,'Shenthul - phase 2, 60 s without a salute: the quest fails'),
(3401003,3401,3401010,22,3,100,1,78,0,0,0,3401003,0,0,'Shenthul - phase 2, /salute from a player with the quest incomplete: it completes'),
(3401004,3401,0,7,0,100,0,0,0,0,0,3401004,0,0,'Shenthul - evade: phase 0, no count or window left'),
(3401005,3401,0,11,0,100,1,0,0,0,0,3401005,0,0,'Shenthul - spawned: phase 0, no count or window left');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3401001,3401002,3401003,3401004,3401005);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3401001,0,0,1,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul salutes (EMOTE_ONESHOT_SALUTE, orgrimmar.cpp:98)'),
(3401001,0,1,44,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 2: the window is open, a salute is heard (orgrimmar.cpp:99)'),
(3401001,0,2,115,3401002,60001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the window lasts 60001 ms, the update the C++ Reset_Timer of 60000 ends in (orgrimmar.cpp:82, :100)'),
(3401002,0,0,70,2460,0,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'the remembered player fails the quest if it is still incomplete, none on the map: no step (orgrimmar.cpp:80-89)'),
(3401002,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0 (the C++ Reset, orgrimmar.cpp:90)'),
(3401002,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401003,0,0,7,2460,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the saluting player completes the quest, alone (AreaExploredOrEventHappens, orgrimmar.cpp:72)'),
(3401003,0,1,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 0: the window is closed (orgrimmar.cpp:73)'),
(3401003,0,2,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401004,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'an evade clears a pending count or window, no fail (ScriptedAI::EnterEvadeMode calls Reset)'),
(3401004,0,1,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the remembered player forgotten (orgrimmar.cpp:63)'),
(3401005,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'a respawn clears a pending count or window (ScriptedAI::JustRespawned calls Reset)');
DELETE FROM `quest_start_scripts` WHERE `id` IN (2460);
INSERT INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(2460,0,0,32,230121,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'over when the module holds the name npc_shenthul: its C++ counts the salute (orgrimmar.cpp:117-125)'),
(2460,0,1,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Shenthul remembers the player who accepted (the C++ playerGUID, orgrimmar.cpp:122)'),
(2460,0,2,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'phase 1: the six seconds before his salute (the C++ CanTalk, orgrimmar.cpp:121)'),
(2460,0,3,115,3401001,6001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the count starts afresh: 6001 ms, the update the C++ Salute_Timer of 6000 ends in (orgrimmar.cpp:61, :96)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (3401) AND `ai_name`='';
UPDATE `quest_template` SET `StartScript`=2460 WHERE `entry` IN (2460) AND `StartScript`=0;
