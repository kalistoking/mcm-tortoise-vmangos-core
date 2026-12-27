-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
-- 309966: Mandokir's victim under 50 %, within 5 yd in combat reach (309965) and in sight, what the C++ checks before it casts Mortal
-- Strike. A strike the spell itself then refuses counts as cast, as in the C++: the next try is 15 s later.
-- 309967: Mandokir does not watch a player and no cast of his is held. A cast sets object data 1 and the timer 1138211, which clears it:
-- 3 s after Whirlwind, 1 s after Charge and Decapitate, 0.5 s after Frightening Shout and Mortal Strike.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(16000000,34,13,29,2,0,0),
(16000001,-1,329152,329152,0,0,0),
(309965,1038,5,2,20,0,0),
(309966,-1,70043,309965,189002,229561,0),
(309967,-1,329152,229561,0,0,0);
UPDATE `conditions` SET `value4`='469181' WHERE `condition_entry`='309681';
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309101','Ssserenity..at lassst!','Ssserenity..at lassst!','1','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309102','Let the coils of hate unfurl!','Let the coils of hate unfurl!','1','8421','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309103','Gurubashi Bat Rider becomes fully engulfed in flames.','Gurubashi Bat Rider becomes fully engulfed in flames.','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309104','Gurubashi Bat Rider gets a crazed look in his eye.','Gurubashi Bat Rider gets a crazed look in his eye.','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309201','Lord Hir\'eek, grant me wings of vengance!','Lord Hir\'eek, grant me wings of vengance!','1','8417','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309202','Finally ...death. Curse you Hakkar! Curse you!','Finally ...death. Curse you Hakkar! Curse you!','1','8422','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309203','Jeklik emits a deafening shriek, calling for help.','Jeklik emits a deafening shriek, calling for help.','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309204','Jeklik begins to cast a Great Heal!','Jeklik begins to cast a Great Heal!','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309205','I command you to rain fire down upon these invaders!','I command you to rain fire down upon these invaders!','1','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309301','Bethekk, your priestess calls upon your might!','Bethekk, your priestess calls upon your might!','1','8416','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309302','At last, I am free of the Soulflayer!','At last, I am free of the Soulflayer!','1','8412','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309303','I\'ll feed your souls to Hakkar himself!','I\'ll feed your souls to Hakkar himself!','1','8413','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309304','%s goes into a rage after seeing his raptor fall in battle!','%s goes into a rage after seeing his raptor fall in battle!','2','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309306','GRATS!','GRATS!','6','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309402','PRIDE HERALDS THE END OF YOUR WORLD. COME, MORTALS! FACE THE WRATH OF THE SOULFLAYER!','PRIDE HERALDS THE END OF YOUR WORLD. COME, MORTALS! FACE THE WRATH OF THE SOULFLAYER!','1','8414','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309403','Draw me to your web mistress Shadra. Unleash your venom!','Draw me to your web mistress Shadra. Unleash your venom!','1','8418','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309406','Bless you mortal for this release. Hakkar controls me no longer...','Bless you mortal for this release. Hakkar controls me no longer...','1','8423','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309409','Shirvallah, fill me with your RAGE!','Shirvallah, fill me with your RAGE!','1','8419','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('309410','Hakkar binds me no more! Peace at last!','Hakkar binds me no more! Peace at last!','1','8424','0','0','0','0','0','0','0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134731','11347','0','6','6','100','0','0','0','0','0','1134731','0','0','Zealot Lor\'Khan - dead in phase 0: the fake death, raised by a living one of the three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134732','11347','0','4','0','100','0','0','0','0','0','1134732','0','0','Zealot Lor\'Khan - aggro: in progress (8 = 1), the others on the same player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134733','11347','0','0','0','100','1','1000','1000','61000','61000','1134733','0','0','Zealot Lor\'Khan - Lightning Shield');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134734','11347','0','0','0','100','1','16000','16000','20000','28000','1134734','0','0','Zealot Lor\'Khan - Bloodlust');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134735','11347','0','0','0','100','9','32000','32000','12000','12000','1134735','0','0','Zealot Lor\'Khan - Greater Heal: himself under 50 %, else the friend missing most health');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134736','11347','0','0','0','100','1','6000','6000','15000','25000','1134736','0','0','Zealot Lor\'Khan - Disarm');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134737','11347','0','21','0','100','0','0','0','0','0','1134737','0','0','Zealot Lor\'Khan - home: not started (8 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134738','11347','0','11','0','100','1','0','0','0','0','1134738','0','0','Zealot Lor\'Khan - spawned: not started (8 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134831','11348','0','6','6','100','0','0','0','0','0','1134831','0','0','Zealot Zath - dead in phase 0: the fake death, raised by a living one of the three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134832','11348','0','4','0','100','0','0','0','0','0','1134832','0','0','Zealot Zath - aggro: in progress (7 = 1), the others on the same player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134833','11348','0','0','0','100','1','13000','13000','22000','26000','1134833','0','0','Zealot Zath - Sweeping Strikes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134834','11348','0','0','0','100','1','8000','8000','8000','16000','1134834','0','0','Zealot Zath - Sinister Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134835','11348','0','0','0','100','1','25000','25000','17000','27000','1134835','0','0','Zealot Zath - Gouge, his threat on the victim cut');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134836','11348','0','13','0','100','1','15000','25000','0','0','1134836','0','0','Zealot Zath - Kick on a victim that casts, then every 15-25 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134837','11348','0','0','0','100','1','5000','5000','10000','20000','1134837','0','0','Zealot Zath - Blind');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134838','11348','0','21','0','100','0','0','0','0','0','1134838','0','0','Zealot Zath - home: not started (7 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1134839','11348','0','11','0','100','1','0','0','0','0','1134839','0','0','Zealot Zath - spawned: not started (7 = 0)');
DELETE FROM `creature_ai_events` WHERE `id`='1135201';
DELETE FROM `creature_ai_events` WHERE `id`='1135204';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1135211','11352','0','4','0','100','0','0','0','0','0','1135211','0','0','Gurubashi Berserker - aggro: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1135212','11352','0','0','0','100','9','10000','10000','10000','10000','1135212','0','0','Gurubashi Berserker - Knock Away, threat wiped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1135213','11352','0','0','0','100','9','5000','5000','14000','16000','1135213','0','0','Gurubashi Berserker - Thunderclap');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1135214','11352','0','0','0','100','9','15000','15000','25000','30000','1135214','0','0','Gurubashi Berserker - Intimidating Roar, threat wiped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1135215','11352','0','2','0','100','0','49','0','0','0','1135215','0','0','Gurubashi Berserker - Enrage under half health');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138001','11380','0','4','0','100','0','0','0','0','0','1138001','0','0','Jin\'do the Hexxer - aggro: his yell, in progress (11)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138002','11380','0','0','0','100','9','3000','6000','3000','9000','1138002','0','0','Jin\'do the Hexxer - Delusions of Jin\'do at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138003','11380','0','0','0','100','9','6000','8000','7000','8000','1138003','0','0','Jin\'do the Hexxer - Shade of Jin\'do on a random player, if it has Delusions');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138004','11380','0','17','0','100','1','14986','0','0','0','1138004','0','0','Jin\'do the Hexxer - a Shade summoned: set on the deluded player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138005','11380','0','7','0','100','0','0','0','0','0','1138005','0','0','Jin\'do the Hexxer - evading: his Shades gone, not started (11)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138006','11380','0','6','0','100','0','0','0','0','0','1138006','0','0','Jin\'do the Hexxer - dead: his Shades gone, done (11)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138031','11380','0','0','0','100','1','10000','20000','500','500','1138031','0','0','Jin\'do the Hexxer - the Brain Wash Totem, first at 10-20 s, then 10-30 s after a cast, every 500 ms while refused or nobody else is on his list');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138032','11380','309660','0','0','100','1','20000','30000','20000','30000','1138032','0','0','Jin\'do the Hexxer - Powerful Healing Ward, if none stands within 200 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138033','11380','0','0','0','100','9','20000','50000','20000','60000','1138033','0','0','Jin\'do the Hexxer - Hex');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138034','11380','0','36','0','100','1','17172','0','0','0','1138034','0','0','Jin\'do the Hexxer - Hex landed: the victim\'s threat put aside (slot 1) and dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138035','11380','0','0','0','100','9','15000','30000','15000','35000','1138035','0','0','Jin\'do the Hexxer - Banish at a random player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138036','11380','0','7','0','100','0','0','0','0','0','1138036','0','0','Jin\'do the Hexxer - evading: his Brain Wash Totems and Healing Wards gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138037','11380','0','6','0','100','0','0','0','0','0','1138037','0','0','Jin\'do the Hexxer - dead: his Brain Wash Totems and Healing Wards gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138201','11382','0','1','0','100','1','1000','1000','1000','1000','1138201','0','0','Bloodlord Mandokir - every second: unlocked once the Speaker is dead, locked while he lives');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138202','11382','0','11','0','100','1','0','0','0','0','1138202','0','0','Bloodlord Mandokir - spawned: mounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138203','11382','0','21','0','100','0','0','0','0','0','1138203','0','0','Bloodlord Mandokir - home: mounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138204','11382','0','4','0','100','0','0','0','0','0','1138204','0','0','Bloodlord Mandokir - aggro: his line, the zone, dismounted, Ohgan at his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138205','11382','0','7','0','100','0','0','0','0','0','1138205','0','0','Bloodlord Mandokir - evading: Ohgan gone, not started (5), his own level again');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138206','11382','33004','0','0','100','136','0','0','0','0','1138206','0','0','Bloodlord Mandokir - Ohgan done (5 = 3): Enrage tried every update until accepted, then his emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138207','11382','0','31','0','100','1','1','0','0','0','1138207','0','0','Bloodlord Mandokir - a player killed: Level Up, his level +1, his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138208','11382','0','5','0','100','1','0','0','1','0','1138208','0','0','Bloodlord Mandokir - a player killed: Level Up, his level +1, his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138209','11382','0','31','0','33','1','1','0','0','0','1138209','0','0','Bloodlord Mandokir - a player killed, 1 in 3: "GRATS!" as Jin\'do');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138210','11382','0','5','0','33','1','0','0','1','0','1138210','0','0','Bloodlord Mandokir - a player killed, 1 in 3: "GRATS!" as Jin\'do');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138211','11382','0','0','0','100','128','0','0','0','0','1138211','0','0','Bloodlord Mandokir - his casts are free again: at the pull, then when a cast\'s hold is over');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138231','11382','0','4','0','100','0','0','0','0','0','1138231','0','0','Bloodlord Mandokir - aggro: the 19 Chained Spirits');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138232','11382','0','7','0','100','0','0','0','0','0','1138232','0','0','Bloodlord Mandokir - evading: his Chained Spirits gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138233','11382','309967','0','0','100','133','33000','33000','20000','20000','1138233','0','0','Bloodlord Mandokir - the Watch, first at 33 s, then every 20 s, not while he watches');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138234','11382','0','0','1','100','1','250','250','250','250','1138234','0','0','Bloodlord Mandokir - the Watch: every 250 ms, did the player move or act?');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138235','11382','309967','0','0','100','133','15000','15000','5000','10000','1138235','0','0','Bloodlord Mandokir - Charge and fear, first at 15 s, then 30-35 s after a Charge, 5-10 s when nobody stands 8-40 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138236','11382','309967','0','0','100','141','20000','20000','18000','18000','1138236','0','0','Bloodlord Mandokir - Whirlwind');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138237','11382','309966','0','0','100','133','1000','1000','15000','15000','1138237','0','0','Bloodlord Mandokir - Mortal Strike on a victim under 50 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138238','11382','309634','10','0','100','1','1','40','1000','1000','1138238','0','0','Bloodlord Mandokir - unlocked, a player in sight within 40 yd: attacked');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138239','11382','11000085','5','0','100','1','0','0','1','0','1138239','0','0','Bloodlord Mandokir - a player killed: the nearest ready spirit goes to him');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138240','11382','0','6','0','100','0','0','0','0','0','1138240','0','0','Bloodlord Mandokir - dead: his Chained Spirits gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1138241','11382','11000085','31','0','100','1','1','0','0','0','1138239','0','0','Bloodlord Mandokir - told of the player Ohgan killed: the nearest ready spirit goes to him');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1183101','11831','0','0','0','100','9','5000','5000','20000','40000','1183101','0','0','Hakkari Witch Doctor - Malefice at a player out of melee');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1183102','11831','0','0','0','100','9','4000','4000','5000','20000','1183102','0','0','Hakkari Witch Doctor - Shadow Shock at a player out of melee');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1183103','11831','0','0','0','100','9','15000','15000','10000','40000','1183103','0','0','Hakkari Witch Doctor - four toads at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1183104','11831','0','0','0','100','1','15000','15000','1000','1000','1183104','0','0','Hakkari Witch Doctor - the nearest toad freed into a voodoo spirit');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1183105','11831','0','6','0','100','0','0','0','0','0','1183105','0','0','Hakkari Witch Doctor - dead: a voodoo spirit at his killer');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450701','14507','0','4','0','100','0','0','0','0','0','1450701','0','0','High Priest Venoxis - aggro: in progress (3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450702','14507','0','7','0','100','0','0','0','0','0','1450702','0','0','High Priest Venoxis - evading: his cobras and serpents gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450703','14507','0','21','0','100','0','0','0','0','0','1450703','0','0','High Priest Venoxis - home: his cobras back, not started (3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450704','14507','0','6','0','100','0','0','0','0','0','1450704','0','0','High Priest Venoxis - dead: done (3), his line, Hakkar\'s power taken');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450705','14507','0','2','0','100','4','49','0','0','0','1450705','0','0','High Priest Venoxis - under half health: the snake (phase 1), threat wiped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450706','14507','0','2','0','100','12','19','0','0','0','1450706','0','0','High Priest Venoxis - Frenzy under 20 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450707','14507','0','6','0','100','0','0','0','0','0','1450707','0','0','High Priest Venoxis - dead: Hakkar\'s power recounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450711','14507','5500918','0','2','100','16385','7500','7500','14000','16000','1450711','0','0','High Priest Venoxis - Holy Nova');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450712','14507','5500918','0','2','100','16385','35000','35000','16000','18000','1450712','0','0','High Priest Venoxis - Dispel Magic');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450713','14507','5500918','0','2','100','16385','10000','10000','8000','12000','1450713','0','0','High Priest Venoxis - Holy Fire');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450714','14507','5500918','0','2','100','16385','30500','30500','20000','22000','1450714','0','0','High Priest Venoxis - Renew');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450715','14507','5500918','0','2','100','16385','30000','30000','15000','25000','1450715','0','0','High Priest Venoxis - Holy Wrath');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450721','14507','5500918','0','1','100','16393','2000','2000','7000','10000','1450721','0','0','High Priest Venoxis - Poison Cloud');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450722','14507','5500918','0','1','100','16393','5000','5000','10000','20000','1450722','0','0','High Priest Venoxis - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450723','14507','5500918','0','1','100','16393','5500','5500','15000','20000','1450723','0','0','High Priest Venoxis - Venom Spit at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450724','14507','5500918','0','1','100','16393','10000','10000','10000','10000','1450724','0','0','High Priest Venoxis - Parasitic Serpent at a random attacker, a serpent set on the same one');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1450731','14507','309642','0','0','100','1','1000','1000','1000','1000','1450731','0','0','High Priest Venoxis - off his floor (z above 43 or below 27): evade');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451001','14510','0','6','0','100','0','0','0','0','0','1451001','0','0','High Priestess Mar\'li - dead: done (4), Hakkar weakened and recounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451031','14510','0','4','0','100','0','0','0','0','0','1451031','0','0','High Priestess Mar\'li - aggro: her trash into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451032','14510','0','11','0','100','1','0','0','0','0','1451032','0','0','High Priestess Mar\'li - spawned: not started, the eggs ready, her spawn gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451033','14510','0','4','0','100','0','0','0','0','0','1451033','0','0','High Priestess Mar\'li - aggro: her line, in progress (4 = 1), the first four eggs');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451034','14510','0','6','0','100','0','0','0','0','0','1451034','0','0','High Priestess Mar\'li - dead: her line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451035','14510','0','36','0','100','1','24110','1','0','0','1451035','0','0','High Priestess Mar\'li - Enveloping Webs hit a player: his threat gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451036','14510','0','0','2','100','1','15000','15000','10000','20000','1451036','0','0','High Priestess Mar\'li - Poison Volley');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451037','14510','0','0','2','100','1','30000','30000','20000','50000','1451037','0','0','High Priestess Mar\'li - Drain Life');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451038','14510','0','0','2','100','1','0','0','10000','20000','1451038','0','0','High Priestess Mar\'li - Aggrandir, if she has none');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451039','14510','0','0','2','100','1','20000','20000','20000','30000','1451039','0','0','High Priestess Mar\'li - 1 to 4 more eggs, first at 20 s, then every 20-30 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451040','14510','0','0','1','100','1','5000','5000','11000','21000','1451040','0','0','High Priestess Mar\'li - the webs and the charge, first at 5 s, then every 10-20 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451041','14510','0','0','1','100','1','1000','1000','25000','35000','1451041','0','0','High Priestess Mar\'li - Corrosive Poison');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451042','14510','0','0','2','100','1','35000','35000','35000','35000','1451042','0','0','High Priestess Mar\'li - the spider after 35 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451043','14510','0','0','1','100','1','35000','35000','35000','35000','1451043','0','0','High Priestess Mar\'li - the troll again after 35 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451044','14510','0','0','0','100','1','5000','5000','10000','20000','1451044','0','0','High Priestess Mar\'li - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451045','14510','0','21','0','100','0','0','0','0','0','1451045','0','0','High Priestess Mar\'li - home: not started, the eggs ready, her spawn gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451501','14515','0','4','0','100','0','0','0','0','0','1451501','0','0','High Priestess Arlokk - aggro: her line, the forcefield up, the zone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451502','14515','0','21','0','100','0','0','0','0','0','1451502','0','0','High Priestess Arlokk - home: not started (1), the forcefield down, the gong back, gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451503','14515','0','6','0','100','0','0','0','0','0','1451503','0','0','High Priestess Arlokk - dead: her line, done (1), the forcefield down, Hakkar weakened');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451531','14515','0','11','0','100','1','0','0','0','0','1451531','0','0','High Priestess Arlokk - at rest: troll form, selectable, no panthers counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451532','14515','0','21','0','100','0','0','0','0','0','1451532','0','0','High Priestess Arlokk - at rest: troll form, selectable, no panthers counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451533','14515','0','0','6','100','9','8000','8000','15000','15000','1451533','0','0','High Priestess Arlokk - Shadow Word: Pain');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451534','14515','0','0','6','100','9','6000','6000','6000','12000','1451534','0','0','High Priestess Arlokk - Backstab');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451535','14515','0','0','6','100','1','35000','35000','500','500','1451535','0','0','High Priestess Arlokk - the Mark of Arlokk, first at 35 s, then every 15 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451536','14515','0','0','6','100','0','35000','35000','0','0','1451536','0','0','High Priestess Arlokk - the first vanish at 35 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451537','14515','16000000','0','0','100','16385','5000','5000','5000','5000','1451537','0','0','High Priestess Arlokk - two panthers every 5 s while under 30 have come (slot 13)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451538','14515','0','0','3','100','9','5000','9000','5000','9000','1451538','0','0','High Priestess Arlokk - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451539','14515','0','0','3','100','9','15000','15000','16000','16000','1451539','0','0','High Priestess Arlokk - Ravage');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451540','14515','0','0','3','100','9','14000','14000','17000','27000','1451540','0','0','High Priestess Arlokk - Gouge, its victim\'s threat down 80 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451541','14515','0','0','3','100','9','4000','4000','16000','16000','1451541','0','0','High Priestess Arlokk - Whirlwind');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451542','14515','0','6','0','100','0','0','0','0','0','1451542','0','0','High Priestess Arlokk - dead: in sight, her own size, selectable');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451543','14515','0','0','5','100','1','35000','50000','35000','50000','1451543','0','0','High Priestess Arlokk - back after 35-50 s vanished');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451701','14517','0','11','0','100','1','0','0','0','0','1451701','0','0','High Priestess Jeklik - at rest: channeling, her size, failed (2)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451702','14517','0','7','0','100','0','0','0','0','0','1451702','0','0','High Priestess Jeklik - at rest: channeling, her size, failed (2)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451703','14517','0','21','0','100','0','0','0','0','0','1451703','0','0','High Priestess Jeklik - home: channeling, her own size');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451704','14517','0','4','0','100','0','0','0','0','0','1451704','0','0','High Priestess Jeklik - aggro: her bat form, flying, in progress (2)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451705','14517','0','6','0','100','0','0','0','0','0','1451705','0','0','High Priestess Jeklik - dead: her line, done (2), Hakkar weakened');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451706','14517','0','2','0','100','0','49','0','0','0','1451706','0','0','High Priestess Jeklik - under half: her troll form, every threat wiped (phase 1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451707','14517','0','6','0','100','0','0','0','0','0','1451707','0','0','High Priestess Jeklik - dead: Hakkar\'s power recounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451711','14517','0','0','2','100','45','10000','10000','15000','30000','1451711','0','0','High Priestess Jeklik - Charge at a player out of melee');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451712','14517','0','0','2','100','45','12000','12000','20000','24000','1451712','0','0','High Priestess Jeklik - Sonic Burst');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451713','14517','0','0','2','100','45','8000','8000','12000','15000','1451713','0','0','High Priestess Jeklik - Swoop');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451714','14517','0','0','2','100','45','9000','9000','16000','18000','1451714','0','0','High Priestess Jeklik - Pierce Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451715','14517','309772','0','0','100','16385','40000','40000','65000','65000','1451715','0','0','High Priestess Jeklik - every 65 s: six bats from the cave, each at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451721','14517','0','0','1','100','45','9000','9000','8000','12000','1451721','0','0','High Priestess Jeklik - Shadow Word: Pain at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451722','14517','0','0','1','100','45','20000','20000','20000','25000','1451722','0','0','High Priestess Jeklik - Great Heal, with its emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451723','14517','0','0','1','100','45','2000','2000','25000','30000','1451723','0','0','High Priestess Jeklik - Mind Flay at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451724','14517','0','0','1','100','45','26000','26000','25000','30000','1451724','0','0','High Priestess Jeklik - Curse of Blood at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451725','14517','0','0','1','100','45','12000','12000','30000','30000','1451725','0','0','High Priestess Jeklik - Screech');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1451726','14517','0','0','1','100','1','10000','10000','10000','10000','1451726','0','0','High Priestess Jeklik - every 10 s: a bomb bat over a random attacker, her yell');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459901','14599','0','6','1','100','0','0','0','0','0','1459901','0','0','High Priest Thekal - dead: done (6), Hakkar weakened and recounted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459931','14599','0','6','6','100','0','0','0','0','0','1459931','0','0','High Priest Thekal - dead in phase 0: the fake death, raised by a living one of the three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459932','14599','0','6','6','100','0','0','0','0','0','1459932','0','0','High Priest Thekal - dead in phase 0: with none left to raise him, the tiger');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459933','14599','0','4','0','100','0','0','0','0','0','1459933','0','0','High Priest Thekal - aggro: in progress (6 = 1), the zone and the zealots on the same player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459934','14599','0','4','3','100','0','0','0','0','0','1459934','0','0','High Priest Thekal - aggro as the tiger: his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459935','14599','0','21','0','100','0','0','0','0','0','1459935','0','0','High Priest Thekal - home: not started, the zealots back, the troll again');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459936','14599','0','6','3','100','0','0','0','0','0','1459936','0','0','High Priest Thekal - dead for good: his line, the zealots done too (8, 7 = 3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459937','14599','0','0','6','100','1','4000','4000','15000','20000','1459937','0','0','High Priest Thekal - Mortal Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459938','14599','0','0','6','100','9','9000','9000','20000','25000','1459938','0','0','High Priest Thekal - Silence on a caster within 40 yd, first at 9 s, then every 20-25 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459939','14599','0','0','3','100','1','12000','12000','500','500','1459939','0','0','High Priest Thekal - the charge, first at 12 s, then 15-22 s after a charge, 500 ms when no mover stands 5-35 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459940','14599','0','0','3','100','1','30000','30000','30000','30000','1459940','0','0','High Priest Thekal - Frenzy');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459941','14599','0','0','3','100','1','4000','4000','16000','21000','1459941','0','0','High Priest Thekal - Force Punch');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459942','14599','0','2','3','100','0','10','0','0','0','1459942','0','0','High Priest Thekal - under 11 %: Enrage');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459943','14599','0','0','3','100','1','25000','25000','10000','10000','1459943','0','0','High Priest Thekal - two tigers kept up, first at 25 s, then every 10 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1459944','14599','0','11','0','100','1','0','0','0','0','1459944','0','0','High Priest Thekal - spawned: not started, the zealots back, the troll again');
DELETE FROM `creature_ai_events` WHERE `id`='1475001';
DELETE FROM `creature_ai_events` WHERE `id`='1475003';
DELETE FROM `creature_ai_events` WHERE `id`='1475005';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1475011','14750','0','4','0','100','0','0','0','0','0','1475011','0','0','Gurubashi Bat Rider - aggro: Demoralizing Shout');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1475012','14750','0','2','0','100','0','39','0','0','0','1475012','0','0','Gurubashi Bat Rider - under 40 %: Unstable Concoction, one of its two emotes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1475013','14750','0','0','0','100','9','8000','8000','25000','25000','1475013','0','0','Gurubashi Bat Rider - Battle Command');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1475014','14750','0','0','0','100','9','6500','6500','15000','15000','1475014','0','0','Gurubashi Bat Rider - Infected Bite');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1475015','14750','0','0','0','100','9','6000','6000','6000','6000','1475015','0','0','Gurubashi Bat Rider - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483401','14834','0','11','0','100','1','0','0','0','0','1483401','0','0','Hakkar - spawned: Hakkar\'s power counted');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483431','14834','0','11','0','100','1','0','0','0','0','1483431','0','0','Hakkar - spawned: not started (9 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483432','14834','0','4','0','100','0','0','0','0','0','1483432','0','0','Hakkar - aggro: in progress (9 = 1), his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483433','14834','0','6','0','100','0','0','0','0','0','1483433','0','0','Hakkar - dead: done (9 = 3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483434','14834','309630','0','0','100','1','1000','1000','1000','1000','1483434','0','0','Hakkar - off his platform (z above 57 or below 46): evade');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483435','14834','5500918','0','0','100','16385','17000','17000','500','500','1483435','0','0','Hakkar - Cause Insanity, first at 17 s, then every 20-25 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483436','14834','5500918','0','0','100','16393','90000','90000','90000','90000','1483436','0','0','Hakkar - Blood Siphon');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483437','14834','5500918','0','0','100','16393','15000','15000','14000','16000','1483437','0','0','Hakkar - Corrupted Blood on a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483438','14834','5500918','0','0','100','16393','600000','600000','2000','2000','1483438','0','0','Hakkar - Berserk, after 10 minutes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483439','14834','10309653','0','0','100','16393','4000','4000','10000','14000','1483439','0','0','Hakkar - Aspect of Jeklik, while the priest of slot 2 is not done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483440','14834','10309654','0','0','100','16393','7000','7000','8000','8000','1483440','0','0','Hakkar - Aspect of Venoxis, while the priest of slot 3 is not done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483441','14834','10309655','0','0','100','16393','12000','12000','10000','10000','1483441','0','0','Hakkar - Aspect of Mar\'li, while the priest of slot 4 is not done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483442','14834','10309656','0','0','100','16393','8000','8000','15000','15000','1483442','0','0','Hakkar - Aspect of Thekal, while the priest of slot 6 is not done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483443','14834','10309657','0','0','100','16393','18000','18000','10000','15000','1483443','0','0','Hakkar - Aspect of Arlokk, while the priest of slot 1 is not done');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1483444','14834','0','7','0','100','0','0','0','0','0','1483444','0','0','Hakkar - evading: not started (9 = 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1496501','14965','0','11','0','100','1','0','0','0','0','1496501','0','0','Frenzied Bloodseeker Bat - over the fight: unselectable, standing, the zone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1496502','14965','309310','0','0','100','1','2000','2000','5000','10000','1496502','0','0','Frenzied Bloodseeker Bat - Throw Liquid Fire at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1496503','14965','0','36','0','100','1','23970','0','0','0','1496503','0','0','Frenzied Bloodseeker Bat - its fire landed: Inferno there');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1496504','14965','309311','0','0','100','1','500','500','500','500','1496504','0','0','Frenzied Bloodseeker Bat - Jeklik no longer fighting: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1496505','14965','309311','1','0','100','1','500','500','500','500','1496505','0','0','Frenzied Bloodseeker Bat - Jeklik no longer fighting: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498601','14986','0','11','0','100','1','0','0','0','0','1498601','0','0','Shade of Jin\'do - invisible');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498602','14986','0','7','0','100','0','0','0','0','0','1498602','0','0','Shade of Jin\'do - invisible');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498603','14986','309312','37','0','100','1','100','2','0','0','1498603','0','0','Shade of Jin\'do - hit by one not deluded: no damage');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498604','14986','0','24','0','100','1','17172','1','500','500','1498604','0','0','Shade of Jin\'do - its victim hexed: its threat wiped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498605','14986','0','0','0','100','1','1000','1000','2000','2000','1498605','0','0','Shade of Jin\'do - Shadow Shock');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498801','14988','0','5','0','100','1','0','0','1','0','1498801','0','0','Ohgan - a player killed: Mandokir told, as if he had killed him');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498802','14988','0','6','0','100','0','0','0','0','0','1498802','0','0','Ohgan - dead: done (5), Mandokir enraged by his own C++');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498803','14988','0','0','0','100','9','5000','5000','10000','15000','1498803','0','0','Ohgan - Sunder Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498804','14988','0','0','0','100','9','5000','9000','5000','9000','1498804','0','0','Ohgan - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498805','14988','309401','0','0','100','16393','1000','1000','10000','10000','1498805','0','0','Ohgan - Execute, his victim under 20 %');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1498806','14988','0','1','0','100','1','1000','1000','1000','1000','1498806','0','0','Ohgan - out of a fight, every second: Mandokir\'s victim, if he has one');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1500901','15009','0','11','0','100','1','0','0','0','0','1500901','0','0','Voodoo Spirit - unselectable');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1500902','15009','409020','0','0','100','1','500','500','500','500','1500902','0','0','Voodoo Spirit - at its victim: the victim takes it');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1504131','15041','0','0','0','100','1','3000','3000','3000','3000','1504131','0','0','Spawn of Mar\'li - every 3 s: Level Up, one level more');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508431','15084','0','11','0','100','1','0','0','0','0','1508431','0','0','Renataki - spawned: his sword, the red lightning');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508432','15084','0','2','0','100','1','29','0','500','500','1508432','0','0','Renataki - under 30 %: Enrage');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508433','15084','0','0','6','100','1','28000','32000','30000','42000','1508433','0','0','Renataki - the vanish, first at 28-32 s, then every 30-42 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508434','15084','0','0','6','100','9','9000','11000','9000','11000','1508434','0','0','Renataki - Gouge, the zone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508435','15084','0','0','6','100','1','15000','25000','7000','20000','1508435','0','0','Renataki - the victim\'s threat down 50 %, a random other attacker next');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508436','15084','0','0','6','100','1','4000','8000','7000','12000','1508436','0','0','Renataki - Thousand Blades');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508437','15084','0','0','6','33','1','1500','1500','1500','1500','1508437','0','0','Renataki - Thrash on a third of his swings (his attack time is 1500)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508438','15084','0','6','0','100','0','0','0','0','0','1508438','0','0','Renataki - dead: in sight, selectable');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1508439','15084','0','21','0','100','0','0','0','0','0','1508439','0','0','Renataki - home: his sword, the red lightning');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1510131','15101','0','11','0','100','1','0','0','0','0','1510131','0','0','Zulian Prowler - spawned: Sneak');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1510132','15101','0','0','0','100','1','2000','2000','2000','2000','1510132','0','0','Zulian Prowler - every 2 s: on the marked player, Sneak');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1510133','15101','0','0','0','100','1','5000','9000','5000','9000','1510133','0','0','Zulian Prowler - Thrash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1510134','15101','309622','0','0','100','1','2000','2000','2000','2000','1510134','0','0','Zulian Prowler - Arlokk not within 300 yd: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1510135','15101','0','6','0','100','0','0','0','0','0','1510135','0','0','Zulian Prowler - dead: one panther less (slot 13)');
UPDATE `creature_ai_events` SET `condition_id`='309662' WHERE `id`='1511202';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511231','15112','309666','0','0','100','1','500','500','500','500','1511231','0','0','Brain Wash Totem - in Zul\'Gurub, every 2 s: Brain Wash on a free player');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511232','15112','309666','1','0','100','1','2000','2000','2000','2000','1511232','0','0','Brain Wash Totem - in Zul\'Gurub and out of a fight: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511401','15114','309011','11','0','100','1','0','0','0','0','1511401','0','0','Gahz\'ranka - spawned without his lure: gone for three days');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511402','15114','309010','11','0','100','1','0','0','0','0','1511402','0','0','Gahz\'ranka - lured: to the shore');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511403','15114','0','29','0','100','1','9','0','0','0','1511403','0','0','Gahz\'ranka - at the shore: up to his place');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511404','15114','0','4','0','100','0','0','0','0','0','1511404','0','0','Gahz\'ranka - aggro: in progress (12)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511405','15114','0','7','0','100','0','0','0','0','0','1511405','0','0','Gahz\'ranka - evading: not started (12)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511406','15114','0','6','0','100','0','0','0','0','0','1511406','0','0','Gahz\'ranka - dead: done (12)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511411','15114','0','0','0','100','9','8000','8000','8000','20000','1511411','0','0','Gahz\'ranka - Frost Breath');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511412','15114','0','0','0','100','9','25000','25000','16000','24000','1511412','0','0','Gahz\'ranka - Massive Geyser at a random attacker, threat wiped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511413','15114','0','0','0','100','9','17000','17000','12000','20000','1511413','0','0','Gahz\'ranka - Slam');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1511731','15117','0','29','0','100','1','9','1','0','0','1511731','0','0','Chained Spirit - at the dead player: Revive, then gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1516331','15163','0','6','0','100','0','0','0','0','0','1516331','0','0','Nightmare Illusion - dead: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('3099001','987800','0','1','2','100','1','0','0','1000','1000','3099001','0','0','Madness Trigger - its first 4 s: twelve strikes a second (phase 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('3099002','987800','0','1','0','100','0','3500','3500','0','0','3099002','0','0','Madness Trigger - 3.5 s on: four a second from then (phase 1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('3099003','987800','0','1','1','100','1','500','500','1000','1000','3099003','0','0','Madness Trigger - four strikes a second (phase 1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('3099004','987800','0','1','0','100','0','24500','24500','0','0','3099004','0','0','Madness Trigger - 24.5 s on: gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134731';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134731','0','0','39','3091080','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - the fake death');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134732';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134732','0','0','37','8','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - in progress (8 = 1)'),
('1134732','0','1','39','3091085','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - the others on the same player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134733';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134733','0','0','15','25020','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - Lightning Shield');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134734';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134734','0','0','15','24185','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - Bloodlust');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134735';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134735','0','2','32','533199','0','1','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - no Greater Heal started (he is not casting): the try fails and the heal is due again'),
('1134735','0','0','15','24208','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','70043','Zealot Lor\'Khan - Greater Heal on himself'),
('1134735','0','1','15','24208','0','0','0','100','7','17','16','0','0','0','0','0','0','0','0','309771','Zealot Lor\'Khan - Greater Heal on the friend missing most health');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134736';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134736','0','0','15','22691','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - Disarm');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134737';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134737','0','0','37','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469000','Zealot Lor\'Khan - not started (8 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134738';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134738','0','0','37','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469000','Zealot Lor\'Khan - not started (8 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134831';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134831','0','0','39','3091080','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Zealot Zath - the fake death');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134832';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134832','0','0','37','7','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zealot Zath - in progress (7 = 1)'),
('1134832','0','1','39','3091085','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Zealot Zath - the others on the same player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134833';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134833','0','0','15','18765','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Zath - Sweeping Strikes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134834';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134834','0','0','15','15667','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Zath - Sinister Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134835';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134835','0','0','15','24698','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Zath - Gouge, his threat on the victim cut'),
('1134835','0','1','29','1','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Zealot Zath - the victim\'s threat cut');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134836';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134836','0','0','15','15614','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Zath - Kick');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134837';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134837','0','0','15','21060','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Zealot Zath - Blind');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134838';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134838','0','0','37','7','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','230052','Zealot Zath - not started (7 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1134839';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1134839','0','0','37','7','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','230052','Zealot Zath - not started (7 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1135201';
DELETE FROM `creature_ai_scripts` WHERE `id`='1135204';
DELETE FROM `creature_ai_scripts` WHERE `id`='1135211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1135211','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Berserker - the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1135212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1135212','0','0','15','11130','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gurubashi Berserker - Knock Away, threat wiped'),
('1135212','0','1','29','8','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Gurubashi Berserker - threat wiped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1135213';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1135213','0','0','15','15588','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gurubashi Berserker - Thunderclap');
DELETE FROM `creature_ai_scripts` WHERE `id`='1135214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1135214','0','0','15','16508','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gurubashi Berserker - Intimidating Roar, threat wiped'),
('1135214','0','1','29','8','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Gurubashi Berserker - threat wiped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1135215';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1135215','0','0','15','8269','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Gurubashi Berserker - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138001','0','0','0','1','0','0','0','0','0','0','0','10449','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - his aggro yell'),
('1138001','0','1','37','11','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - in progress (11 = 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138002','0','0','15','24306','0','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - Delusions of Jin\'do at a random player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138003','0','0','15','24308','0','0','0','2','0','4','24','0','0','0','0','0','0','0','0','309320','Jin\'do the Hexxer - Shade of Jin\'do');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138004';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138004','0','0','68','3090007','3','0','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - the players within 100 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138005';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138005','0','0','68','3090008','2','14986','150','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - his Shades gone'),
('1138005','0','1','37','11','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - not started (11 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138006';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138006','0','0','68','3090008','2','14986','150','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - his Shades gone'),
('1138006','0','1','37','11','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - done (11 = 3)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138031';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138031','0','0','39','3091094','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - the totem');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138032';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138032','0','0','15','24309','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - Powerful Healing Ward');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138033';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138033','0','0','15','17172','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - Hex');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138034';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138034','0','0','98','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - the hexed player\'s threat put aside (slot 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138035';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138035','0','0','15','24466','0','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - Banish at a random player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138036';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138036','0','0','68','3091090','2','15112','200','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - every totem within 200 yd gone'),
('1138036','0','1','68','3091090','2','14987','200','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - every ward within 200 yd gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138037';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138037','0','0','68','3091090','2','15112','200','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - every totem within 200 yd gone'),
('1138037','0','1','68','3091090','2','14987','200','0','0','0','0','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - every ward within 200 yd gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138201','0','0','39','3090009','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','309414','Bloodlord Mandokir - the Speaker dead: unlocked'),
('1138201','0','1','39','3090010','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','309415','Bloodlord Mandokir - the Speaker alive: locked');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138202','0','0','15','23243','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the mount');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138203';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138203','0','0','15','23243','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the mount');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138204';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138204','0','0','0','1','0','0','0','0','0','0','0','309303','0','0','0','0','0','0','0','0','Bloodlord Mandokir - his aggro yell'),
('1138204','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the zone'),
('1138204','0','2','14','23243','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','309411','Bloodlord Mandokir - dismounted'),
('1138204','0','3','10','14988','35000','0','0','0','0','0','4','262144','0','1','4','0','0','0','0','309411','Bloodlord Mandokir - Ohgan, at his feet, set on his victim');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138205';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138205','0','0','68','3090011','2','14988','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Ohgan within 100 yd gone'),
('1138205','0','1','37','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Ohgan not started (5 = 0)'),
('1138205','0','2','2','34','63','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - level 63 again (the C++ Reset: SetLevel(63))');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138206';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138206','0','0','15','24318','16384','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Enrage (a refused cast fails the try, no emote)'),
('1138206','0','1','0','2','0','0','0','0','0','0','0','309304','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the emote at Ohgan\'s death');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138207';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138207','0','0','39','3090012','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Level Up');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138208';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138208','0','0','39','3090012','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Level Up');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138209';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138209','0','0','0','0','0','11380','0','0','0','0','0','309306','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - "GRATS!", a zone yell as Jin\'do');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138210';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138210','0','0','0','0','0','11380','0','0','0','0','0','309306','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - "GRATS!", a zone yell as Jin\'do');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138211','0','0','114','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - his casts are free (object data 1 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138231';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138231','0','0','39','3091100','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the spirits');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138232';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138232','0','0','68','3091096','2','15117','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - every Chained Spirit within 300 yd gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138233';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138233','0','0','39','3091102','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the Watch');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138234';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138234','0','0','39','3091103','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the sample');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138235';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138235','0','0','39','3091105','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - charge and fear');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138236';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138236','0','0','15','13736','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Whirlwind'),
('1138236','0','1','114','1','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Whirlwind: his other casts held (object data 1 = 1)'),
('1138236','0','2','115','1138211','3000','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Whirlwind: held for 3 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138237';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138237','0','0','15','16856','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Mortal Strike'),
('1138237','0','1','114','1','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Mortal Strike: his other casts held (object data 1 = 1)'),
('1138237','0','2','115','1138211','500','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Mortal Strike: held for 0.5 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138238';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138238','0','0','26','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - on the player in sight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138239';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138239','0','0','39','3091106','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the spirit');
DELETE FROM `creature_ai_scripts` WHERE `id`='1138240';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1138240','0','0','68','3091096','2','15117','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - every Chained Spirit within 300 yd gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1183101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1183101','0','1','15','24053','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Hakkari Witch Doctor - Malefice at a player out of melee'),
('1183101','0','0','107','0','0','0','0','16386','20','7','24','0','0','0','0','0','0','0','0','309693','Hakkari Witch Doctor - Malefice at a player out of melee: the target picked (nobody: the event is retried)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1183102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1183102','0','1','15','17289','2','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Hakkari Witch Doctor - Shadow Shock at a player out of melee'),
('1183102','0','0','107','0','0','0','0','16386','20','7','24','0','0','0','0','0','0','0','0','309693','Hakkari Witch Doctor - Shadow Shock at a player out of melee: the target picked (nobody: the event is retried)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1183103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1183103','0','0','10','15010','25000','0','0','16386','20','7','24','262144','0','0','1','0','0','0','0','309693','Hakkari Witch Doctor - a toad (1 of 4)'),
('1183103','0','1','10','15010','25000','0','0','16386','20','7','16','262144','0','0','1','0','0','0','0','309693','Hakkari Witch Doctor - a toad (2 of 4)'),
('1183103','0','2','10','15010','25000','0','0','16386','20','7','16','262144','0','0','1','0','0','0','0','309693','Hakkari Witch Doctor - a toad (3 of 4)'),
('1183103','0','3','10','15010','25000','0','0','16386','20','7','16','262144','0','0','1','0','0','0','0','309693','Hakkari Witch Doctor - a toad (4 of 4)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1183104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1183104','0','0','15','24065','2','0','0','15010','40','10','22','0','0','0','0','0','0','0','0','0','Jungle Toad - freed'),
('1183104','0','1','18','100','0','0','0','15010','40','10','18','0','0','0','0','0','0','0','0','0','Jungle Toad - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1183105';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1183105','0','0','10','15009','25000','0','0','0','0','0','0','262144','0','0','1','0','0','0','0','0','Hakkari Witch Doctor - a voodoo spirit');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450701','0','0','37','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venoxis - in progress');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450702','0','0','68','3090001','2','11373','150','0','0','0','0','0','0','0','0','0','0','0','0','0','Venoxis - his cobras gone'),
('1450702','0','1','68','3090001','2','14884','150','0','0','0','0','0','0','0','0','0','0','0','0','0','Venoxis - his parasitic serpents gone'),
('1450702','0','2','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - phase 0 again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450703','0','0','71','0','0','0','0','49195','0','11','2','0','0','0','0','0','0','0','0','0','Razzashi Cobra 49195 - back'),
('1450703','0','1','71','0','0','0','0','49196','0','11','2','0','0','0','0','0','0','0','0','0','Razzashi Cobra 49196 - back'),
('1450703','0','2','71','0','0','0','0','49197','0','11','2','0','0','0','0','0','0','0','0','0','Razzashi Cobra 49197 - back'),
('1450703','0','3','71','0','0','0','0','49198','0','11','2','0','0','0','0','0','0','0','0','0','Razzashi Cobra 49198 - back'),
('1450703','0','4','37','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venoxis - not started'),
('1450703','0','5','2','4','1068708659','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - his own size - scale 1.4');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450704','0','0','0','1','0','0','0','0','0','0','0','309101','0','0','0','0','0','0','0','0','High Priest Venoxis - his death line'),
('1450704','0','1','15','23861','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Poison Cloud'),
('1450704','0','2','37','3','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Venoxis - done'),
('1450704','0','3','15','24693','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Hakkar\'s power taken'),
('1450704','0','4','2','4','1068708659','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - his own size - scale 1.4');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450705';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450705','0','0','0','1','0','0','0','0','0','0','0','309102','0','0','0','0','0','0','0','0','High Priest Venoxis - "Let the coils of hate unfurl!"'),
('1450705','0','1','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - stops casting'),
('1450705','0','2','15','23849','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Venoxis Transform'),
('1450705','0','3','29','8','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','High Priest Venoxis - threat wiped'),
('1450705','0','4','2','4','1077097267','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - the snake, twice his own size - scale 2.8'),
('1450705','0','5','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - the snake');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450706';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450706','0','0','15','8269','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Frenzy');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450707';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450707','0','0','39','3090006','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','A priest dead - Hakkar\'s power recounted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450711','0','0','15','23858','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Holy Nova');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450712','0','0','15','23859','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Dispel Magic');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450713','0','0','15','23860','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Holy Fire');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450714','0','0','15','23895','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Renew');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450715','0','0','15','23979','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Holy Wrath');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450721';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450721','0','0','15','23861','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Poison Cloud');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450722';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450722','0','0','15','3391','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450723';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450723','0','0','15','23862','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Venom Spit at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450724';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450724','0','0','107','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - a random attacker remembered'),
('1450724','0','1','15','23865','0','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','High Priest Venoxis - Parasitic Serpent'),
('1450724','0','2','10','14884','25000','0','0','0','0','0','0','262144','0','131','1','0','0','0','0','0','High Priest Venoxis - a parasitic serpent, set on the same attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1450731';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1450731','0','0','33','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Venoxis - evades');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451001','0','0','37','4','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - done (4 = 3)'),
('1451001','0','1','15','24693','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Hakkar Power Down'),
('1451001','0','2','39','3090006','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','A priest dead - Hakkar\'s power recounted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451031';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451031','0','0','39','3091003','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Mar\'li - her trash pulled');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451032';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451032','0','0','39','3091060','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - reset');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451033';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451033','0','0','0','1','0','0','0','0','0','0','0','309403','0','0','0','0','0','0','0','0','High Priestess Mar\'li - her aggro yell'),
('1451033','0','1','37','4','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - in progress (4 = 1)'),
('1451033','0','2','39','3091062','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - the first four eggs');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451034';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451034','0','0','0','1','0','0','0','0','0','0','0','309406','0','0','0','0','0','0','0','0','High Priestess Mar\'li - her death yell');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451035';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451035','0','0','29','0','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','High Priestess Mar\'li - the webbed player\'s threat gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451036';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451036','0','0','15','24099','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Poison Volley');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451037';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451037','0','0','15','24300','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Drain Life');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451038';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451038','0','0','15','24109','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Aggrandir, if she has none');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451039';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451039','0','0','39','3091071','3091072','3091073','3091074','0','0','0','4','25','25','25','25','0','0','0','0','0','High Priestess Mar\'li - 1, 2, 3 or 4 eggs');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451040';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451040','0','0','39','3091066','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - webs');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451041';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451041','0','0','15','24111','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Corrosive Poison');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451042';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451042','0','0','39','3091064','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - spider');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451043';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451043','0','0','39','3091065','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - troll');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451044';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451044','0','0','15','3391','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priestess Mar\'li - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451045';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451045','0','0','39','3091060','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Mar\'li - reset');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451501','0','0','0','1','0','0','0','0','0','0','0','309301','0','0','0','0','0','0','0','0','High Priestess Arlokk - her aggro yell'),
('1451501','0','1','12','28665','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - the forcefield up'),
('1451501','0','2','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451502','0','0','37','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','349003','High Priestess Arlokk - not started (1 = 0)'),
('1451502','0','1','87','0','0','0','0','28665','0','14','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - the forcefield down'),
('1451502','0','2','9','28667','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - the Gong of Bethekk back'),
('1451502','0','3','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451503','0','0','0','1','0','0','0','0','0','0','0','309302','0','0','0','0','0','0','0','0','High Priestess Arlokk - her death yell'),
('1451503','0','1','37','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - done (1 = 3)'),
('1451503','0','2','87','0','0','0','0','28665','0','14','0','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - the forcefield down'),
('1451503','0','3','15','24693','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Hakkar Power Down'),
('1451503','0','4','39','3090006','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','A priest dead - Hakkar\'s power recounted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451531';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451531','0','0','39','3091010','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - reset');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451532';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451532','0','0','39','3091010','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - reset');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451533';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451533','0','0','15','24212','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Shadow Word: Pain');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451534';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451534','0','0','15','15582','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Backstab');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451535';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451535','0','0','39','3091011','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - the mark');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451536';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451536','0','0','39','3091013','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - vanishes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451537';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451537','0','0','39','3091020','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - the panthers');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451538';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451538','0','0','15','3391','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451539';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451539','0','0','15','24213','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Ravage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451540';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451540','0','0','15','12540','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Gouge, its victim\'s threat down 80 %'),
('1451540','0','1','29','1','0','0','0','0','0','0','0','0','0','0','0','-80','0','0','0','0','High Priestess Arlokk - the victim\'s threat down 80 %');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451541';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451541','0','0','15','15589','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Whirlwind');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451542';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451542','0','0','39','3091022','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - undone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451543';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451543','0','0','39','3091018','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priestess Arlokk - the panther');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451701','0','0','15','13540','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Green Channeling'),
('1451701','0','1','2','4','1069547520','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - scale 1.5'),
('1451701','0','2','37','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451702','0','1','2','4','1069547520','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - scale 1.5'),
('1451702','0','2','37','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - failed'),
('1451702','0','3','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - phase 0 again'),
('1451702','0','4','6','309','0','0','0','0','0','0','0','0','0','0','0','-12289.7001953125','-1382.1800537109375','144.64300537109375','2.3160400390625','0','High Priestess Jeklik - home at once');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451703','0','0','15','13540','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Green Channeling'),
('1451703','0','1','2','4','1065353216','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - scale 1.0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451704','0','0','95','1','262144','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - no pathfinding'),
('1451704','0','1','0','1','0','0','0','0','0','0','0','309201','0','0','0','0','0','0','0','0','High Priestess Jeklik - her aggro yell'),
('1451704','0','2','74','23966','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Bat Form'),
('1451704','0','3','77','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - flying'),
('1451704','0','4','2','4','1073741824','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - scale 2.0'),
('1451704','0','5','37','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - in progress'),
('1451704','0','6','102','1','1000','400','0','0','0','0','0','0','1','2000','1451711','0','0','0','0','0','High Priestess Jeklik - a 1 s gap between her spells');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451705';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451705','0','0','0','1','0','0','0','0','0','0','0','309202','0','0','0','0','0','0','0','0','High Priestess Jeklik - her death line'),
('1451705','0','1','37','2','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - done'),
('1451705','0','2','15','24693','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Hakkar Power Down');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451706';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451706','0','0','14','23966','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Bat Form off'),
('1451706','0','1','77','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - landed'),
('1451706','0','2','2','4','1069547520','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - scale 1.5'),
('1451706','0','3','29','8','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','High Priestess Jeklik - every threat wiped'),
('1451706','0','4','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451707';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451707','0','0','39','3090006','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','A priest dead - Hakkar\'s power recounted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451711','0','1','15','24408','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Charge at a player out of melee'),
('1451711','0','0','107','0','0','0','0','0','69','136','24','0','0','0','0','0','0','0','0','309692','High Priestess Jeklik - Charge at a player out of melee: the target picked (nobody: the event is retried)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451712','0','0','15','23918','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Sonic Burst');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451713','0','0','15','23919','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Swoop');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451714','0','0','15','12097','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Pierce Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451715','0','0','0','2','0','0','0','0','0','0','0','309203','0','0','0','0','0','0','0','0','High Priestess Jeklik - "calls her bats"'),
('1451715','0','1','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (1 of 6)'),
('1451715','0','2','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (2 of 6)'),
('1451715','0','3','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (3 of 6)'),
('1451715','0','4','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (4 of 6)'),
('1451715','0','5','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (5 of 6)'),
('1451715','0','6','10','11368','15000','0','0','0','0','0','0','0','0','4','64004','-12291.5','-1379.5','144.8303985595703','5.482999801635742','0','High Priestess Jeklik - a Bloodseeker Bat (6 of 6)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451721';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451721','0','0','15','23952','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Shadow Word: Pain at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451722';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451722','0','0','15','23954','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Great Heal, with its emote'),
('1451722','0','1','0','2','0','0','0','0','0','0','0','309204','0','0','0','0','0','0','0','0','High Priestess Jeklik - "begins to cast a Great Heal!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451723';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451723','0','0','15','23953','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Mind Flay at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451724';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451724','0','0','15','16098','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Curse of Blood at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451725';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451725','0','0','15','6605','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','High Priestess Jeklik - Screech');
DELETE FROM `creature_ai_scripts` WHERE `id`='1451726';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1451726','0','0','10','14965','1800000','0','0','0','0','4','8','65536','0','-1','4','0','0','15','0','0','High Priestess Jeklik - a Frenzied Bloodseeker Bat 15 yd over the attacker'),
('1451726','0','1','0','1','0','0','0','0','0','0','0','309205','0','0','0','0','0','0','0','0','High Priestess Jeklik - her bomb bat yell');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459901','0','0','37','6','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - done (6 = 3)'),
('1459901','0','1','15','24693','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Thekal - Hakkar Power Down'),
('1459901','0','2','39','3090006','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','A priest dead - Hakkar\'s power recounted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459931';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459931','0','0','39','3091080','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priest Thekal - the fake death'),
('1459931','0','1','68','3091116','5','0','0','0','0','0','0','309694','0','0','0','0','0','0','0','0','High Priest Thekal - the fake death: every player within 200 yd');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459932';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459932','0','0','39','3091081','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priest Thekal - the tiger, if none left');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459933';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459933','0','0','37','6','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - in progress (6 = 1)'),
('1459933','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the zone into the fight'),
('1459933','0','2','39','3091085','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','High Priest Thekal - the zealots on the same player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459934';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459934','0','0','0','1','0','0','0','0','0','0','0','309409','0','0','0','0','0','0','0','0','High Priest Thekal - "Shirvallah, fill me with your RAGE!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459935';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459935','0','0','37','6','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','229237','High Priest Thekal - not started (6 = 0)'),
('1459935','0','1','68','3091075','2','11347','100','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the zealots - Lor\'Khan within 100 yd'),
('1459935','0','2','68','3091075','2','11348','100','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the zealots - Zath within 100 yd'),
('1459935','0','3','27','14599','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','309767','High Priest Thekal - the phase-0 entry again'),
('1459935','0','4','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the troll (phase 0)'),
('1459935','0','5','2','4','1065353216','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - scale 1.0'),
('1459935','0','6','109','0','0','0','0','0','0','0','0','1','0','0','0','1','0','0','0','0','High Priest Thekal - his damage again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459936';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459936','0','0','0','1','0','0','0','0','0','0','0','309410','0','0','0','0','0','0','0','0','High Priest Thekal - "Hakkar binds me no more! Peace at last!"'),
('1459936','0','1','37','8','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zealot Lor\'Khan - done (8 = 3)'),
('1459936','0','2','37','7','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zealot Zath - done (7 = 3)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459937';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459937','0','0','15','22859','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - Mortal Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459938';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459938','0','1','15','22666','0','0','0','1','0','131','16','0','0','0','0','0','0','0','0','0','High Priest Thekal - Silence'),
('1459938','0','0','107','1','0','0','0','6','0','4','24','0','0','0','0','0','0','0','0','450028','High Priest Thekal - Silence: the target picked (nobody: the event is retried)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459939';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459939','0','0','39','3091086','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priest Thekal - the charge');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459940';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459940','0','0','15','24185','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Thekal - Frenzy');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459941';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459941','0','0','15','24189','2','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - Force Punch');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459942';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459942','0','0','15','8269','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Thekal - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459943';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459943','0','0','39','3091087','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','High Priest Thekal - the tigers');
DELETE FROM `creature_ai_scripts` WHERE `id`='1459944';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1459944','0','0','37','6','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','229237','High Priest Thekal - not started (6 = 0)'),
('1459944','0','1','68','3091075','2','11347','100','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the zealots - Lor\'Khan within 100 yd'),
('1459944','0','2','68','3091075','2','11348','100','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the zealots - Zath within 100 yd'),
('1459944','0','3','27','14599','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','309767','High Priest Thekal - the phase-0 entry again'),
('1459944','0','4','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - the troll (phase 0)'),
('1459944','0','5','2','4','1065353216','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','High Priest Thekal - scale 1.0'),
('1459944','0','6','109','0','0','0','0','0','0','0','0','1','0','0','0','1','0','0','0','0','High Priest Thekal - his damage again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1475001';
DELETE FROM `creature_ai_scripts` WHERE `id`='1475003';
DELETE FROM `creature_ai_scripts` WHERE `id`='1475005';
DELETE FROM `creature_ai_scripts` WHERE `id`='1475011';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1475011','0','0','15','23511','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - Demoralizing Shout');
DELETE FROM `creature_ai_scripts` WHERE `id`='1475012';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1475012','0','0','0','2','0','0','0','0','0','0','0','309103','309104','0','0','0','0','0','0','0','Gurubashi Bat Rider - one of two emotes'),
('1475012','0','1','15','24024','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - Unstable Concoction'),
('1475012','0','2','101','5','32','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - immune to fear (mechanic 5)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1475013';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1475013','0','0','15','5115','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - Battle Command');
DELETE FROM `creature_ai_scripts` WHERE `id`='1475014';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1475014','0','0','15','16128','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - Infected Bite');
DELETE FROM `creature_ai_scripts` WHERE `id`='1475015';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1475015','0','0','15','3391','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Gurubashi Bat Rider - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483401','0','0','39','3090005','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Hakkar - Hakkar\'s power counted');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483431';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483431','0','0','37','9','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Hakkar - not started (9 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483432';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483432','0','0','37','9','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Hakkar - in progress (9 = 1)'),
('1483432','0','1','0','1','0','0','0','0','0','0','0','309402','0','0','0','0','0','0','0','0','Hakkar - his aggro yell');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483433';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483433','0','0','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Hakkar - done (9 = 3)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483434';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483434','0','0','33','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Hakkar - evades');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483435';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483435','0','0','39','3091050','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Hakkar - Cause Insanity');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483436';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483436','0','0','15','24324','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Hakkar - Blood Siphon');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483437';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483437','0','0','15','24328','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Hakkar - Corrupted Blood on a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483438';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483438','0','0','15','27680','32','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Hakkar - Berserk, after 10 minutes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483439';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483439','0','0','15','24687','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Hakkar - Aspect of Jeklik');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483440';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483440','0','0','15','24688','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Hakkar - Aspect of Venoxis');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483441';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483441','0','0','15','24686','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Hakkar - Aspect of Mar\'li');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483442';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483442','0','0','15','24689','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Hakkar - Aspect of Thekal');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483443';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483443','0','0','15','24690','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Hakkar - Aspect of Arlokk');
DELETE FROM `creature_ai_scripts` WHERE `id`='1483444';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1483444','0','0','37','9','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Hakkar - not started (9 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1496501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1496501','0','0','4','46','33554432','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - not selectable'),
('1496501','0','1','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - no chase'),
('1496501','0','2','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - no melee'),
('1496501','0','3','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - the zone into its sight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1496502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1496502','0','0','15','23970','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - Throw Liquid Fire at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1496503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1496503','0','0','76','177764','15','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - Inferno at the hit');
DELETE FROM `creature_ai_scripts` WHERE `id`='1496504';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1496504','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1496505';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1496505','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Frenzied Bloodseeker Bat - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498601','0','0','74','24307','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Shade of Jin\'do - Invisible');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498602','0','0','74','24307','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Shade of Jin\'do - Invisible');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498603','0','0','74','24307','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Shade of Jin\'do - Invisible (kept)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498604','0','0','29','1','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Shade of Jin\'do - the hexed victim\'s threat wiped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498605';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498605','0','0','15','24458','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Shade of Jin\'do - Shadow Shock');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498801','0','0','68','3090002','2','11382','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Ohgan - Bloodlord Mandokir within 100 yd told');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498802','0','0','37','5','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ohgan - done (5 = 3)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498803','0','0','15','24317','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ohgan - Sunder Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498804','0','0','15','3391','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Ohgan - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498805';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498805','0','0','15','7160','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ohgan - Execute');
DELETE FROM `creature_ai_scripts` WHERE `id`='1498806';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1498806','0','0','68','3090004','2','11382','100','0','0','0','4','0','0','0','0','0','0','0','0','0','Ohgan - Bloodlord Mandokir within 100 yd asked');
DELETE FROM `creature_ai_scripts` WHERE `id`='1500901';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1500901','0','0','4','46','33554434','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Voodoo Spirit - unselectable');
DELETE FROM `creature_ai_scripts` WHERE `id`='1500902';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1500902','0','0','15','24050','2','0','0','0','0','1','6','0','0','0','0','0','0','0','0','0','Voodoo Spirit - its victim takes it'),
('1500902','0','1','18','100','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Voodoo Spirit - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1504131';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1504131','0','0','39','3091070','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Spawn of Mar\'li - Level Up');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508431';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508431','0','0','2','37','31818','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - his sword (display 31818)'),
('1508431','0','1','2','40','218171138','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - the sword: weapon, sword, material 1, one hand'),
('1508431','0','2','2','41','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - the sword: 41 = 3'),
('1508431','0','3','15','24240','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Renataki - the red lightning');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508432';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508432','0','0','15','8269','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Renataki - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508433';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508433','0','0','39','3091040','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Renataki - vanishes');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508434';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508434','0','0','15','24698','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Renataki - Gouge, the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508435';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508435','0','0','29','1','0','0','0','0','0','0','0','0','0','0','0','-50','0','0','0','0','Renataki - the victim\'s threat down 50 %'),
('1508435','0','1','26','0','0','0','0','0','0','5','16','0','0','0','0','0','0','0','0','0','Renataki - on another attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508436';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508436','0','0','15','24649','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Renataki - Thousand Blades');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508437';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508437','0','0','15','3391','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Renataki - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508438';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508438','0','0','103','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - in sight'),
('1508438','0','1','4','46','33554434','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - selectable');
DELETE FROM `creature_ai_scripts` WHERE `id`='1508439';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1508439','0','0','2','37','31818','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - his sword (display 31818)'),
('1508439','0','1','2','40','218171138','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - the sword: weapon, sword, material 1, one hand'),
('1508439','0','2','2','41','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Renataki - the sword: 41 = 3'),
('1508439','0','3','15','24240','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Renataki - the red lightning');
DELETE FROM `creature_ai_scripts` WHERE `id`='1510131';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1510131','0','0','15','22766','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Zulian Prowler - Sneak');
DELETE FROM `creature_ai_scripts` WHERE `id`='1510132';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1510132','0','0','39','3091030','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Zulian Prowler - the marked player');
DELETE FROM `creature_ai_scripts` WHERE `id`='1510133';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1510133','0','0','15','3391','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Zulian Prowler - Thrash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1510134';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1510134','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zulian Prowler - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1510135';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1510135','0','0','37','13','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Zulian Prowler - one panther less (13 -= 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511231';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511231','0','0','39','3091092','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Brain Wash Totem - the brainwash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511232';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511232','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Brain Wash Totem - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511401','0','0','18','0','259200','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gahz\'ranka - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511402','0','1','34','0','0','0','0','0','0','0','0','0','0','0','0','-11688.9501953125','-1777.2099609375','12.593000411987305','5.809999942779541','0','Gahz\'ranka - home on the shore'),
('1511402','0','0','3','0','0','0','2','0','0','0','0','0','0','0','0','-11709.34765625','-1749.9649658203125','8.732999801635742','0','0','Gahz\'ranka - to the shore (point 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511403';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511403','0','0','3','0','0','0','2','0','0','0','0','1','0','0','0','-11688.9501953125','-1777.2099609375','12.593000411987305','0','0','Gahz\'ranka - his place (point 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511404';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511404','0','0','37','12','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gahz\'ranka - in progress');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511405';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511405','0','0','37','12','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gahz\'ranka - not started');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511406';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511406','0','0','37','12','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gahz\'ranka - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511411';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511411','0','0','15','16099','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gahz\'ranka - Frost Breath');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511412';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511412','0','0','15','22421','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Gahz\'ranka - Massive Geyser at a random attacker, threat wiped'),
('1511412','0','1','29','8','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Gahz\'ranka - threat wiped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511413';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511413','0','0','15','24326','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Gahz\'ranka - Slam');
DELETE FROM `creature_ai_scripts` WHERE `id`='1511731';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1511731','0','0','39','3091107','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Chained Spirit - the revive');
DELETE FROM `creature_ai_scripts` WHERE `id`='1516331';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1516331','0','0','18','3000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nightmare Illusion - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='3099001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3099001','0','0','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','1','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','2','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','3','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','4','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','5','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','6','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','7','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','8','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','9','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','10','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099001','0','11','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck');
DELETE FROM `creature_ai_scripts` WHERE `id`='3099002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3099002','0','0','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Madness Trigger - phase 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='3099003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3099003','0','0','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099003','0','1','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099003','0','2','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck'),
('3099003','0','3','13','0','0','0','0','180252','100','29','0','0','0','0','0','0','0','0','0','0','Madness Trigger - a Troll Hero Lightning struck');
DELETE FROM `creature_ai_scripts` WHERE `id`='3099004';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3099004','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Madness Trigger - gone');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11347' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11348' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='11352' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11380' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11382' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11831' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14507' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14510' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14515' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14517' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14599' AND `patch`='0';
UPDATE `creature_template` SET `spell_list_id`='0' WHERE `entry`='14750' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14834' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14965' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14986' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14988' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15009' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15041' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15084' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15101' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15112' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15114' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='15117' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='987800' AND `patch`='0';
DELETE FROM `event_scripts` WHERE `id`='9066';
REPLACE INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('9066','10','0','10','14515','900000','0','0','0','0','0','0','0','0','-1','1','-11540.7001953125','-1627.7099609375','41.27000045776367','0.10000000149011612','0',''),
('9066','0','0','32','10309004','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Gong of Bethekk - Arlokk up or done: no more'),
('9066','0','1','37','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','230000','Gong of Bethekk - Arlokk called (1 = 1)');
DELETE FROM `event_scripts` WHERE `id`='9104';
REPLACE INTO `event_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('9104','0','0','32','10309041','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mudskunk Lure - the C++ owns the map, or the lure is spent: no more'),
('9104','0','1','15','12816','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Mudskunk Lure - the camera shake'),
('9104','0','2','37','12','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Mudskunk Lure - Gahz\'ranka in progress (12 = 1)'),
('9104','0','3','71','0','0','0','0','2530122','0','11','2','0','0','0','0','0','0','0','0','0','Mudskunk Lure - Gahz\'ranka raised');
DELETE FROM `gameobject_scripts` WHERE `id`='28673';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28673','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28675';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28675','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28677';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28677','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28679';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28679','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28681';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28681','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28684';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28684','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28686';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28686','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28688';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28688','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28690';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28690','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28692';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28692','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28731';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28731','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28733';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28733','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28735';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28735','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28737';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28737','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28739';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28739','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28741';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28741','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
DELETE FROM `gameobject_scripts` WHERE `id`='28743';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('28743','0','0','39','3091110','0','0','0','0','0','0','16','66','0','0','0','0','0','0','0','309963','Jinxed Hoodoo Pile - used: two times in three a Gurubashi');
UPDATE `gameobject_template` SET `data3`='309501' WHERE `entry`='180358' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309502' WHERE `entry`='180364' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309503' WHERE `entry`='180365' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309504' WHERE `entry`='180393' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309501' WHERE `entry`='987654' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309502' WHERE `entry`='987655' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309503' WHERE `entry`='987656' AND `patch`='0';
UPDATE `gameobject_template` SET `data3`='309504' WHERE `entry`='987657' AND `patch`='0';
DELETE FROM `generic_scripts` WHERE `id`='3091001';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091001','0','3','53','32','0','0','1','0','0','0','16','0','0','0','0','0','0','0','0','0','Edge of Madness - the fourth event is off'),
('3091001','0','2','53','31','0','0','1','0','0','0','16','0','0','0','0','0','0','0','0','0','Edge of Madness - the third event is off'),
('3091001','0','1','53','30','0','0','1','0','0','0','16','0','0','0','0','0','0','0','0','0','Edge of Madness - the second event is off'),
('3091001','0','0','53','29','1','1','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Edge of Madness - the first boss\'s event started');
DELETE FROM `generic_scripts` WHERE `id`='3091011';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091011','0','4','115','1451535','15000','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - marked: next Mark in 15 s'),
('3091011','0','1','107','0','0','0','0','2','0','4','24','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - a random player remembered'),
('3091011','0','0','68','3091012','3','0','200','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - every player within 200 yd unmarked'),
('3091011','0','2','15','24210','0','0','0','0','0','131','24','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Mark of Arlokk'),
('3091011','0','3','0','1','0','0','0','0','0','131','16','309401','0','0','0','0','0','0','0','0','High Priestess Arlokk - "Feast on $n, my pretties!"');
DELETE FROM `generic_scripts` WHERE `id`='3091013';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091013','0','2','103','0','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - out of sight'),
('3091013','0','5','44','1','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - vanished (phase 1)'),
('3091013','0','4','29','8','0','0','0','0','0','0','16','0','0','0','0','-100','0','0','0','0','High Priestess Arlokk - every threat wiped'),
('3091013','0','0','14','24190','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Panther Form off'),
('3091013','0','1','5','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - stops casting'),
('3091013','0','3','4','46','33554434','1','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - unselectable');
DELETE FROM `generic_scripts` WHERE `id`='3091019';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091019','0','2','44','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - phase 0'),
('3091019','0','0','14','24190','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priestess Arlokk - Panther Form off');
DELETE FROM `generic_scripts` WHERE `id`='3091050';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091050','0','2','115','1483435','20000','0','25000','0','0','0','16','0','0','0','0','0','0','0','0','0','Hakkar - Cause Insanity cast: next in 20-25 s'),
('3091050','0','1','15','24327','0','0','0','0','0','1','24','0','0','0','0','0','0','0','0','0','Hakkar - Cause Insanity'),
('3091050','0','0','98','0','1','0','0','0','0','1','16','0','0','0','0','0','0','0','0','0','Hakkar - his victim\'s threat put aside (slot 1)');
DELETE FROM `generic_scripts` WHERE `id`='3091086';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091086','0','3','115','1459939','15000','0','22000','0','0','131','16','0','0','0','0','0','0','0','0','309766','High Priest Thekal - charged: next charge in 15-22 s'),
('3091086','0','4','107','0','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','High Priest Thekal - the charged player forgotten'),
('3091086','0','0','107','0','0','0','0','35','1028','136','16','0','0','0','0','0','0','0','0','10309652','High Priest Thekal - the farthest moving threat-list player 5-35 yd off remembered'),
('3091086','0','1','29','8','0','0','0','0','0','131','16','0','0','0','0','-100','0','0','0','309766','High Priest Thekal - every threat wiped'),
('3091086','0','2','15','24408','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','309766','High Priest Thekal - Charge');
DELETE FROM `generic_scripts` WHERE `id`='3091094';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091094','0','2','115','1138031','10000','0','30000','0','0','0','16','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - totem cast: next in 10-30 s'),
('3091094','0','1','15','24262','0','0','0','0','0','0','28','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - Summon Brain Wash Totem'),
('3091094','0','0','107','0','0','0','0','0','0','2','24','0','0','0','0','0','0','0','0','0','Jin\'do the Hexxer - a second unit on his list: the totem is worth calling');
DELETE FROM `generic_scripts` WHERE `id`='3091100';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091100','0','19','114','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - not watching at the pull (object data 0 = 0)'),
('3091100','0','18','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12266.099609375','-1940.719970703125','132.6060028076172','0.7091000080108643','0','Bloodlord Mandokir - Chained Spirit 19 of 19'),
('3091100','0','17','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12279','-1931.9200439453125','136.1300048828125','0.041510000824928284','0','Bloodlord Mandokir - Chained Spirit 18 of 19'),
('3091100','0','16','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12170.7001953125','-1894.8499755859375','133.8520050048828','3.516900062561035','0','Bloodlord Mandokir - Chained Spirit 17 of 19'),
('3091100','0','15','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12246.2998046875','-1890.0899658203125','135.47500610351562','4.734270095825195','0','Bloodlord Mandokir - Chained Spirit 16 of 19'),
('3091100','0','14','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12186','-1890.1199951171875','134.26100158691406','4.3651299476623535','0','Bloodlord Mandokir - Chained Spirit 15 of 19'),
('3091100','0','13','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12200.5','-1890.68994140625','135.77699279785156','4.844220161437988','0','Bloodlord Mandokir - Chained Spirit 14 of 19'),
('3091100','0','12','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12215.900390625','-1889.0899658203125','137.2729949951172','4.702849864959717','0','Bloodlord Mandokir - Chained Spirit 13 of 19'),
('3091100','0','11','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12229.900390625','-1891.3900146484375','134.70399475097656','4.400469779968262','0','Bloodlord Mandokir - Chained Spirit 12 of 19'),
('3091100','0','10','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12255.2998046875','-1893.530029296875','134.0260009765625','5.064129829406738','0','Bloodlord Mandokir - Chained Spirit 11 of 19'),
('3091100','0','9','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12267.2998046875','-1902.260009765625','131.3280029296875','5.327239990234375','0','Bloodlord Mandokir - Chained Spirit 10 of 19'),
('3091100','0','8','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12289','-1924','132.6199951171875','5.378290176391602','0','Bloodlord Mandokir - Chained Spirit 9 of 19'),
('3091100','0','7','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12264','-1953.0799560546875','134.07200622558594','0.6266300082206726','0','Bloodlord Mandokir - Chained Spirit 8 of 19'),
('3091100','0','6','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12250','-1964.780029296875','135.0659942626953','0.9290099740028381','0','Bloodlord Mandokir - Chained Spirit 7 of 19'),
('3091100','0','5','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12228.400390625','-1977.0999755859375','132.72799682617188','1.2549500465393066','0','Bloodlord Mandokir - Chained Spirit 6 of 19'),
('3091100','0','4','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12211.2998046875','-1978.489990234375','133.5800018310547','1.3570499420166016','0','Bloodlord Mandokir - Chained Spirit 5 of 19'),
('3091100','0','3','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12194','-1979.5400390625','132.19400024414062','1.4591599702835083','0','Bloodlord Mandokir - Chained Spirit 4 of 19'),
('3091100','0','2','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12172.2998046875','-1982.6300048828125','134.06100463867188','1.4866399765014648','0','Bloodlord Mandokir - Chained Spirit 3 of 19'),
('3091100','0','1','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12157.099609375','-1972.780029296875','133.94700622558594','2.6490299701690674','0','Bloodlord Mandokir - Chained Spirit 2 of 19'),
('3091100','0','0','10','15117','0','0','0','0','0','0','16','0','0','-1','5','-12150.900390625','-1956.239990234375','133.40699768066406','2.578350067138672','0','Bloodlord Mandokir - Chained Spirit 1 of 19');
DELETE FROM `generic_scripts` WHERE `id`='3091102';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091102','7','7','44','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the Watch over (phase 0)'),
('3091102','0','8','115','1138235','9000','0','0','0','0','0','16','0','0','0','4','0','0','0','0','0','Bloodlord Mandokir - the Charge not before 9 s from the Watch (raise)'),
('3091102','0','0','107','0','0','0','0','2','0','5','24','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - a random player (not the top) watched'),
('3091102','0','4','98','0','3','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the watched player\'s threat noted (slot 3)'),
('3091102','0','6','44','1','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the Watch (phase 1)'),
('3091102','0','5','37','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the watched player has not acted (14 = 0)'),
('3091102','0','3','15','24314','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Threatening Gaze'),
('3091102','0','2','0','4','0','0','0','0','0','131','16','309412','0','0','0','0','0','0','0','0','Bloodlord Mandokir - his whisper to the watched player'),
('3091102','0','1','0','1','0','0','0','0','0','131','16','309411','0','0','0','0','0','0','0','0','Bloodlord Mandokir - "$N! I\'m watching you!"');
DELETE FROM `generic_scripts` WHERE `id`='3091104' AND `command` IN (114,115);
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091104','0','5','114','1','1','0','0','0','0','0','17','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Decapitate: his other casts held (object data 1 = 1)'),
('3091104','0','6','115','1138211','1000','0','0','0','0','0','17','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Decapitate: held for 1 s');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES (309964,1038,4,2,12,0,0);
DELETE FROM `generic_scripts` WHERE `id`='3091105';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091105','0','0','107','1','0','0','0','40','1029','136','24','0','0','0','0','0','0','0','0','10309649','Bloodlord Mandokir - the farthest threat-list player 8-40 yd off remembered (nobody: the next try in 5-10 s)'),
('3091105','0','1','115','1138235','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - a refused Charge is tried again at once'),
('3091105','0','2','15','24408','0','0','0','1','0','131','24','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Charge'),
('3091105','0','3','115','1138235','30000','0','35000','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - charged: next Charge in 30-35 s'),
('3091105','0','4','114','1','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Charge: his other casts held (object data 1 = 1)'),
('3091105','0','5','115','1138211','1000','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - Charge: held for 1 s'),
('3091105','100','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','100','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','100','4','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 1 of 25)'),
('3091105','100','5','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','200','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','200','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','200','6','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 2 of 25)'),
('3091105','200','7','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','300','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','300','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','300','8','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 3 of 25)'),
('3091105','300','9','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','400','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','400','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','400','10','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 4 of 25)'),
('3091105','400','11','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','500','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','500','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','500','12','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 5 of 25)'),
('3091105','500','13','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','600','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','600','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','600','14','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 6 of 25)'),
('3091105','600','15','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','700','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','700','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','700','16','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 7 of 25)'),
('3091105','700','17','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','800','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','800','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','800','18','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 8 of 25)'),
('3091105','800','19','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','900','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','900','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','900','20','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 9 of 25)'),
('3091105','900','21','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1000','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1000','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1000','22','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 10 of 25)'),
('3091105','1000','23','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1100','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1100','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1100','24','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 11 of 25)'),
('3091105','1100','25','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1200','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1200','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1200','26','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 12 of 25)'),
('3091105','1200','27','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1300','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1300','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1300','28','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 13 of 25)'),
('3091105','1300','29','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1400','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1400','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1400','30','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 14 of 25)'),
('3091105','1400','31','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1500','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1500','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1500','32','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 15 of 25)'),
('3091105','1500','33','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1600','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1600','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1600','34','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 16 of 25)'),
('3091105','1600','35','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1700','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1700','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1700','36','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 17 of 25)'),
('3091105','1700','37','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1800','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1800','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1800','38','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 18 of 25)'),
('3091105','1800','39','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','1900','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','1900','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','1900','40','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 19 of 25)'),
('3091105','1900','41','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2000','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2000','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2000','42','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 20 of 25)'),
('3091105','2000','43','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2100','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2100','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2100','44','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 21 of 25)'),
('3091105','2100','45','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2200','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2200','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2200','46','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 22 of 25)'),
('3091105','2200','47','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2300','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2300','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2300','48','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 23 of 25)'),
('3091105','2300','49','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2400','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2400','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2400','50','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 24 of 25)'),
('3091105','2400','51','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2500','1','114','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: his other casts held (object data 1 = 1)'),
('3091105','2500','2','115','1138211','500','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout: held for 0.5 s'),
('3091105','2500','52','15','19134','0','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - Frightening Shout, if the charged player is within 4 yd (try 25 of 25)'),
('3091105','2500','53','107','1','1','0','0','1','0','131','528','0','0','0','0','0','0','0','0','309964','Bloodlord Mandokir - the charged player within 4 yd: no more tries'),
('3091105','2600','54','107','1','1','0','0','0','0','0','528','0','0','0','0','0','0','0','0','0','Bloodlord Mandokir - the charged player forgotten');
DELETE FROM `generic_scripts` WHERE `id`='3091110';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091110','0','2','114','0','1','0','0','0','0','0','18','0','0','0','0','0','0','0','0','0','Jinxed Hoodoo Pile - used: the pile is spent'),
('3091110','0','0','32','429055','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','the C++ owns the map: these rows sleep'),
('3091110','0','1','10','15047','20000','0','0','0','0','0','16','262144','3091111','-1','3','0','0','0','0','0','Jinxed Hoodoo Pile - a Gurubashi (15047) at the user for 20 s');
DELETE FROM `generic_scripts` WHERE `id`='3091116';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3091116','0','0','158','20000','1','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','High Priest Thekal - a player in combat stays in combat for 20 s');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309501','7643','309500','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309501','7669','309500','309350');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309502','7670','309500','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309502','7675','309500','10309351');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309503','7672','309500','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309503','7673','309500','10309353');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309504','7674','309500','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('309504','7682','309500','10309355');
DELETE FROM `gossip_scripts` WHERE `id`='309500';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('309500','0','0','15','24267','2','0','0','0','0','0','6','0','0','0','0','0','0','0','0','309357','Tablet of Madness - an alchemist of 300 learns Gurubashi Mojo Madness');
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (11352, 11380, 11382, 11831, 14507, 14510, 14515, 14517, 14750, 14834, 14965, 14986, 14988, 15009, 15084, 15101, 15112, 15114, 15117)
  AND `script_name` IN ('boss_arlokk', 'boss_gahzranka', 'boss_hakkar', 'boss_jeklik', 'boss_jindo', 'boss_mandokir', 'boss_marli', 'boss_renataki', 'boss_venoxis', 'mob_batrider', 'mob_brain_wash', 'mob_chained_spirit', 'mob_ohgan', 'mob_prowler', 'mob_shade_of_jindo', 'npc_esprit_vaudou', 'npc_guru_bat_rider', 'npc_gurubashi_berserker', 'npc_hakkari_doctor');
DELETE FROM `generic_scripts` WHERE `id` IN (3091014, 3091015, 3091016, 3091017);
