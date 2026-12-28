-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
DELETE FROM `broadcast_text` WHERE `entry` IN (9210701,9210702,9210901,9210902,9211001,9211002,9211101,9211102);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(9210701,'I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!','I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!',1,30268,0,0,0,0,0,0,0),
(9210702,'I.. I can see clearly now.. The madness... It\'s... Over...','I.. I can see clearly now.. The madness... It\'s... Over...',1,30270,0,0,0,0,0,0,0),
(9210901,'What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!','What? Who..Who are you? They wouldn\'t send you! Ancients, to my side!',1,30256,0,0,0,0,0,0,0),
(9210902,'We must.. Stop.. The shadow...','We must.. Stop.. The shadow...',1,30258,0,0,0,0,0,0,0),
(9211001,'Do you think you can withstand the might of the Burning Legion?','Do you think you can withstand the might of the Burning Legion?',1,30271,0,0,0,0,0,0,0),
(9211002,'My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...','My death.. Means little in the grand scheme, mortals... Drink down your victory... It will mean nothing... In the end...',1,30273,0,0,0,0,0,0,0),
(9211101,'We will serve at the Master\'s will!','We will serve at the Master\'s will!',1,30252,0,0,0,0,0,0,0),
(9211102,'You think.. This.... Is the end?','You think.. This.... Is the end?',1,30253,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (802001,802002);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(802001,33,802,0,0,0,0),
(802002,-1,43001,802001,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(9210701,92107,802002,4,0,100,0,0,0,0,0,9210701,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,92107,43001,6,0,100,0,0,0,0,0,9210702,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,92109,802002,4,0,100,0,0,0,0,0,9210901,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,92109,43001,6,0,100,0,0,0,0,0,9210902,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,92110,802002,4,0,100,0,0,0,0,0,9211001,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,92110,43001,6,0,100,0,0,0,0,0,9211002,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,92111,802002,4,0,100,0,0,0,0,0,9211101,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,92111,43001,6,0,100,0,0,0,0,0,9211102,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (1292290,9210001,9210101,9210201,9210301,9210401,9210501,9210601,9210701,9210702,9210801,9210901,9210902,9211001,9211002,9211101,9211102,9211201,9211301,9211401,9211501,9211601,9211701,9211801,9211901,9212001,9212101,9212201,9212301,9212401,9212501,9212601,9212701,9212801,9212901,9213001,9213101,9213201,9213301);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(9210701,0,1,0,1,0,0,0,0,0,0,0,9210701,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - aggro yell'),
(9210702,0,0,0,1,0,0,0,0,0,0,0,9210702,0,0,0,0,0,0,0,0,'Crescent Grove - Grovetender Engryss - death yell'),
(9210901,0,1,0,1,0,0,0,0,0,0,0,9210901,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - aggro yell'),
(9210902,0,0,0,1,0,0,0,0,0,0,0,9210902,0,0,0,0,0,0,0,0,'Crescent Grove - Keeper Ranathos - death yell'),
(9211001,0,1,0,1,0,0,0,0,0,0,0,9211001,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - aggro yell'),
(9211002,0,0,0,1,0,0,0,0,0,0,0,9211002,0,0,0,0,0,0,0,0,'Crescent Grove - Master Raxxieth - death yell'),
(9211101,0,1,0,1,0,0,0,0,0,0,0,9211101,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - aggro yell'),
(9211102,0,0,0,1,0,0,0,0,0,0,0,9211102,0,0,0,0,0,0,0,0,'Crescent Grove - Fenektis the Deceiver - death yell');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92111) AND `ai_name`='';
UPDATE `creature_template` SET `ai_name`='' WHERE `entry` IN (92100,92101,92102,92103,92104,92105,92106,92108,92112,92113,92114,92115,92116,92117,92118,92119,92120,92121,92122,92123,92124,92125,92126,92127,92128,92129,92130,92131,92133) AND `ai_name`='EventAI' AND NOT EXISTS (SELECT 1 FROM `creature_ai_events` WHERE `creature_id`=`creature_template`.`entry`);
