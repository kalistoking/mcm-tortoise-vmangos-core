-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_scripts` WHERE `id`=6312901;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6312901,0,0,0,1,0,0,0,0,0,0,0,6312901,0,0,0,0,0,0,0,0,'Kan\'za the Seer - Aggro line');
DELETE FROM `creature_ai_scripts` WHERE `id`=6313102;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6313102,0,0,0,1,0,0,0,0,0,0,0,6313102,0,0,0,0,0,0,0,0,'Battlemaster Ubukaz - Aggro line');
DELETE FROM `creature_ai_scripts` WHERE `id`=6313201;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6313201,0,0,0,1,0,0,0,0,0,0,0,6313201,0,0,0,0,0,0,0,0,'Handler Oboka - Aggro line');
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596501;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596502;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596503;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596499;
UPDATE `creature_linking` SET `flag`=2 WHERE `guid`=2596500;
UPDATE `creature_template` SET `flags_extra`=2 WHERE `entry`=36519;
DELETE FROM `broadcast_text` WHERE `entry` IN (6312901,6313001,6313002,6313003,6313102,6313201);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(6312901,'I have seen da future, and you aint in it!','I have seen da future, and you aint in it!',1,60711,0,0,0,0,0,0,0),
(6313001,'Embrace the cold...','Embrace the cold...',1,60706,0,0,0,0,0,0,0),
(6313002,'Let the chill overcome...','Let the chill overcome...',1,60707,0,0,0,0,0,0,0),
(6313003,'Destruction...','Destruction...',1,60708,0,0,0,0,0,0,0),
(6313102,'The Frostmane be da strongest, be da fiercest! Dis be our home, you think you can mess wit us?','The Frostmane be da strongest, be da fiercest! Dis be our home, you think you can mess wit us?',1,60710,0,0,0,0,0,0,0),
(6313201,'Tan\'sha, kill them all!','Tan\'sha, kill them all!',1,60709,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (822001);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(822001,33,822,0,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (3651901,3651902,3651903,3651905,6313001,6313002,6313003);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(3651901,36519,822001,11,0,100,1,0,0,0,0,3651901,0,0,'Frostmane Ritualist - no melee, no chase'),
(3651902,36519,822001,1,0,100,13,500,500,5000,5000,3651902,0,0,'Frostmane Ritualist - channel the ritual at Hailar (out of combat)'),
(3651903,36519,822001,0,0,100,13,500,500,5000,5000,3651903,0,0,'Frostmane Ritualist - channel the ritual at Hailar (in combat)'),
(3651905,36519,822001,30,0,100,0,0,0,0,0,3651905,0,0,'Frostmane Ritualist - out of combat: no melee, no chase again'),
(6313001,63130,0,4,0,100,0,0,0,0,0,6313001,0,0,'Hailar the Frigid - aggro line'),
(6313002,63130,0,2,0,100,0,49,0,0,0,6313002,0,0,'Hailar the Frigid - half health line'),
(6313003,63130,0,6,0,100,0,0,0,0,0,6313003,0,0,'Hailar the Frigid - death line');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (3651901,3651902,3651903,3651905,6313001,6313002,6313003);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(3651901,0,0,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - no chase'),
(3651901,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - no melee'),
(3651901,0,2,59,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - passive (no stealth alert)'),
(3651902,0,0,15,41592,4,0,0,63130,100,10,24,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - Frostmane Ritual on Hailar'),
(3651903,0,0,15,41592,4,0,0,63130,100,10,24,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - Frostmane Ritual on Hailar'),
(3651905,0,0,43,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - no chase (after a combat stop)'),
(3651905,0,1,42,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Frostmane Ritualist - no melee (after a combat stop)'),
(6313001,0,0,0,1,0,0,0,0,0,0,0,6313001,0,0,0,0,0,0,0,0,'Hailar the Frigid - aggro line'),
(6313002,0,0,0,1,0,0,0,0,0,0,0,6313002,0,0,0,0,0,0,0,0,'Hailar the Frigid - half health line'),
(6313003,0,0,0,1,0,0,0,0,0,0,0,6313003,0,0,0,0,0,0,0,0,'Hailar the Frigid - death line');
DELETE FROM `instance_data_slot` WHERE (`map`=822 AND `slot`=0);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(822,0,0,'Hailar the Frigid dead');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (36519,63130) AND `ai_name`='';
