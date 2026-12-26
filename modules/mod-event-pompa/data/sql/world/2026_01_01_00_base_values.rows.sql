-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502101,5502102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502101,'Who dares challenge the powerful Pompa!?','Who dares challenge the powerful Pompa!?',1,0,0,0,0,0,0,0,0),
(5502102,'Behold the power of Pompa!','Behold the power of Pompa!',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502114,5502115,5502116,5502117,5502118,5502119,5502120);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502114,-1,435,533745,533741,0,0),
(5502115,1110,10,1,0,0,0),
(5502116,-1,435,5502115,0,0,0),
(5502117,1111,0,0,0,0,0),
(5502118,1111,1,0,0,0,0),
(5502119,-2,5502117,5502118,0,0,0),
(5502120,-1,435,5502119,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502121,5502122,5502123,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502121,50055,0,4,0,100,0,0,0,0,0,5502121,0,0,'Avatar of Pompa - the aggro yell (at every pull)'),
(5502122,50055,5502116,5,0,100,1,0,0,0,0,5502122,0,0,'Avatar of Pompa - a player of level 50 or more wearing 10 or more items killed: Capture Soul and the yell'),
(5502123,50055,5502120,5,0,100,257,0,0,0,0,5502122,0,0,'Avatar of Pompa - a pet or totem (not a guardian), level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502124,50055,0,0,0,100,129,8001,12001,8001,14001,5502124,0,0,'Avatar of Pompa - Holy Nova (dropped while the boss casts, its timer rolled again)'),
(5502125,50055,0,0,0,100,32905,3001,3001,6001,12001,5502125,0,0,'Avatar of Pompa - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502126,50055,0,0,0,100,32905,4001,8001,7501,12001,5502126,0,0,'Avatar of Pompa - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502127,50055,0,0,0,100,32905,10001,10001,9001,12001,5502127,0,0,'Avatar of Pompa - Holy Smite (a refused cast waits out what was left of its timer, as the C++)'),
(5502128,50055,0,6,0,100,0,0,0,0,0,5502128,0,0,'Avatar of Pompa - death: a respawn delay of 3 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502121,5502122,5502124,5502125,5502126,5502127,5502128);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502121,0,0,0,1,0,0,0,0,0,0,0,5502101,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the pull'),
(5502122,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502122,0,1,0,1,0,0,0,0,0,0,0,5502102,0,0,0,0,0,0,0,0,'Avatar of Pompa - yell at the kill'),
(5502124,0,0,15,23858,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Nova on itself as the AI casts'),
(5502125,0,0,15,16044,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Cleave on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502126,0,0,15,8078,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Thunderclap on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502127,0,0,15,20696,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - Holy Smite on the victim as the AI casts; a failed cast ends the script, so the event tries again'),
(5502128,0,0,100,259200,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Avatar of Pompa - respawn delay of any second in 3 to 7 days, the respawn time set and saved too');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (50055) AND `ai_name`='';
