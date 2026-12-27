-- The spoken lines of Pathun Duskhide, Prophet Stormhoof, Ambassador Vortalus, Walgan Bloodcaller and the Spirit
-- of Champion Rotag where the module's C++ is on: their steps name broadcast texts, as this module's rows do, and
-- no longer negative script_texts ids, which the loader reports as out of range. Same words, type and sound.
-- Idempotent.
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6141001','I have returned...','I have returned...','1','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6277902','This canyon will make for excellent hunting!','This canyon will make for excellent hunting!','1','60663','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6277903','You shall be crushed!','You shall be crushed!','1','60664','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6277904','I travel to the great beyond...','I travel to the great beyond...','1','60665','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278101','Our destiny has been foretold!','Our destiny has been foretold!','1','60669','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278102','I have seen the future, and it is your death!','I have seen the future, and it is your death!','1','60670','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278103','My sight, has left me!','My sight, has left me!','1','60671','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278302','Behold the howling wind!','Behold the howling wind!','1','60676','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278303','We seek unity...','We seek unity...','1','60677','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278304','Disperse...','Disperse...','1','60678','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278402','Be destroyed by my hands!','Be destroyed by my hands!','1','60666','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278403','Enough!','Enough!','1','60667','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('6278404','This cannot... be...','This cannot... be...','1','60668','0','0','0','0','0','0','0');
DELETE FROM `creature_ai_scripts` WHERE `id`='6141001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6141001','0','0','0','1','0','0','0','0','0','0','0','6141001','0','0','0','0','0','0','0','0','Windhorn Canyon - Spirit of Champion Rotag - Spawn Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6277902';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6277902','0','0','0','1','0','0','0','0','0','0','0','6277902','0','0','0','0','0','0','0','0','Windhorn Canyon - Pathun Duskhide - Aggro Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6277903';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6277903','0','0','0','1','0','0','0','0','0','0','0','6277903','0','0','0','0','0','0','0','0','Windhorn Canyon - Pathun Duskhide - 50% Health Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6277904';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6277904','0','0','0','1','0','0','0','0','0','0','0','6277904','0','0','0','0','0','0','0','0','Windhorn Canyon - Pathun Duskhide - Death Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278101','0','0','0','1','0','0','0','0','0','0','0','6278101','0','0','0','0','0','0','0','0','Windhorn Canyon - Prophet Stormhoof - Aggro Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278102','0','0','0','1','0','0','0','0','0','0','0','6278102','0','0','0','0','0','0','0','0','Windhorn Canyon - Prophet Stormhoof - 50% Health Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278103','0','0','0','1','0','0','0','0','0','0','0','6278103','0','0','0','0','0','0','0','0','Windhorn Canyon - Prophet Stormhoof - Death Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278302','0','0','0','1','0','0','0','0','0','0','0','6278302','0','0','0','0','0','0','0','0','Windhorn Canyon - Ambassador Vortalus - Aggro Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278303','0','0','0','1','0','0','0','0','0','0','0','6278303','0','0','0','0','0','0','0','0','Windhorn Canyon - Ambassador Vortalus - 50% Health Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278304','0','0','0','1','0','0','0','0','0','0','0','6278304','0','0','0','0','0','0','0','0','Windhorn Canyon - Ambassador Vortalus - Death Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278402','0','0','0','1','0','0','0','0','0','0','0','6278402','0','0','0','0','0','0','0','0','Windhorn Canyon - Walgan Bloodcaller - Aggro Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278403';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278403','0','0','0','1','0','0','0','0','0','0','0','6278403','0','0','0','0','0','0','0','0','Windhorn Canyon - Walgan Bloodcaller - 50% Health Line');
DELETE FROM `creature_ai_scripts` WHERE `id`='6278404';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('6278404','0','0','0','1','0','0','0','0','0','0','0','6278404','0','0','0','0','0','0','0','0','Windhorn Canyon - Walgan Bloodcaller - Death Line');
