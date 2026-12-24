-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(16000001,-1,329152,329152,0,0,0),
(16000008,-1,43001,818013,329151,16000001,0);
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
('814037','1038','20','2','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329101','Thanks to Egan','Thanks to Egan','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329102','Rivendare must die','Rivendare must die','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329103','Who you gonna call?','Who you gonna call?','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329104','Don\'t cross those beams!','Don\'t cross those beams!','0','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329110','An Ash\'ari Crystal has been toppled! Restore the ziggurat before the Slaughterhouse is vulnerable!','An Ash\'ari Crystal has been toppled! Restore the ziggurat before the Slaughterhouse is vulnerable!','6','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329204','Time to take matters into my own hands. Come. Enter my domain and challenge the might of the Scourge!','Time to take matters into my own hands. Come. Enter my domain and challenge the might of the Scourge!','6','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('329220','The Scarlet Crusade stands tall. Come minions of the Scourge and face the Light\'s might!','The Scarlet Crusade stands tall. Come minions of the Scourge and face the Light\'s might!','1','0','0','0','0','0','0','0','0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038401','10384','0','0','0','100','1','20000','20000','20000','20000','1038401','0','0','Spectral Citizen - Haunting Phantoms');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038402','10384','0','8','2','100','0','17368','-1','0','0','1038402','0','0','Spectral Citizen - Egan\'s Blaster: dead in 5 s, restless souls rising');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038403','10384','0','6','5','100','0','0','0','0','0','1038403','0','0','Spectral Citizen - dead, tagged: restless souls (100, 50, 33, 25 %)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038411','10384','0','22','0','100','1','101','0','0','0','1038411','0','0','Spectral Citizen - waves back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038412','10384','0','22','0','100','1','17','0','0','0','1038412','0','0','Spectral Citizen - bows back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038413','10384','0','22','0','100','1','58','0','0','0','1038413','0','0','Spectral Citizen - flexes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038414','10384','999','22','0','100','1','34','0','0','0','1038414','0','0','Spectral Citizen - dances');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038415','10384','409020','22','0','100','1','77','0','0','0','1038415','0','0','Spectral Citizen - slaps the rude within reach');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038440','10384','509001','22','6','100','1','34','0','0','0','1038440','0','0','Spectral Citizen - dances in a fight, the first time: he evades');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038441','10384','329102','22','0','100','1','77','0','0','0','1038441','0','0','Spectral Citizen - the rude, out of reach: the rude emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038442','10384','509001','22','3','100','1','34','0','0','0','1038442','0','0','Spectral Citizen - dances in a fight, after the evade: he dances');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038501','10385','0','0','0','100','1','20000','20000','20000','20000','1038501','0','0','Ghostly Citizen - Haunting Phantoms');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038502','10385','0','8','2','100','0','17368','-1','0','0','1038502','0','0','Ghostly Citizen - Egan\'s Blaster: dead in 5 s, restless souls rising');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038503','10385','0','6','5','100','0','0','0','0','0','1038503','0','0','Ghostly Citizen - dead, tagged: restless souls (100, 50, 33, 25 %)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038511','10385','0','22','0','100','1','101','0','0','0','1038511','0','0','Ghostly Citizen - waves back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038512','10385','0','22','0','100','1','17','0','0','0','1038512','0','0','Ghostly Citizen - bows back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038513','10385','0','22','0','100','1','58','0','0','0','1038513','0','0','Ghostly Citizen - flexes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038514','10385','999','22','0','100','1','34','0','0','0','1038514','0','0','Ghostly Citizen - dances');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038515','10385','409020','22','0','100','1','77','0','0','0','1038515','0','0','Ghostly Citizen - slaps the rude within reach');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038540','10385','509001','22','6','100','1','34','0','0','0','1038540','0','0','Ghostly Citizen - dances in a fight, the first time: he evades');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038541','10385','329102','22','0','100','1','77','0','0','0','1038541','0','0','Ghostly Citizen - the rude, out of reach: the rude emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1038542','10385','509001','22','3','100','1','34','0','0','0','1038542','0','0','Ghostly Citizen - dances in a fight, after the evade: he dances');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1039440','10394','0','6','0','100','0','0','0','0','0','1039440','0','0','Black Guard Sentry - dead: one more (14 + 1); the fifth, the Baron calls');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041501','10415','329020','1','0','100','1','2000','2000','2000','2000','1041501','0','0','Ash\'ari Crystal - its acolytes near all dead: it falls');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041502','10415','0','6','0','100','0','0','0','0','0','1041502','0','0','Ash\'ari Crystal - fallen: the zone hears it (12 = 1)');
DELETE FROM `creature_ai_events` WHERE `id`='1041801';
DELETE FROM `creature_ai_events` WHERE `id`='1041802';
DELETE FROM `creature_ai_events` WHERE `id`='1041803';
DELETE FROM `creature_ai_events` WHERE `id`='1041804';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041811','10418','0','0','0','100','9','1000','1000','12000','12000','1041811','0','0','Crimson Guardsman - Shield Charge');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041812','10418','0','0','0','100','9','6000','6000','15000','15000','1041812','0','0','Crimson Guardsman - Disarm');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041813','10418','0','0','0','100','9','4000','4000','8000','8000','1041813','0','0','Crimson Guardsman - Shield Bash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1041814','10418','329050','6','0','100','0','0','0','0','0','1041814','0','0','Crimson Guardsman - the one at the courtyard dead: Timmy the Cruel');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043501','10435','0','10','0','100','1','1','10','1000','1000','1043501','0','0','Magistrate Barthilas - a player near: he wakes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043502','10435','0','11','0','100','1','0','0','0','0','1043502','0','0','Magistrate Barthilas - his living form');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043503','10435','0','6','0','100','0','0','0','0','0','1043503','0','0','Magistrate Barthilas - his dead form');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043511','10435','0','0','2','100','1','5000','5000','4000','4000','1043511','0','0','Magistrate Barthilas - Furious Anger');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043512','10435','0','0','0','100','1','16000','16000','15000','15000','1043512','0','0','Magistrate Barthilas - Draining Blow');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043513','10435','0','0','0','100','1','12000','12000','15000','15000','1043513','0','0','Magistrate Barthilas - Crowd Pummel');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043514','10435','0','0','0','100','1','8000','8000','20000','20000','1043514','0','0','Magistrate Barthilas - Mighty Blow');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043540','10435','0','0','0','100','0','107000','107000','0','0','1043540','0','0','Magistrate Barthilas - 107 s into the fight: Furious Anger is over (phase 1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043541','10435','0','7','0','100','0','0','0','0','0','1043541','0','0','Magistrate Barthilas - evading: phase 0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043640','10436','0','0','2','100','9','1000','1000','4000','4000','1043640','0','0','Baroness Anastari - Banshee Wail');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043641','10436','0','0','2','100','9','11000','11000','18000','18000','1043641','0','0','Baroness Anastari - Banshee Curse');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043642','10436','0','0','2','100','9','13000','13000','13000','18000','1043642','0','0','Baroness Anastari - Silence on herself');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043643','10436','0','0','6','100','137','20001','20001','0','0','1043643','0','0','Baroness Anastari - phase 0: possesses a random player above 30 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043644','10436','0','0','5','100','1','2000','2000','1000','1000','1043644','0','0','Baroness Anastari - phase 1: the player under 25 % or without Possess: released');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043645','10436','0','6','0','100','0','0','0','0','0','1043645','0','0','Baroness Anastari - dead: done (1 = 3), no one possessed, her ziggurat open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043646','10436','0','7','0','100','0','0','0','0','0','1043646','0','0','Baroness Anastari - evading: in view, hurt by anything, phase 0, no one possessed');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043711','10437','0','0','0','100','9','7000','7000','10000','15000','1043711','0','0','Nerub\'enkan - Encasing Webs, his victim\'s threat dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043712','10437','0','0','0','100','9','15000','15000','15000','20000','1043712','0','0','Nerub\'enkan - Pierce Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043713','10437','0','0','0','100','1','3000','3000','6000','10000','1043713','0','0','Nerub\'enkan - Raise Undead Scarab');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043714','10437','0','6','0','100','0','0','0','0','0','1043714','0','0','Nerub\'enkan - dead: done (2), his ziggurat open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043811','10438','0','0','0','100','9','1000','1000','3500','4500','1043811','0','0','Maleki the Pallid - Frostbolt');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043812','10438','0','0','0','100','9','12000','12000','20000','25000','1043812','0','0','Maleki the Pallid - Ice Tomb, his victim\'s threat dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043813','10438','329111','0','0','100','9','4000','4000','12000','18000','1043813','0','0','Maleki the Pallid - under 60 % of health or 50 % of mana: Drain Mana');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043814','10438','0','6','0','100','0','0','0','0','0','1043814','0','0','Maleki the Pallid - dead: done (3), his ziggurat open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043815','10438','329112','0','0','100','9','4000','4000','12000','18000','1043815','0','0','Maleki the Pallid - under 60 % of health or 50 % of mana: Drain Life');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043840','10438','10329158','0','0','100','129','0','0','1','1','1043840','0','0','Maleki the Pallid - stands (every update): the victim within 40 yd (20 yd under 60 % of health or 50 % of mana, on the ground plane) and his mana 10 % or more');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043841','10438','10329159','0','0','100','129','0','0','1','1','1043841','0','0','Maleki the Pallid - chases (every update): the victim within 40 yd (20 yd under 60 % of health or 50 % of mana, on the ground plane) and his mana 10 % or more');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043901','10439','0','4','0','100','0','0','0','0','0','1043901','0','0','Ramstein the Gorger - aggro: in progress (4), the gauntlet port shut');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043902','10439','0','7','0','100','0','0','0','0','0','1043902','0','0','Ramstein the Gorger - evading: failed (4), the gauntlet port open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043903','10439','0','6','0','100','0','0','0','0','0','1043903','0','0','Ramstein the Gorger - dead: done (4), the slaughter');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043911','10439','0','0','0','100','1','3000','3000','7000','7000','1043911','0','0','Ramstein the Gorger - Trample');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043912','10439','0','0','0','100','9','12000','12000','10000','10000','1043912','0','0','Ramstein the Gorger - Knockout, his victim\'s threat dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1044040','10440','329113','11','0','100','1','0','0','0','0','1044040','0','0','Baron Rivendare - spawned: not selectable and spawning until Ramstein is dead (4 = 3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1080811','10808','0','0','0','100','9','7000','7000','12000','12000','1080811','0','0','Timmy the Cruel - Ravenous Claw');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1080812','10808','0','2','0','100','0','9','0','0','0','1080812','0','0','Timmy the Cruel - Enrage under 10 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081201','10812','0','4','0','100','0','0','0','0','0','1081201','0','0','Grand Crusader Dathrohan - aggro: his yell');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081202','10812','0','7','0','100','0','0','0','0','0','1081202','0','0','Grand Crusader Dathrohan - evading: Dathrohan again, phase 0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081211','10812','0','0','4','100','9','6000','6000','15000','20000','1081211','0','0','Grand Crusader Dathrohan - Mind Blast');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081212','10812','0','0','6','100','9','8000','8000','12000','12000','1081212','0','0','Grand Crusader Dathrohan - Crusader\'s Hammer');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081213','10812','0','0','6','100','9','12000','12000','15000','15000','1081213','0','0','Grand Crusader Dathrohan - Crusader Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081214','10812','0','0','6','100','9','18000','18000','15000','15000','1081214','0','0','Grand Crusader Dathrohan - Holy Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081215','10812','0','2','6','100','0','39','0','0','0','1081215','0','0','Grand Crusader Dathrohan - under 40 %: Balnazzar');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081221','10812','0','0','5','100','1','3000','3000','11000','11000','1081221','0','0','Balnazzar - Shadow Shock');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081222','10812','0','0','5','100','9','12000','12000','20000','20000','1081222','0','0','Balnazzar - Psychic Scream');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081223','10812','0','0','5','100','9','9000','9000','15000','15000','1081223','0','0','Balnazzar - Sleep on a random attacker but the first');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081224','10812','0','0','5','100','9','18000','18000','25000','30000','1081224','0','0','Balnazzar - Mind Control on the second in threat, not asleep');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1081231','10812','0','6','0','100','0','0','0','0','0','1081231','0','0','Balnazzar - dead: his line, the skeletons, the Scarlet Citadel\'s Dathrohan for the quest');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1091740','10917','0','11','0','100','1','0','0','0','0','1091740','0','0','Aurius - spawned: his event not started (7 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1091741','10917','0','7','0','100','0','0','0','0','0','1091741','0','0','Aurius - evading: his event not started (7 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1091742','10917','329140','1','0','100','1','1000','1000','1000','1000','1091742','0','0','Aurius - the Baron fought (5 is not 0) and his event started (7 is not 0): gone from view');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1091743','10917','0','37','0','100','1','0','1','0','0','1091743','0','0','Aurius - a killing blow: it stops at 1 hp and he feigns death');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1093141','10931','0','37','0','100','1','0','1','0','0','1093141','0','0','Aurius - a killing blow: it stops at 1 hp and he feigns death');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1093142','10931','0','0','0','100','1','1000','1000','1000','1000','1093142','0','0','Aurius - the Baron under 20 %: he feigns death');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1093143','10931','0','1','0','100','1','1000','1000','1000','1000','1093143','0','0','Aurius - the Baron still above 19 % and his event on: back at the Baron');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099701','10997','0','11','0','100','1','0','0','0','0','1099701','0','0','Cannon Master Willey - spawned: the gate open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099702','10997','0','7','0','100','0','0','0','0','0','1099702','0','0','Cannon Master Willey - evading: the gate open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099703','10997','0','4','0','100','0','0','0','0','0','1099703','0','0','Cannon Master Willey - aggro: the gate shut');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099704','10997','0','6','0','100','0','0','0','0','0','1099704','0','0','Cannon Master Willey - dead: the gate open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099711','10997','0','0','0','100','9','5000','10000','12000','12000','1099711','0','0','Cannon Master Willey - Pummel');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099712','10997','0','0','0','100','9','15000','20000','15000','20000','1099712','0','0','Cannon Master Willey - Knock Away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099713','10997','329030','0','0','100','9','1000','1000','2500','3500','1099713','0','0','Cannon Master Willey - Shoot, his victim 8 yd off or more');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099714','10997','0','0','0','100','1','5000','5000','10000','10000','1099714','0','0','Cannon Master Willey - his riflemen, every 10 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099715','10997','0','7','0','100','0','0','0','0','0','1099715','0','0','Cannon Master Willey - evading: his riflemen gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099740','10997','329104','0','2','100','1','500','500','500','500','1099740','0','0','Cannon Master Willey - stands: 8-27 yd in line of sight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099741','10997','329105','0','1','100','1','500','500','500','500','1099741','0','0','Cannon Master Willey - chases: otherwise');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1099742','10997','329104','4','0','100','0','0','0','0','0','1099742','0','0','Cannon Master Willey - aggro: stands at 8-27 yd in line of sight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1112201','11122','329010','8','2','100','0','17368','-1','0','0','1112201','0','0','Restless Soul - Egan\'s Blaster from a player on The Restless Souls: freed in 5 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1113601','11136','0','11','0','100','1','0','0','0','0','1113601','0','0','Freed Soul - one of his four lines');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1113602','11136','0','7','0','100','0','0','0','0','0','1113602','0','0','Freed Soul - one of his four lines');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114301','11143','0','4','0','100','0','0','0','0','0','1114301','0','0','Postmaster Malown - aggro: his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114302','11143','0','5','0','100','1','0','0','0','0','1114302','0','0','Postmaster Malown - a kill: his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114311','11143','0','0','0','65','1','19000','19000','19000','19000','1114311','0','0','Postmaster Malown - Wailing Dead');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114312','11143','0','0','0','45','1','8000','8000','8000','8000','1114312','0','0','Postmaster Malown - Backhand');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114313','11143','0','0','0','3','1','20000','20000','20000','20000','1114313','0','0','Postmaster Malown - Curse of Weakness');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114314','11143','0','0','0','3','1','22000','22000','22000','22000','1114314','0','0','Postmaster Malown - Curse of Tongues');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1114315','11143','0','0','0','5','1','25000','25000','25000','25000','1114315','0','0','Postmaster Malown - Call of the Grave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009240','2000092','0','4','0','100','0','0','0','0','0','14009240','0','0','Dathrohan (attunement) - aggro: "The Scarlet Crusade stands tall..."');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009241','2000092','0','0','2','100','9','10000','10000','10000','10000','14009241','0','0','Dathrohan (attunement) - Holy Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009242','2000092','0','2','2','100','0','75','0','0','0','14009242','0','0','Dathrohan (attunement) - under 75 %: his line, eight Fallen Spirits, then nothing but melee');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009243','2000092','0','6','0','100','0','0','0','0','0','14009243','0','0','Dathrohan (attunement) - dead: the Fallen Spirits gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009244','2000092','0','7','0','100','0','0','0','0','0','14009244','0','0','Dathrohan (attunement) - evading: the Fallen Spirits gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009245','2000092','0','0','2','100','1','20000','35000','15000','30000','14009245','0','0','Dathrohan (attunement) - Holy Light on himself (495000, his maximum health)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009246','2000092','0','0','2','100','1','20000','20000','20000','20000','14009246','0','0','Dathrohan (attunement) - Holy Shock on the last in threat (3250, the C++ draws 3000-3500)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009340','2000093','329150','1','0','100','1','500','500','500','500','14009340','0','0','Highlord Mograine (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009341','2000093','329150','0','0','100','1','500','500','500','500','14009341','0','0','Highlord Mograine (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009440','2000094','329150','1','0','100','1','500','500','500','500','14009440','0','0','Sir Zeliek (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009441','2000094','329150','0','0','100','1','500','500','500','500','14009441','0','0','Sir Zeliek (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009540','2000095','329150','1','0','100','1','500','500','500','500','14009540','0','0','Thane Korth\'azz (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009541','2000095','329150','0','0','100','1','500','500','500','500','14009541','0','0','Thane Korth\'azz (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009640','2000096','329150','1','0','100','1','500','500','500','500','14009640','0','0','Lady Blaumeux (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('14009641','2000096','329150','0','0','100','1','500','500','500','500','14009641','0','0','Lady Blaumeux (spirit) - a player within 3 yd: Knockback');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1610040','16100','43001','11','0','100','1','0','0','0','0','1610040','0','0','Ysida\'s trigger - an active object: the chains that run on it outlive a grid unload');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1610041','16100','0','38','0','100','128','0','0','0','0','1610041','0','0','Ysida\'s trigger - the abominations\' walk timer: the next one walks down');
DELETE FROM `creature_ai_events` WHERE `id`='1638701';
DELETE FROM `creature_ai_events` WHERE `id`='1638702';
DELETE FROM `creature_ai_events` WHERE `id`='1638703';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638711','16387','0','11','0','100','1','0','0','0','0','1638711','0','0','Atiesh - spawned: Red Lightning, his staff');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638712','16387','0','0','0','100','1','1000','1000','1000','1000','1638712','0','0','Atiesh - 28340 kept up');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638713','16387','0','0','0','100','1','1000','1000','1000','1000','1638713','0','0','Atiesh - 12787 kept up');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638714','16387','0','0','0','100','9','15000','15000','15000','25000','1638714','0','0','Atiesh - Breath of Sargeras');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638715','16387','0','0','0','100','9','1000','1000','13000','18000','1638715','0','0','Atiesh - Shadow Bolt at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638716','16387','0','8','0','100','0','676','-1','0','0','1638716','0','0','Atiesh - disarmed: the staff drops');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1638740','16387','0','8','0','100','0','14251','-1','0','0','1638740','0','0','Atiesh - disarmed by Riposte: the staff drops');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038401','0','0','15','16336','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - Haunting Phantoms');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038402','0','0','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - tagged (phase 1)'),
('1038402','0','1','39','3290008','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Spectral Citizen - dies in 5 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038403';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038403','0','0','39','3290004','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Spectral Citizen - a restless soul, 100 %'),
('1038403','0','1','39','3290005','0','0','0','0','0','0','0','50','0','0','0','0','0','0','0','0','Spectral Citizen - a restless soul, 50 %'),
('1038403','0','2','39','3290006','0','0','0','0','0','0','0','33','0','0','0','0','0','0','0','0','Spectral Citizen - a restless soul, 33 %'),
('1038403','0','3','39','3290007','0','0','0','0','0','0','0','25','0','0','0','0','0','0','0','0','Spectral Citizen - a restless soul, 25 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038411';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038411','0','0','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - waves back');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038412';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038412','0','0','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - bows back');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038413';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038413','0','0','1','23','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - flexes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038414';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038414','0','0','1','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - dances');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038415';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038415','0','0','15','6754','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - Slap');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038440';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038440','0','0','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - phase 2: has evaded once'),
('1038440','0','1','33','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - evades');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038441';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038441','0','0','1','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - rude');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038442';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038442','0','0','1','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Citizen - dances');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038501','0','0','15','16336','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - Haunting Phantoms');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038502','0','0','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - tagged (phase 1)'),
('1038502','0','1','39','3290009','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Ghostly Citizen - dies in 5 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038503','0','0','39','3290004','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Ghostly Citizen - a restless soul, 100 %'),
('1038503','0','1','39','3290005','0','0','0','0','0','0','0','50','0','0','0','0','0','0','0','0','Ghostly Citizen - a restless soul, 50 %'),
('1038503','0','2','39','3290006','0','0','0','0','0','0','0','33','0','0','0','0','0','0','0','0','Ghostly Citizen - a restless soul, 33 %'),
('1038503','0','3','39','3290007','0','0','0','0','0','0','0','25','0','0','0','0','0','0','0','0','Ghostly Citizen - a restless soul, 25 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038511';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038511','0','0','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - waves back');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038512';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038512','0','0','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - bows back');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038513';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038513','0','0','1','23','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - flexes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038514';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038514','0','0','1','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - dances');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038515';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038515','0','0','15','6754','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - Slap');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038540';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038540','0','0','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - phase 2: has evaded once'),
('1038540','0','1','33','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - evades');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038541';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038541','0','0','1','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - rude');
DELETE FROM `creature_ai_scripts` WHERE `id`='1038542';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1038542','0','0','1','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ghostly Citizen - dances');
DELETE FROM `creature_ai_scripts` WHERE `id`='1039404';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1039404','0','0','37','4','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Black Guard Sentry - Set Instance Data'),
('1039404','0','10','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Black Guard Sentry - aggro: the gauntlet port shut (trt B287)'),
('1039404','0','11','115','1610041','20000','0','0','54416','0','11','6','0','0','0','0','0','0','0','0','43001','Black Guard Sentry - aggro: the abominations walk down in 20 s (instance_stratholme.cpp:501)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1039405';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1039405','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Black Guard Sentry - Set Instance Data'),
('1039405','0','10','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Black Guard Sentry - evade: the gauntlet port open (trt B287)'),
('1039405','0','11','39','3291057','0','0','0','54416','0','11','6','100','0','0','0','0','0','0','0','43001','Black Guard Sentry - evade: the abominations stop walking down (trt sh-rows-r6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1039440';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1039440','0','0','37','14','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Black Guard Sentry - one more dead (14 + 1)'),
('1039440','0','1','0','0','0','10440','0','0','0','0','0','329204','0','0','0','0','0','0','0','329124','Baron Rivendare - "Time to take matters into my own hands..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041501','0','0','48','100','1','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Ash\'ari Crystal - falls');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041502','0','0','37','6','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Ash\'ari Crystal - one more down (6 + 1, the instance counted)'),
('1041502','0','1','0','6','10399','0','0','0','0','0','0','329110','0','0','0','0','0','0','0','0','Ash\'ari Crystal - toppled (said as Thuzadin Acolyte)'),
('1041502','0','2','37','12','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ash\'ari Crystal - one down (12 = 1)'),
('1041502','0','3','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','429057','Ash\'ari Crystal - all three down: the gauntlet port open'),
('1041502','0','4','80','0','0','0','0','6908','0','14','0','0','0','0','0','0','0','0','0','429057','Ash\'ari Crystal - all three down: the slaughter port open'),
('1041502','0','5','0','6','10399','0','0','0','0','0','0','6289','0','0','0','0','0','0','0','230040','Ash\'ari Crystal - the slaughterhouse open (said as Thuzadin Acolyte)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041603','0','0','37','4','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bile Spewer - Set Instance Data'),
('1041603','0','0','15','16865','3','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Bile Spewer - Cast Spell Spawn Bile Slimes'),
('1041603','0','10','37','13','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Bile Spewer - dead: one more abomination down (13 + 1, trt B287)'),
('1041603','0','11','39','3291005','0','0','0','54416','0','11','2','100','0','0','0','0','0','0','0','329122','Bile Spewer - dead: the thirteenth, Ramstein comes (trt B287)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041604','0','0','37','4','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bile Spewer - Set Instance Data'),
('1041604','0','10','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Bile Spewer - aggro: the gauntlet port shut (trt B287)'),
('1041604','0','11','115','1610041','20000','0','0','54416','0','11','6','0','0','0','0','0','0','0','0','43001','Bile Spewer - aggro: the abominations walk down in 20 s (instance_stratholme.cpp:501)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041605';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041605','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bile Spewer - Set Instance Data'),
('1041605','0','10','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Bile Spewer - evade: the gauntlet port open (trt B287)'),
('1041605','0','11','39','3291057','0','0','0','54416','0','11','6','100','0','0','0','0','0','0','0','43001','Bile Spewer - evade: the abominations stop walking down (trt sh-rows-r6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041703','0','0','37','4','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venom Belcher - Set Instance Data'),
('1041703','0','10','37','13','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Venom Belcher - dead: one more abomination down (13 + 1, trt B287)'),
('1041703','0','11','39','3291005','0','0','0','54416','0','11','2','100','0','0','0','0','0','0','0','329122','Venom Belcher - dead: the thirteenth, Ramstein comes (trt B287)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041704','0','0','37','4','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venom Belcher - Set Instance Data'),
('1041704','0','10','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Venom Belcher - aggro: the gauntlet port shut (trt B287)'),
('1041704','0','11','115','1610041','20000','0','0','54416','0','11','6','0','0','0','0','0','0','0','0','43001','Venom Belcher - aggro: the abominations walk down in 20 s (instance_stratholme.cpp:501)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041705';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041705','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venom Belcher - Set Instance Data'),
('1041705','0','10','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Venom Belcher - evade: the gauntlet port open (trt B287)'),
('1041705','0','11','39','3291057','0','0','0','54416','0','11','6','100','0','0','0','0','0','0','0','43001','Venom Belcher - evade: the abominations stop walking down (trt sh-rows-r6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041801';
DELETE FROM `creature_ai_scripts` WHERE `id`='1041802';
DELETE FROM `creature_ai_scripts` WHERE `id`='1041803';
DELETE FROM `creature_ai_scripts` WHERE `id`='1041804';
DELETE FROM `creature_ai_scripts` WHERE `id`='1041811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041811','0','0','15','15749','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Crimson Guardsman - Shield Charge');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041812','0','0','15','6713','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Crimson Guardsman - Disarm');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041813';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041813','0','0','15','11972','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Crimson Guardsman - Shield Bash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1041814';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1041814','0','0','10','10808','0','0','0','0','0','0','0','0','3290046','-1','7','3614.699951171875','-3187.639892578125','131.406005859375','0','0','Crimson Guardsman - Timmy the Cruel'),
('1041814','0','1','18','200','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Crimson Guardsman - gone (the C++ DeleteLater)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043501','0','0','4','46','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - awake');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043502','0','0','23','10433','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - alive'),
('1043502','0','1','4','46','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - spawning (B287: as the instance made him)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043503','0','0','2','131','3637','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - dead (the display field: a morph is refused on a dead unit)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043511';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043511','0','0','15','16791','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - Furious Anger');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043512';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043512','0','0','15','16793','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - Draining Blow');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043513';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043513','0','0','15','10887','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - Crowd Pummel');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043514';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043514','0','0','15','14099','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - Mighty Blow');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043540';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043540','0','0','44','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043541';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043541','0','0','44','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Magistrate Barthilas - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043640';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043640','0','0','15','16565','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Baroness Anastari - Banshee Wail');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043641';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043641','0','0','15','16867','32','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Baroness Anastari - Banshee Curse');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043642';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043642','0','0','15','18327','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Baroness Anastari - Silence on herself');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043643';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043643','0','0','44','0','0','0','0','0','0','2','24','0','0','0','0','0','0','0','0','0','Baroness Anastari - needs a second on her threat list'),
('1043643','0','1','107','0','0','0','0','0','0','4','8','0','0','0','0','0','0','0','0','329144','Baroness Anastari - a random player above 30 %'),
('1043643','0','2','98','0','3','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Baroness Anastari - the player\'s threat put aside (slot 3)'),
('1043643','0','3','114','3','0','3','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Baroness Anastari - the player\'s health percent kept (her object data 3)'),
('1043643','0','4','114','2','3','2','0','0','0','0','4','0','0','0','0','0','0','0','0','229525','Baroness Anastari - her place kept (z, object data 2), once a fight'),
('1043643','0','5','114','1','2','2','0','0','0','0','4','0','0','0','0','0','0','0','0','229525','Baroness Anastari - her place kept (y, object data 1), once a fight'),
('1043643','0','6','114','0','1','2','0','0','0','0','4','0','0','0','0','0','0','0','0','229525','Baroness Anastari - her place kept (x, object data 0), once a fight'),
('1043643','0','11','4','46','33554432','1','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - not selectable'),
('1043643','0','10','101','3','127','1','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - nothing hurts her'),
('1043643','0','9','15','17244','0','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','Baroness Anastari - Possess'),
('1043643','0','8','6','329','4','1','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Baroness Anastari - to the player'),
('1043643','0','7','10','15384','1000','0','0','0','0','0','4','262160','3290113','-1','3','0','0','0','0','0','Baroness Anastari - a carrier at her spot, for a refused Possess'),
('1043643','0','12','103','0','1','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - out of view, no melee'),
('1043643','0','13','44','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043644';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043644','0','0','44','1','0','0','0','0','0','131','24','0','0','0','0','0','0','0','0','329147','Baroness Anastari - the check: the player is released'),
('1043644','0','1','14','17244','0','0','0','0','0','131','18','0','0','0','0','0','0','0','0','0','Baroness Anastari - Possess off the player'),
('1043644','0','2','94','3','9','0','0','0','0','131','18','0','0','0','0','0','0','0','0','0','Baroness Anastari - the player\'s health percent back (her object data 3)'),
('1043644','0','3','103','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - in view'),
('1043644','0','4','4','46','33554432','2','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - selectable'),
('1043644','0','5','101','3','127','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - hurt by anything again'),
('1043644','0','6','6','329','4','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baroness Anastari - back to her place'),
('1043644','0','7','98','3','3','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Baroness Anastari - the player\'s threat back'),
('1043644','0','8','26','0','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Baroness Anastari - on the player again'),
('1043644','0','9','44','2','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - phase 2'),
('1043644','0','10','39','3291051','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Baroness Anastari - the wait before the next possession'),
('1043644','0','11','15','18327','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Baroness Anastari - Silence on herself'),
('1043644','0','12','115','1043642','13000','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - the Silence timer back to 13 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043645';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043645','0','0','92','3291052','2017','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baroness Anastari - Possess off every player'),
('1043645','0','1','37','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baroness Anastari - done'),
('1043645','0','2','103','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - in view'),
('1043645','0','3','4','46','33554432','2','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - selectable'),
('1043645','0','4','80','0','0','0','0','11415','0','14','0','0','0','0','0','0','0','0','0','43001','Baroness Anastari - ziggurat 1 open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043646';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043646','0','0','92','3291052','2017','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baroness Anastari - Possess off every player'),
('1043646','0','1','103','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - in view'),
('1043646','0','2','4','46','33554432','2','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - selectable'),
('1043646','0','3','101','3','127','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - hurt by anything again'),
('1043646','0','4','114','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - her place forgotten (object data 0 = 0)'),
('1043646','0','5','44','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Baroness Anastari - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043711','0','0','15','4962','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Nerub\'enkan - Encasing Webs, his victim\'s threat dropped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043712','0','0','15','6016','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Nerub\'enkan - Pierce Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043713','0','0','39','3290045','3290044','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Nerub\'enkan - crypt scarabs or an undead one');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043714','0','0','37','2','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nerub\'enkan - done'),
('1043714','0','1','80','0','0','0','0','11414','0','14','0','0','0','0','0','0','0','0','0','43001','Nerub\'enkan - ziggurat 2 open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043811','0','0','15','17503','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Maleki the Pallid - Frostbolt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043812','0','0','15','16869','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Maleki the Pallid - Ice Tomb, his victim\'s threat dropped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043813';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043813','0','0','15','17243','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Maleki the Pallid - Drain Mana');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043814';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043814','0','0','37','3','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Maleki the Pallid - done'),
('1043814','0','1','80','0','0','0','0','11416','0','14','0','0','0','0','0','0','0','0','0','43001','Maleki the Pallid - ziggurat 3 open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043815';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043815','0','0','15','17238','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Maleki the Pallid - Drain Life');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043840';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043840','0','0','43','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Maleki the Pallid - stands');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043841';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043841','0','0','43','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Maleki the Pallid - chases');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043901','0','0','37','4','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ramstein - in progress'),
('1043901','0','1','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Ramstein the Gorger - the gauntlet port shut');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043902';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043902','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ramstein - failed'),
('1043902','0','1','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Ramstein the Gorger - the gauntlet port open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043903';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043903','0','0','37','4','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ramstein - done'),
('1043903','0','1','39','3291003','0','0','0','54416','0','11','2','100','0','0','0','0','0','0','0','43001','Ramstein the Gorger - the slaughter chain');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043911','0','0','15','5568','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Ramstein the Gorger - Trample');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043912';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043912','0','0','15','17307','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ramstein the Gorger - Knockout, his victim\'s threat dropped'),
('1043912','0','1','29','1','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Ramstein the Gorger - his victim\'s threat dropped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044001','0','0','37','5','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baron Rivendare - Set Encounter Data to In Progress'),
('1044001','0','10','10','10931','1800000','0','0','0','0','0','0','0','3291012','-1','6','4045.7099609375','-3357.3798828125','115.0999984741211','2.0799999237060547','329126','Baron Rivendare - aggro: Aurius, for the one who took Dead Man\'s Plea (trt B287)'),
('1044001','0','11','37','7','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','329126','Baron Rivendare - aggro: Aurius fights (7 = 1, trt B287)'),
('1044001','0','12','80','1','0','0','0','11808','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - aggro: Ziggurat 4 shut (trt B287)'),
('1044001','0','13','80','1','0','0','0','35848','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - aggro: Ziggurat 5 shut (trt B287)'),
('1044001','0','14','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - aggro: the gauntlet port shut (trt B287)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044002','0','0','37','5','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baron Rivendare - Set Encounter Data to Failed'),
('1044002','0','0','56','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baron Rivendare - Despawn Guardians'),
('1044002','0','10','80','0','0','0','0','11808','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - evade: Ziggurat 4 open (trt B287)'),
('1044002','0','11','80','0','0','0','0','35848','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - evade: Ziggurat 5 open (trt B287)'),
('1044002','0','12','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - evade: the gauntlet port open (trt B287)'),
('1044002','0','13','39','3291013','0','0','0','10931','100','10','18','100','0','0','0','0','0','0','0','43001','Baron Rivendare - evade: Aurius fails (trt B287)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044003','0','0','37','5','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baron Rivendare - Set Encounter Data to Done'),
('1044003','0','10','80','0','0','0','0','11808','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - dead: Ziggurat 4 open (trt B287)'),
('1044003','0','11','80','0','0','0','0','35848','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - dead: Ziggurat 5 open (trt B287)'),
('1044003','0','12','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Baron Rivendare - dead: the gauntlet port open (trt B287)'),
('1044003','0','13','39','3291014','0','0','0','10931','100','10','18','100','0','0','0','0','0','0','0','43001','Baron Rivendare - dead: Aurius is done (trt B287)'),
('1044003','0','14','39','3291015','0','0','0','54416','0','11','2','100','0','0','0','0','0','0','0','10035004','Baron Rivendare - dead: the run is won (trt B287)'),
('1044003','0','15','39','3291016','0','0','0','54416','0','11','2','100','0','0','0','0','0','0','0','329128','Baron Rivendare - dead: the chest of To Wake the Ashbringer (trt B287)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1044040';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1044040','0','0','4','46','33554434','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Baron Rivendare - not selectable, spawning');
DELETE FROM `creature_ai_scripts` WHERE `id`='1080811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1080811','0','0','15','17470','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Timmy the Cruel - Ravenous Claw');
DELETE FROM `creature_ai_scripts` WHERE `id`='1080812';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1080812','0','0','15','8269','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Timmy the Cruel - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081201','0','0','0','1','0','0','0','0','0','0','0','6441','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - "Today you have unmade..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081202','0','0','27','10812','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - his own entry'),
('1081202','0','1','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081211','0','0','15','17287','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Mind Blast');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081212','0','0','15','17286','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Crusader\'s Hammer');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081213';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081213','0','0','15','17281','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Crusader Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081214','0','0','15','17284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Holy Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081215';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081215','0','0','15','17288','1','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Balnazzar Transform, his casts broken'),
('1081215','0','1','27','10813','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Grand Crusader Dathrohan - Balnazzar'),
('1081215','0','2','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Balnazzar - phase 2: the change, every spell held for 4 s'),
('1081215','0','3','39','3290047','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Balnazzar - his yell in 4 s, then phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081221';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081221','0','0','15','17399','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Balnazzar - Shadow Shock');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081222';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081222','0','0','15','13704','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Balnazzar - Psychic Scream');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081223';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081223','0','0','15','12098','32','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','Balnazzar - Sleep on a random attacker but the first');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081224';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081224','0','0','98','0','2','0','0','0','0','2','16','0','0','0','0','0','0','0','0','329060','Balnazzar - Mind Control: the second\'s threat put aside (slot 2)'),
('1081224','0','1','15','17405','0','0','0','0','0','2','24','0','0','0','0','0','0','0','0','329060','Balnazzar - Mind Control on the second in threat, not asleep');
DELETE FROM `creature_ai_scripts` WHERE `id`='1081231';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1081231','0','0','0','0','0','0','0','0','0','0','0','6442','0','0','0','0','0','0','0','0','Balnazzar - "Damn you mortals!..."'),
('1081231','0','1','39','3290048','3290049','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 1'),
('1081231','0','2','39','3290050','3290051','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 2'),
('1081231','0','3','39','3290052','3290053','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 3'),
('1081231','0','4','39','3290054','3290055','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 4'),
('1081231','0','5','39','3290056','3290057','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 5'),
('1081231','0','6','39','3290058','3290059','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 6'),
('1081231','0','7','39','3290060','3290061','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 7'),
('1081231','0','8','39','3290062','3290063','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 8'),
('1081231','0','9','39','3290064','3290065','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 9'),
('1081231','0','10','39','3290066','3290067','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 10'),
('1081231','0','11','39','3290068','3290069','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 11'),
('1081231','0','12','39','3290070','3290071','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 12'),
('1081231','0','13','39','3290072','3290073','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 13'),
('1081231','0','14','39','3290074','3290075','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 14'),
('1081231','0','15','39','3290076','3290077','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 15'),
('1081231','0','16','39','3290078','3290079','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 16'),
('1081231','0','17','39','3290080','3290081','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 17'),
('1081231','0','18','39','3290082','3290083','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 18'),
('1081231','0','19','39','3290084','3290085','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 19'),
('1081231','0','20','39','3290086','3290087','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 20'),
('1081231','0','21','39','3290088','3290089','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 21'),
('1081231','0','22','39','3290090','3290091','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 22'),
('1081231','0','23','39','3290092','3290093','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 23'),
('1081231','0','24','39','3290094','3290095','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 24'),
('1081231','0','25','39','3290096','3290097','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 25'),
('1081231','0','26','39','3290098','3290099','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 26'),
('1081231','0','27','39','3290100','3290101','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 27'),
('1081231','0','28','39','3290102','3290103','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 28'),
('1081231','0','29','39','3290104','3290105','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 29'),
('1081231','0','30','39','3290106','3290107','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 30'),
('1081231','0','31','39','3290108','3290109','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 31'),
('1081231','0','32','39','3290110','3290111','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Balnazzar - a berserker or a guardian at point 32'),
('1081231','0','33','92','3290112','2017','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Balnazzar - every player in the zone asked (the C++: the whole map)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1091740';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1091740','0','0','37','7','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Aurius - 7 = 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1091741';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1091741','0','0','37','7','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Aurius - 7 = 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1091742';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1091742','0','0','103','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Aurius - out of view');
DELETE FROM `creature_ai_scripts` WHERE `id`='1091743';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1091743','0','0','39','3291046','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Aurius - feigns');
DELETE FROM `creature_ai_scripts` WHERE `id`='1093141';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1093141','0','0','39','3291046','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Aurius - feigns');
DELETE FROM `creature_ai_scripts` WHERE `id`='1093142';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1093142','0','0','39','3291046','0','0','0','10440','100','10','16','100','0','0','0','0','0','0','0','10329138','Aurius - feigns, the Baron nearly dead');
DELETE FROM `creature_ai_scripts` WHERE `id`='1093143';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1093143','0','0','39','3291012','0','0','0','10440','100','10','16','100','0','0','0','0','0','0','0','16000008','Aurius - the Baron again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099701','0','0','80','0','0','0','0','24059','0','14','0','0','0','0','0','0','0','0','0','0','Cannon Master Willey - the gate open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099702','0','0','80','0','0','0','0','24059','0','14','0','0','0','0','0','0','0','0','0','0','Cannon Master Willey - the gate open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099703','0','0','80','1','0','0','0','24059','0','14','0','0','0','0','0','0','0','0','0','0','Cannon Master Willey - the gate shut');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099704','0','0','80','0','0','0','0','24059','0','14','0','0','0','0','0','0','0','0','0','0','Cannon Master Willey - the gate open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099711','0','0','15','15615','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Cannon Master Willey - Pummel');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099712','0','0','15','10101','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Cannon Master Willey - Knock Away');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099713','0','0','15','20463','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Cannon Master Willey - Shoot, his victim 8 yd off or more');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099714','0','0','39','3290037','3290038','3290039','0','0','0','0','0','33','33','34','0','0','0','0','0','0','Cannon Master Willey - one of the nine rifle sets');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099715','0','1','44','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - evading: in melee again (phase 0)'),
('1099715','0','0','68','3290040','2','11054','200','0','0','0','0','0','0','0','0','0','0','0','0','0','Cannon Master Willey - the riflemen gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099740';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099740','0','1','44','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - at range (phase 1)'),
('1099740','0','0','43','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - stands: 8-27 yd in line of sight'),
('1099740','0','2','20','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - stops where he stands');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099741';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099741','0','1','44','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - in melee (phase 0)'),
('1099741','0','0','43','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - chases: otherwise');
DELETE FROM `creature_ai_scripts` WHERE `id`='1099742';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1099742','0','0','43','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Cannon Master Willey - aggro: stands at 8-27 yd in line of sight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1103001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1103001','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mindless Undead - Set Instance Data'),
('1103001','0','10','80','0','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Mindless Undead - evade: the gauntlet port open (trt B287)'),
('1103001','0','11','39','3291057','0','0','0','54416','0','11','6','100','0','0','0','0','0','0','0','43001','Mindless Undead - evade: the abominations stop walking down (trt sh-rows-r6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1103002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1103002','0','0','37','4','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mindless Undead - Set Instance Data'),
('1103002','0','10','80','1','0','0','0','6911','0','14','0','0','0','0','0','0','0','0','0','43001','Mindless Undead - aggro: the gauntlet port shut (trt B287)'),
('1103002','0','11','115','1610041','20000','0','0','54416','0','11','6','0','0','0','0','0','0','0','0','43001','Mindless Undead - aggro: the abominations walk down in 20 s (instance_stratholme.cpp:501)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1112201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1112201','0','1','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Restless Soul - tagged (phase 1)'),
('1112201','0','0','39','3290003','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Restless Soul - freed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1113601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1113601','0','0','0','0','0','0','0','0','0','0','0','329101','329102','329103','329104','0','0','0','0','0','Freed Soul - one of four lines');
DELETE FROM `creature_ai_scripts` WHERE `id`='1113602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1113602','0','0','0','0','0','0','0','0','0','0','0','329101','329102','329103','329104','0','0','0','0','0','Freed Soul - one of four lines');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114301','0','0','0','0','0','0','0','0','0','0','0','6504','0','0','0','0','0','0','0','0','Postmaster Malown - his aggro line');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114302','0','0','0','0','0','0','0','0','0','0','0','6530','0','0','0','0','0','0','0','0','Postmaster Malown - his kill line');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114311';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114311','0','0','15','7713','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Postmaster Malown - Wailing Dead');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114312';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114312','0','0','15','6253','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Postmaster Malown - Backhand');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114313';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114313','0','0','15','8552','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Postmaster Malown - Curse of Weakness');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114314';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114314','0','0','15','12889','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Postmaster Malown - Curse of Tongues');
DELETE FROM `creature_ai_scripts` WHERE `id`='1114315';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1114315','0','0','15','17831','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Postmaster Malown - Call of the Grave');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009240';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009240','0','0','0','1','0','0','0','0','0','0','0','329220','0','0','0','0','0','0','0','0','Dathrohan (attunement) - "The Scarlet Crusade stands tall..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009241';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009241','0','0','15','17284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - Holy Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009242';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009242','0','0','0','0','0','0','0','0','0','0','0','66109','0','0','0','0','0','0','0','0','Dathrohan (attunement) - "The souls of the fallen cry out for vengeance."'),
('14009242','0','1','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3413.550048828125','-3041.97998046875','136.52999877929688','5.329999923706055','0','Dathrohan (attunement) - a Fallen Spirit at point 1'),
('14009242','0','2','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3427.159912109375','-3036.510009765625','136.5399932861328','4.539999961853027','0','Dathrohan (attunement) - a Fallen Spirit at point 2'),
('14009242','0','3','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3440.080078125','-3044.7900390625','136.5399932861328','3.7699999809265137','0','Dathrohan (attunement) - a Fallen Spirit at point 3'),
('14009242','0','4','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3443.5400390625','-3059.699951171875','136.5399932861328','2.9800000190734863','0','Dathrohan (attunement) - a Fallen Spirit at point 4'),
('14009242','0','5','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3435.389892578125','-3072.68994140625','136.5399932861328','2.180000066757202','0','Dathrohan (attunement) - a Fallen Spirit at point 5'),
('14009242','0','6','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3420.360107421875','-3076.070068359375','136.5399932861328','1.409999966621399','0','Dathrohan (attunement) - a Fallen Spirit at point 6'),
('14009242','0','7','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3407.219970703125','-3067.969970703125','136.5399932861328','0.6100000143051147','0','Dathrohan (attunement) - a Fallen Spirit at point 7'),
('14009242','0','8','10','2000013','0','0','0','0','0','0','0','0','0','-1','8','3403.840087890625','-3052.830078125','136.5399932861328','6.110000133514404','0','Dathrohan (attunement) - a Fallen Spirit at point 8'),
('14009242','0','9','44','1','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009243';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009243','0','0','68','3291055','2','2000013','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - dead: the Fallen Spirits gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009244';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009244','0','0','68','3291055','2','2000013','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - evading: the Fallen Spirits gone'),
('14009244','0','1','44','0','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009245';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009245','0','0','15','25292','2','2','495000','0','0','0','4','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - Holy Light');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009246';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009246','0','0','15','25902','2','2','3250','0','0','3','16','0','0','0','0','0','0','0','0','0','Dathrohan (attunement) - Holy Shock');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009340';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009340','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Highlord Mograine (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009341';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009341','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Highlord Mograine (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009440';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009440','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Sir Zeliek (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009441';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009441','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Sir Zeliek (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009540';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009540','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Thane Korth\'azz (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009541';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009541','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Thane Korth\'azz (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009640';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009640','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Lady Blaumeux (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='14009641';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('14009641','0','0','15','28438','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Lady Blaumeux (spirit) - Knockback');
DELETE FROM `creature_ai_scripts` WHERE `id`='1610040';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1610040','0','0','21','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ysida\'s trigger - active');
DELETE FROM `creature_ai_scripts` WHERE `id`='1610041';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1610041','0','0','39','3291006','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','0','Ysida\'s trigger - a Bile Spewer or a Venom Belcher walks down (instance_stratholme.cpp:930-935)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638701';
DELETE FROM `creature_ai_scripts` WHERE `id`='1638702';
DELETE FROM `creature_ai_scripts` WHERE `id`='1638703';
DELETE FROM `creature_ai_scripts` WHERE `id`='1638711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638711','0','0','39','3291056','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Atiesh - Red Lightning in 1 s'),
('1638711','0','1','19','0','0','0','0','0','0','0','0','22738','-1','-1','0','0','0','0','0','0','Atiesh - his staff');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638712','0','0','15','28340','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Atiesh - 28340 kept up');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638713','0','0','15','12787','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Atiesh - 12787 kept up');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638714','0','0','15','28352','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Atiesh - Breath of Sargeras');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638715','0','0','15','19729','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Atiesh - Shadow Bolt at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638716';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638716','0','0','15','28355','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Atiesh - the staff on the ground'),
('1638716','0','1','19','0','0','0','0','0','0','0','0','0','-1','-1','0','0','0','0','0','0','Atiesh - unarmed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1638740';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1638740','0','0','15','28355','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Atiesh - the staff on the ground'),
('1638740','0','1','19','0','0','0','0','0','0','0','0','0','-1','-1','0','0','0','0','0','0','Atiesh - unarmed');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10384' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10385' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10415' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10418' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10435' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10436' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10437' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10438' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10439' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10808' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10812' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10917' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10931' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10997' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11122' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11136' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11143' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='16100' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='16387' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='2000093' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='2000094' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='2000095' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='2000096' AND `patch`='0';
DELETE FROM `gameobject_scripts` WHERE `id`='20761';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('20761','0','0','10','160018','5000','0','0','0','0','0','16','0','3290026','-1','3','3534.660888671875','-2966.511962890625','125.0009994506836','0.5920000076293945','230000','Scarlet Cannon - fired: a cannonball');
DELETE FROM `gameobject_scripts` WHERE `id`='20768';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('20768','0','0','10','160018','5000','0','0','0','0','0','16','0','3290026','-1','3','3534.660888671875','-2966.511962890625','125.0009994506836','0.5920000076293945','230000','Scarlet Cannon - fired: a cannonball');
DELETE FROM `gameobject_scripts` WHERE `id`='399000';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399000','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399001';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399001','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399002';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399002','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399003';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399003','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399004';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399004','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399005';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399005','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399006';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399006','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399007';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399007','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399008';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399008','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399009';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399009','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399010';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399010','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399011';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399011','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399012';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399012','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399013';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399013','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399014';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399014','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399015';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399015','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399016';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399016','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399017';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399017','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399018';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399018','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399019';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399019','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399020';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399020','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399021';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399021','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399022';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399022','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399023';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399023','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399024';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399024','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399025';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399025','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399026';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399026','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399027';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399027','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399028';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399028','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399029';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399029','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399030';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399030','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399031';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399031','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399032';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399032','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399033';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399033','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399034';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399034','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399035';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399035','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399039';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399039','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399040';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399040','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399041';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399041','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399042';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399042','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399043';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399043','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399044';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399044','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399045';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399045','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399046';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399046','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399047';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399047','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399048';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399048','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399049';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399049','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399050';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399050','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399051';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399051','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399052';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399052','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399053';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399053','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399054';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399054','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399055';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399055','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399056';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399056','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399057';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399057','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399058';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399058','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399059';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399059','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399060';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399060','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399061';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399061','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='399062';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('399062','0','0','39','3290025','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','230000','Supply Crate - opened');
DELETE FROM `gameobject_scripts` WHERE `id`='45220';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('45220','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('45220','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('45220','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('45220','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('45220','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='47273';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('47273','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('47273','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('47273','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('47273','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('47273','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='47274';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('47274','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('47274','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('47274','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('47274','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('47274','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='47275';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('47275','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('47275','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('47275','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('47275','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('47275','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='47276';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('47276','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('47276','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('47276','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('47276','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('47276','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='47277';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('47277','0','0','39','3290001','0','0','0','0','0','0','16','100','0','0','0','0','0','0','0','10329003','Postbox - opened: three postmen'),
('47277','0','1','15','24627','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10329005','Postbox - the third: the player summons Postmaster Malown'),
('47277','0','2','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10329005','Postbox - the postmaster come (9 = 3)'),
('47277','0','3','37','9','4','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329007','Postbox - the second box (9 = 4, the instance counts)'),
('47277','0','4','37','9','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','329011','Postbox - the first box (9 = 1, the instance counts)');
DELETE FROM `gameobject_scripts` WHERE `id`='49592';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('49592','0','0','39','3291002','0','0','0','54416','0','11','6','100','0','0','0','0','0','0','0','10230228','Gauntlet Gate - opened first: the Baron run (B287: its first step sets 0 = 1)');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('11414','0','70026','0','0','0','0','0','Ziggurat 2: open once Nerub\'enkan is dead');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('11415','0','10070025','0','0','0','0','0','Ziggurat 1: open once Baroness Anastari is dead (the C++ read Nerub\'enkan\'s slot: a typo)');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('11416','0','10230209','0','0','0','0','0','Ziggurat 3: open once Maleki the Pallid is dead');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('11808','0','230210','0','0','0','0','0','Ziggurat 4: open once Ramstein is dead');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('11808','1','10329101','-1','0','0','0','3291001','Ziggurat 4: Ramstein summoned, not dead: he comes back');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('35848','0','230210','0','0','0','0','0','Ziggurat 5: open once Ramstein is dead');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('49592','0','43001','-1','2','0','0','0','Gauntlet Gate: locked, or the client will not use it (:277-279)');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('6908','0','429057','0','0','0','0','0','Slaughter port: open once the three crystals are down');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('6911','0','429057','0','0','0','0','0','Gauntlet port: open once the three crystals are down');
DELETE FROM `generic_scripts` WHERE `id`='3290028';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3290028','0','2','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3540.65185546875','-2964.51904296875','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 1, point 4)'),
('3290028','0','1','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3542.206298828125','-2965.929931640625','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 1, point 2)'),
('3290028','0','0','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3537.2724609375','-2958.179931640625','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 1, point 1)');
DELETE FROM `generic_scripts` WHERE `id`='3290030';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3290030','0','2','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3538.0947265625','-2963.123291015625','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 3, point 6)'),
('3290030','0','1','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3540.65185546875','-2964.51904296875','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 3, point 4)'),
('3290030','0','0','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3539.41748046875','-2959.667236328125','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 3, point 3)');
DELETE FROM `generic_scripts` WHERE `id`='3290031';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3290031','0','2','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3535.7275390625','-2969.776123046875','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 4, point 7)'),
('3290031','0','1','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3531.92724609375','-2962.977294921875','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 4, point 5)'),
('3290031','0','0','10','11054','240000','0','0','0','0','0','16','0','3290027','-1','3','3540.65185546875','-2964.51904296875','125.00101470947266','0.5920069813728333','0','Cannon Master Willey - a Crimson Rifleman (set 4, point 4)');
DELETE FROM `quest_end_scripts` WHERE `id`='5122';
REPLACE INTO `quest_end_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5122','0','0','4','147','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','329142','The Medallion of Faith - Aurius is no questgiver any more'),
('5122','0','1','37','7','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','329142','The Medallion of Faith - his event special (7 = 4)');
UPDATE `quest_template` SET `CompleteScript`='5122' WHERE `entry`='5122' AND `patch`='0';
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (10384, 10385, 10415, 10418, 10435, 10436, 10437, 10438, 10439, 10808, 10812, 10997, 11122, 11136, 11143)
  AND `script_name` IN ('boss_baroness_anastari', 'boss_cannon_master_willey', 'boss_dathrohan_balnazzar', 'boss_magistrate_barthilas', 'boss_maleki_the_pallid', 'boss_nerubenkan', 'boss_postmaster_malown', 'boss_ramstein_the_gorger', 'boss_timmy_the_cruel', 'mob_freed_soul', 'mob_restless_soul', 'mobs_cristal_zuggurat', 'mobs_spectral_ghostly_citizen', 'npc_crimson_guardsman');
UPDATE `spell_template` SET `script_name`='' WHERE `entry` IN (16336)
  AND `script_name` IN ('spell_haunting_phantoms');
UPDATE `creature_template` SET `ai_name` = 'EventAI' WHERE `ai_name` = '' AND `entry` IN (2000092);
