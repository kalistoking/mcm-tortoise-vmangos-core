-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('289101','Class...dismissed.','Class...dismissed.','1','0','0','0','0','0','0','0','0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043211','10432','289335','10','0','100','0','0','32','0','0','1043211','0','0','Vectus - a player within 32 yd: his path begins');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043212','10432','10289338','1','0','100','1','1000','1000','1000','1000','1043212','0','0','Vectus - Dawn\'s Gambit seen gone: the event begins');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043213','10432','10289338','0','0','100','1','1000','1000','1000','1000','1043213','0','0','Vectus - Dawn\'s Gambit seen gone: the event begins');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043214','10432','0','4','0','100','0','0','0','0','0','1043214','0','0','Vectus - aggro: every student on his victim');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043215','10432','0','0','0','100','1','2000','2000','30000','30000','1043215','0','0','Vectus - Flamestrike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1043216','10432','0','0','0','100','1','14000','14000','12000','12000','1043216','0','0','Vectus - Blast Wave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1047501','10475','0','8','0','100','1','18115','-1','0','0','1047501','0','0','Student - hit by the transformation: its slot set, 48949 respawned');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1047502','10475','0','4','0','100','0','0','0','0','0','1047502','0','0','Student - aggro: every student, Marduk and Vectus hostile');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1047503','10475','0','6','0','100','0','0','0','0','0','1047503','0','0','Student - dead while transformed: Vectus and Marduk out of their group if none lives, the corpse gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1047504','10475','0','11','0','100','1','0','0','0','0','1047504','0','0','Student - transformed again on spawn');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1047505','10475','0','7','0','100','0','0','0','0','0','1047505','0','0','Student - transformed again at home');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048001','10480','0','4','0','100','0','0','0','0','0','1048001','0','0','Unstable Corpse - aggro: its disease');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048002','10480','0','6','0','100','0','0','0','0','0','1048002','0','0','Unstable Corpse - dead: its burst');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048101','10481','0','11','0','100','1','0','0','0','0','1048101','0','0','Reanimated Corpse - cannot drop below 1 hp');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048102','10481','0','4','0','100','0','0','0','0','0','1048102','0','0','Reanimated Corpse - aggro: its disease');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048103','10481','0','2','0','100','0','1','0','0','0','1048103','0','0','Reanimated Corpse - at its last hp: lies dead 10 s, rises whole, once per fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1048104','10481','0','7','0','100','0','0','0','0','0','1048104','0','0','Reanimated Corpse - evading: up, whole, the floor again (the C++ Reset)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050201','10502','0','0','0','100','1','18000','18000','30000','30000','1050201','0','0','Lady Illucia Barov - Curse of Agony');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050202','10502','0','0','0','100','1','9000','9000','12000','12000','1050202','0','0','Lady Illucia Barov - Shadow Shock');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050203','10502','0','0','0','100','1','5000','5000','14000','14000','1050203','0','0','Lady Illucia Barov - Silence');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050204','10502','0','0','0','100','1','30000','30000','30000','30000','1050204','0','0','Lady Illucia Barov - Fear');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050220','10502','0','6','0','100','0','0','0','0','0','1050220','0','0','Lady Illucia Barov - dead: done (3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050311','10503','0','0','2','100','1','10000','10000','30000','30000','1050311','0','0','Jandice Barov - Curse of Blood');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050312','10503','0','0','2','100','1','15000','15000','25000','25000','1050312','0','0','Jandice Barov - hidden among ten illusions, back 3 s on');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050313','10503','0','37','3','100','1','100','0','0','0','1050313','0','0','Jandice Barov - hit once back: more than 1 % lost since her return, read after the hit: her illusions gone (phase 0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050314','10503','0','7','0','100','0','0','0','0','0','1050314','0','0','Jandice Barov - home: seen, phase 0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050315','10503','0','6','0','100','0','0','0','0','0','1050315','0','0','Jandice Barov - dead: her illusions gone, her journal dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050401','10504','0','0','0','100','1','7000','7000','12000','12000','1050401','0','0','Lord Alexei Barov - Immolate');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050402','10504','0','0','0','100','1','15000','15000','20000','20000','1050402','0','0','Lord Alexei Barov - Veil of Shadow');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050420','10504','0','6','0','100','0','0','0','0','0','1050420','0','0','Lord Alexei Barov - dead: done (4)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050501','10505','0','0','0','100','129','4000','4000','65000','65000','1050501','0','0','Instructor Malicia - Call of the Grave at 4 s, then 65 s, counted on every update as the C++ timer is: a Flash Heal due before the 500 ms tick no longer takes its cast');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050502','10505','0','0','0','100','129','8000','8000','24000','24000','1050502','0','0','Instructor Malicia - Corruption at 8 s, then 24 s, counted on every update as the C++ timer is: a Flash Heal due before the 500 ms tick no longer takes its cast');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050503','10505','0','0','0','100','1','15000','15000','10000','10000','1050503','0','0','Instructor Malicia - Renew at 15 s, then 10 s, on the 500 ms tick: precise, it would tie her Healing Touch at 25 s and take the cast (the C++ timer fires an update after it runs out)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050504','10505','0','0','0','100','129','25000','25000','30000','30000','1050504','0','0','Instructor Malicia - Healing Touch at 25 s, then 30 s, counted on every update as the C++ timer is: a Flash Heal due before the 500 ms tick no longer takes its cast');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050511','10505','0','0','0','100','136','22000','22000','0','0','1050511','0','0','Instructor Malicia - Flash Heal 1 of 3 at 22 s, then 30 s after the third started (1050513 sets it): a failed cast is tried again on the next update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050512','10505','0','0','0','100','136','5000','5000','1050511','0','1050512','0','0','Instructor Malicia - Flash Heal 2 of 3, 5 s after the first started (chained after 1050511): a failed cast is tried again on the next update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050513','10505','0','0','0','100','136','5000','5000','1050512','0','1050513','0','0','Instructor Malicia - Flash Heal 3 of 3, 5 s after the second started (chained after 1050512): a failed cast is tried again on the next update');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050520','10505','0','6','0','100','0','0','0','0','0','1050520','0','0','Instructor Malicia - dead: done (2)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050620','10506','0','6','0','100','0','0','0','0','0','1050620','0','0','Kirtonos the Herald - dead: his gate opens, done (7 = 3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050701','10507','0','0','0','100','1','24000','24000','10000','10000','1050701','0','0','The Ravenian - Trample');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050702','10507','0','0','0','100','1','15000','15000','7000','7000','1050702','0','0','The Ravenian - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050703','10507','0','0','0','100','1','40000','40000','20000','20000','1050703','0','0','The Ravenian - Sundering Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050704','10507','0','0','0','100','1','32000','32000','12000','12000','1050704','0','0','The Ravenian - Knock Away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050720','10507','0','6','0','100','0','0','0','0','0','1050720','0','0','The Ravenian - dead: done (6)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050801','10508','0','0','0','100','1','2000','2000','180000','180000','1050801','0','0','Ras Frostwhisper - Ice Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050802','10508','0','0','0','100','1','8000','8000','8000','8000','1050802','0','0','Ras Frostwhisper - Frostbolt');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050803','10508','0','0','0','100','1','18000','18000','24000','24000','1050803','0','0','Ras Frostwhisper - Freeze');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050804','10508','0','0','0','100','137','45000','45000','30000','30000','1050804','0','0','Ras Frostwhisper - Fear at 45 s, then 30 s from the cast that started: a failed cast (his Freeze casting) is tried again on the next update (the C++: re-armed on CAST_OK)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050805','10508','0','0','0','100','1','12000','12000','14000','14000','1050805','0','0','Ras Frostwhisper - Chill Nova');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050806','10508','0','0','0','100','137','24000','24000','15000','15000','1050806','0','0','Ras Frostwhisper - Frost Volley at 24 s, then 15 s from the cast that started: a failed cast (a Frostbolt casting) is tried again on the next update (the C++: re-armed on CAST_OK)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1050811','10508','0','11','0','100','1','0','0','0','0','1050811','0','0','Ras Frostwhisper - Ice Armor');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1090101','10901','0','0','0','100','1','38000','38000','32000','32000','1090101','0','0','Lorekeeper Polkelt - Volatile Infection');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1090102','10901','0','0','0','100','1','45000','45000','25000','25000','1090102','0','0','Lorekeeper Polkelt - Corrosive Acid');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1090103','10901','0','0','0','100','1','35000','35000','38000','38000','1090103','0','0','Lorekeeper Polkelt - Noxious Catalyst');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1090111','10901','0','4','0','100','0','0','0','0','0','1090111','0','0','Lorekeeper Polkelt - aggro: his disease');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1090120','10901','0','6','0','100','0','0','0','0','0','1090120','0','0','Lorekeeper Polkelt - dead: done (5)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1126101','11261','0','0','0','100','1','8000','8000','10000','10000','1126101','0','0','Doctor Theolen Krastinov - Rend');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1126111','11261','0','0','0','100','1','9000','9000','10000','10000','1126111','0','0','Doctor Theolen Krastinov - Backhand, his victim\'s threat dropped');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1126112','11261','0','2','0','100','9','25','0','120000','120000','1126112','0','0','Doctor Theolen Krastinov - Frenzy under 26 %, with its emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1126120','11261','0','6','0','100','0','0','0','0','0','1126120','0','0','Doctor Theolen Krastinov - dead: done (1)');
DELETE FROM `creature_ai_events` WHERE `id`='1126301';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1126311','11263','0','8','0','100','1','17652','-1','0','0','1126311','0','0','Spectral Projection - hit by its master\'s spell: the caster healed, the projection gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1143911','11439','0','0','0','100','9','2000','8000','5000','15000','1143911','0','0','Illusion of Jandice Barov - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1469511','14695','0','9','0','100','9','5','30','2000','2000','1469511','0','0','Lord Blackwood - Multi-Shot at his victim out of melee');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1469512','14695','0','0','0','100','9','8000','8000','8000','8000','1469512','0','0','Lord Blackwood - Shield Bash');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1469513','14695','0','11','0','100','1','0','0','0','0','1469513','0','0','Lord Blackwood - spawned: his round (waypoint movement of his template path)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185301','1853','0','0','0','100','9','4500','4500','10000','16000','185301','0','0','Darkmaster Gandling - Arcane Missiles');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185302','1853','0','0','0','100','9','12000','12000','10000','12000','185302','0','0','Darkmaster Gandling - Shadow Shield');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185303','1853','0','0','0','100','9','2000','2000','15000','27000','185303','0','0','Darkmaster Gandling - Curse');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185321','1853','0','11','0','100','1','0','0','0','0','185321','0','0','Darkmaster Gandling - "School is in session!"');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185322','1853','0','6','0','100','0','0','0','0','0','185322','0','0','Darkmaster Gandling - dead: done (0), "Class...dismissed."');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185323','1853','0','21','0','100','0','0','0','0','0','185323','0','0','Darkmaster Gandling - home: failed (0)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('185324','1853','289000','0','0','100','1','16000','16000','22000','37000','185324','0','0','Darkmaster Gandling - a player to one of his rooms, above 3 %, every 22-37 s (the C++: 20-35 s after the port, 2 s after the cast)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043211','0','0','67','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vectus - waypoint motion');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043212';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043212','0','0','37','21','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vectus - Dawn\'s Gambit done (21 = 1)'),
('1043212','0','1','39','2890103','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Vectus - the event\'s script');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043213';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043213','0','0','37','21','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vectus - Dawn\'s Gambit done (21 = 1)'),
('1043213','0','1','39','2890103','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Vectus - the event\'s script');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043214';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043214','0','0','68','2890107','2','10475','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Vectus - the students attack');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043215';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043215','0','0','15','18399','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Vectus - Flamestrike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1043216';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1043216','0','0','15','16046','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Vectus - Blast Wave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1047501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1047501','0','0','37','22','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289340','Student 48459 - transformed (slot 22)'),
('1047501','0','1','37','23','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289341','Student 48460 - transformed (slot 23)'),
('1047501','0','2','37','24','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289342','Student 48461 - transformed (slot 24)'),
('1047501','0','3','37','25','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289343','Student 48462 - transformed (slot 25)'),
('1047501','0','4','37','26','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289344','Student 48463 - transformed (slot 26)'),
('1047501','0','5','37','27','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289345','Student 48464 - transformed (slot 27)'),
('1047501','0','6','37','28','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289346','Student 48465 - transformed (slot 28)'),
('1047501','0','7','37','29','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289347','Student 48466 - transformed (slot 29)'),
('1047501','0','8','37','30','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289348','Student 48467 - transformed (slot 30)'),
('1047501','0','9','37','31','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289349','Student 48468 - transformed (slot 31)'),
('1047501','0','10','37','32','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289350','Student 48948 - transformed (slot 32)'),
('1047501','0','11','37','33','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289351','Student 48949 - transformed (slot 33)'),
('1047501','0','12','37','34','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289352','Student 48950 - transformed (slot 34)'),
('1047501','0','13','37','35','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289353','Student 48951 - transformed (slot 35)'),
('1047501','0','14','37','36','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289354','Student 48952 - transformed (slot 36)'),
('1047501','0','15','37','37','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289355','Student 48953 - transformed (slot 37)'),
('1047501','0','16','37','38','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289356','Student 48954 - transformed (slot 38)'),
('1047501','0','17','37','39','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289357','Student 48955 - transformed (slot 39)'),
('1047501','0','18','37','40','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289358','Student 48956 - transformed (slot 40)'),
('1047501','0','19','37','41','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289359','Student 48957 - transformed (slot 41)'),
('1047501','0','20','37','42','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289360','Student 91312 - transformed (slot 42)'),
('1047501','0','21','37','43','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289361','Student 91313 - transformed (slot 43)'),
('1047501','0','22','37','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289362','Student 91314 - transformed (slot 44)'),
('1047501','0','23','37','45','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289363','Student 91315 - transformed (slot 45)'),
('1047501','0','24','37','46','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289364','Student 91316 - transformed (slot 46)'),
('1047501','0','25','37','47','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289365','Student 91317 - transformed (slot 47)'),
('1047501','0','26','37','48','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289366','Student 91318 - transformed (slot 48)'),
('1047501','0','27','37','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289367','Student 91319 - transformed (slot 49)'),
('1047501','0','28','37','50','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289368','Student 91320 - transformed (slot 50)'),
('1047501','0','29','37','51','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289369','Student 91321 - transformed (slot 51)'),
('1047501','0','30','37','52','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289370','Student 91370 - transformed (slot 52)'),
('1047501','0','31','37','53','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289371','Student 91371 - transformed (slot 53)'),
('1047501','0','32','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289351','Student 48949 - gone for a moment'),
('1047501','0','33','71','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289351','Student 48949 - back');
DELETE FROM `creature_ai_scripts` WHERE `id`='1047502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1047502','0','0','68','2890106','2','10475','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Student - the students hostile'),
('1047502','0','1','68','2890106','2','10433','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Student - Marduk hostile'),
('1047502','0','2','68','2890106','2','10432','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Student - Vectus hostile');
DELETE FROM `creature_ai_scripts` WHERE `id`='1047503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1047503','0','0','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','10289373','Student 48459 - dead while transformed'),
('1047503','0','1','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','10289375','Student 48460 - dead while transformed'),
('1047503','0','2','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','10289377','Student 48461 - dead while transformed'),
('1047503','0','3','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289379','Student 48462 - dead while transformed'),
('1047503','0','4','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289381','Student 48463 - dead while transformed'),
('1047503','0','5','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289383','Student 48464 - dead while transformed'),
('1047503','0','6','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289385','Student 48465 - dead while transformed'),
('1047503','0','7','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289387','Student 48466 - dead while transformed'),
('1047503','0','8','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289389','Student 48467 - dead while transformed'),
('1047503','0','9','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289391','Student 48468 - dead while transformed'),
('1047503','0','10','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289393','Student 48948 - dead while transformed'),
('1047503','0','11','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289395','Student 48949 - dead while transformed'),
('1047503','0','12','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289397','Student 48950 - dead while transformed'),
('1047503','0','13','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289399','Student 48951 - dead while transformed'),
('1047503','0','14','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289401','Student 48952 - dead while transformed'),
('1047503','0','15','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289403','Student 48953 - dead while transformed'),
('1047503','0','16','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289405','Student 48954 - dead while transformed'),
('1047503','0','17','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289407','Student 48955 - dead while transformed'),
('1047503','0','18','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289409','Student 48956 - dead while transformed'),
('1047503','0','19','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289411','Student 48957 - dead while transformed'),
('1047503','0','20','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289413','Student 91312 - dead while transformed'),
('1047503','0','21','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289415','Student 91313 - dead while transformed'),
('1047503','0','22','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289417','Student 91314 - dead while transformed'),
('1047503','0','23','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289419','Student 91315 - dead while transformed'),
('1047503','0','24','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289421','Student 91316 - dead while transformed'),
('1047503','0','25','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289423','Student 91317 - dead while transformed'),
('1047503','0','26','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289425','Student 91318 - dead while transformed'),
('1047503','0','27','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289427','Student 91319 - dead while transformed'),
('1047503','0','28','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289429','Student 91320 - dead while transformed'),
('1047503','0','29','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289431','Student 91321 - dead while transformed'),
('1047503','0','30','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289433','Student 91370 - dead while transformed'),
('1047503','0','31','39','2890109','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','289435','Student 91371 - dead while transformed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1047504';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1047504','0','0','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289373','Student 48459 - transformed again'),
('1047504','0','1','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289375','Student 48460 - transformed again'),
('1047504','0','2','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289377','Student 48461 - transformed again'),
('1047504','0','3','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289379','Student 48462 - transformed again'),
('1047504','0','4','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289381','Student 48463 - transformed again'),
('1047504','0','5','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289383','Student 48464 - transformed again'),
('1047504','0','6','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289385','Student 48465 - transformed again'),
('1047504','0','7','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289387','Student 48466 - transformed again'),
('1047504','0','8','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289389','Student 48467 - transformed again'),
('1047504','0','9','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289391','Student 48468 - transformed again'),
('1047504','0','10','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289393','Student 48948 - transformed again'),
('1047504','0','11','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289395','Student 48949 - transformed again'),
('1047504','0','12','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289397','Student 48950 - transformed again'),
('1047504','0','13','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289399','Student 48951 - transformed again'),
('1047504','0','14','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289401','Student 48952 - transformed again'),
('1047504','0','15','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289403','Student 48953 - transformed again'),
('1047504','0','16','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289405','Student 48954 - transformed again'),
('1047504','0','17','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289407','Student 48955 - transformed again'),
('1047504','0','18','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289409','Student 48956 - transformed again'),
('1047504','0','19','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289411','Student 48957 - transformed again'),
('1047504','0','20','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289413','Student 91312 - transformed again'),
('1047504','0','21','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289415','Student 91313 - transformed again'),
('1047504','0','22','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289417','Student 91314 - transformed again'),
('1047504','0','23','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289419','Student 91315 - transformed again'),
('1047504','0','24','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289421','Student 91316 - transformed again'),
('1047504','0','25','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289423','Student 91317 - transformed again'),
('1047504','0','26','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289425','Student 91318 - transformed again'),
('1047504','0','27','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289427','Student 91319 - transformed again'),
('1047504','0','28','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289429','Student 91320 - transformed again'),
('1047504','0','29','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289431','Student 91321 - transformed again'),
('1047504','0','30','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289433','Student 91370 - transformed again'),
('1047504','0','31','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289435','Student 91371 - transformed again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1047505';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1047505','0','0','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289373','Student 48459 - transformed again'),
('1047505','0','1','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289375','Student 48460 - transformed again'),
('1047505','0','2','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','10289377','Student 48461 - transformed again'),
('1047505','0','3','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289379','Student 48462 - transformed again'),
('1047505','0','4','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289381','Student 48463 - transformed again'),
('1047505','0','5','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289383','Student 48464 - transformed again'),
('1047505','0','6','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289385','Student 48465 - transformed again'),
('1047505','0','7','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289387','Student 48466 - transformed again'),
('1047505','0','8','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289389','Student 48467 - transformed again'),
('1047505','0','9','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289391','Student 48468 - transformed again'),
('1047505','0','10','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289393','Student 48948 - transformed again'),
('1047505','0','11','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289395','Student 48949 - transformed again'),
('1047505','0','12','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289397','Student 48950 - transformed again'),
('1047505','0','13','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289399','Student 48951 - transformed again'),
('1047505','0','14','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289401','Student 48952 - transformed again'),
('1047505','0','15','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289403','Student 48953 - transformed again'),
('1047505','0','16','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289405','Student 48954 - transformed again'),
('1047505','0','17','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289407','Student 48955 - transformed again'),
('1047505','0','18','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289409','Student 48956 - transformed again'),
('1047505','0','19','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289411','Student 48957 - transformed again'),
('1047505','0','20','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289413','Student 91312 - transformed again'),
('1047505','0','21','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289415','Student 91313 - transformed again'),
('1047505','0','22','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289417','Student 91314 - transformed again'),
('1047505','0','23','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289419','Student 91315 - transformed again'),
('1047505','0','24','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289421','Student 91316 - transformed again'),
('1047505','0','25','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289423','Student 91317 - transformed again'),
('1047505','0','26','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289425','Student 91318 - transformed again'),
('1047505','0','27','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289427','Student 91319 - transformed again'),
('1047505','0','28','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289429','Student 91320 - transformed again'),
('1047505','0','29','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289431','Student 91321 - transformed again'),
('1047505','0','30','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289433','Student 91370 - transformed again'),
('1047505','0','31','74','18115','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','289435','Student 91371 - transformed again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048001','0','0','15','12038','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Unstable Corpse - its disease');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048002','0','0','15','17689','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Unstable Corpse - its burst');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048101','0','0','52','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - no lower than 1 hp');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048102','0','0','15','12038','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Reanimated Corpse - its disease');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048103','0','4','39','2890011','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Reanimated Corpse - rises in 10 s (on itself: its victim may leave the map)'),
('1048103','0','3','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - no blows'),
('1048103','0','2','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - lies still'),
('1048103','0','0','28','7','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - down'),
('1048103','0','1','4','143','32','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - looks dead');
DELETE FROM `creature_ai_scripts` WHERE `id`='1048104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1048104','0','3','43','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - moves again'),
('1048104','0','2','4','143','32','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - alive'),
('1048104','0','1','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - up'),
('1048104','0','0','94','100','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - whole again'),
('1048104','0','4','42','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - strikes again'),
('1048104','0','5','52','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Reanimated Corpse - no lower than 1 hp again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050201','0','0','15','18671','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lady Illucia Barov - Curse of Agony');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050202','0','0','15','20603','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Lady Illucia Barov - Shadow Shock');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050203';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050203','0','0','15','15487','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lady Illucia Barov - Silence');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050204';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050204','0','0','15','6215','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lady Illucia Barov - Fear');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050220';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050220','0','0','37','3','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lady Illucia Barov - done'),
('1050220','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lady Illucia Barov - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050311';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050311','0','0','15','16098','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Jandice Barov - Curse of Blood');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050312';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050312','0','15','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (9 of 10) at a random attacker'),
('1050312','0','14','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (8 of 10) at a random attacker'),
('1050312','0','13','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (7 of 10) at a random attacker'),
('1050312','0','12','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (6 of 10) at a random attacker'),
('1050312','0','11','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (5 of 10) at a random attacker'),
('1050312','0','10','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (4 of 10) at a random attacker'),
('1050312','0','9','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (3 of 10) at a random attacker'),
('1050312','0','8','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (2 of 10) at a random attacker'),
('1050312','0','6','44','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - hidden (phase 1)'),
('1050312','0','7','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (1 of 10) at a random attacker'),
('1050312','0','3','23','11686','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - hidden'),
('1050312','0','4','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - no melee'),
('1050312','0','2','29','1','0','0','0','0','0','0','0','0','0','0','0','-99','0','0','0','0','Jandice Barov - her victim\'s threat dropped'),
('1050312','0','0','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - her cast broken'),
('1050312','0','1','4','46','33554432','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - not selectable'),
('1050312','0','16','10','11439','60000','0','0','0','0','0','0','589824','0','4','2','10','0','0','0','0','Jandice Barov - an Illusion (10 of 10) at a random attacker'),
('1050312','0','17','103','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - unseen (hold: no target, no melee)'),
('1050312','0','18','39','2890013','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Jandice Barov - back 3 s on (on herself: her victim may leave the map)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050313';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050313','0','0','39','2890014','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Jandice Barov - the hit landed: the mark read (2890014)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050314';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050314','0','0','4','46','33554432','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - selectable'),
('1050314','0','1','23','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - seen again'),
('1050314','0','2','42','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - melee again'),
('1050314','0','3','43','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - chasing again'),
('1050314','0','4','44','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - phase 0');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050315';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050315','0','0','68','2890012','2','11439','100','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - her illusions gone'),
('1050315','0','1','4','46','33554432','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - selectable'),
('1050315','0','2','23','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Jandice Barov - seen again'),
('1050315','0','3','15','26096','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Jandice Barov - Jandice Drops Journal');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050401','0','0','15','15570','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Lord Alexei Barov - Immolate');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050402','0','0','15','17820','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lord Alexei Barov - Veil of Shadow');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050420';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050420','0','0','37','4','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Alexei Barov - done'),
('1050420','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Alexei Barov - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050501','0','0','15','17831','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Instructor Malicia - Call of the Grave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050502','0','0','15','11672','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Instructor Malicia - Corruption');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050503','0','0','15','10929','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Instructor Malicia - Renew');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050504';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050504','0','0','15','9889','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Instructor Malicia - Healing Touch');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050511';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050511','0','0','15','10917','0','0','0','0','0','0','28','0','0','0','0','0','0','0','0','0','Instructor Malicia - Flash Heal (1 of 3) on herself (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050512';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050512','0','0','15','10917','0','0','0','0','0','0','28','0','0','0','0','0','0','0','0','0','Instructor Malicia - Flash Heal (2 of 3) on herself (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050513';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050513','0','1','115','1050511','30000','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Instructor Malicia - the next series 30 s on (1050511)'),
('1050513','0','0','15','10917','0','0','0','0','0','0','28','0','0','0','0','0','0','0','0','0','Instructor Malicia - Flash Heal (3 of 3) on herself (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050520';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050520','0','0','37','2','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Instructor Malicia - done'),
('1050520','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Instructor Malicia - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050602','0','0','37','7','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kirtonos the Herald - Set Data to Fail'),
('1050602','0','0','18','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Kirtonos the Herald - Unsummon'),
('1050602','0','1','80','0','0','0','0','18892','0','14','0','0','0','0','0','0','0','0','0','43001','Kirtonos the Herald - failed: his gate opens (trt B286)'),
('1050602','0','2','87','0','0','0','0','43208','0','14','0','0','0','0','0','0','0','0','0','43001','Kirtonos the Herald - failed: the brazier reset (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050620';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050620','0','1','37','7','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Kirtonos the Herald - dead: done (7 = 3), saved'),
('1050620','0','0','80','0','0','0','0','18892','0','14','0','0','0','0','0','0','0','0','0','43001','Kirtonos the Herald - dead: his gate opens');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050701','0','0','15','15550','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','The Ravenian - Trample');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050702','0','0','15','20691','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','The Ravenian - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050703','0','0','15','25174','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','The Ravenian - Sundering Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050704','0','0','15','10101','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','The Ravenian - Knock Away');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050720';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050720','0','0','37','6','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','The Ravenian - done'),
('1050720','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','The Ravenian - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050801';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050801','0','0','15','18100','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Ice Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050802';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050802','0','0','15','21369','0','0','0','0','0','4','16','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Frostbolt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050803';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050803','0','0','15','18763','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Freeze');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050804';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050804','0','0','15','26070','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Fear (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050805';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050805','0','0','15','18099','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Chill Nova');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050806';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050806','0','0','15','8398','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Frost Volley (a failed cast aborts: the event is tried again)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1050811';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1050811','0','0','15','18100','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Ras Frostwhisper - Ice Armor');
DELETE FROM `creature_ai_scripts` WHERE `id`='1090101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1090101','0','0','15','24928','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - Volatile Infection');
DELETE FROM `creature_ai_scripts` WHERE `id`='1090102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1090102','0','0','15','8245','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - Corrosive Acid');
DELETE FROM `creature_ai_scripts` WHERE `id`='1090103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1090103','0','0','15','18151','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - Noxious Catalyst');
DELETE FROM `creature_ai_scripts` WHERE `id`='1090111';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1090111','0','0','15','12038','34','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - his disease');
DELETE FROM `creature_ai_scripts` WHERE `id`='1090120';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1090120','0','0','37','5','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - done'),
('1090120','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lorekeeper Polkelt - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1126101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1126101','0','0','15','16509','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - Rend');
DELETE FROM `creature_ai_scripts` WHERE `id`='1126111';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1126111','0','0','15','18103','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - Backhand'),
('1126111','0','1','29','1','0','0','0','0','0','0','0','0','0','0','0','-100','0','0','0','0','Doctor Theolen Krastinov - his victim\'s threat dropped');
DELETE FROM `creature_ai_scripts` WHERE `id`='1126112';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1126112','0','0','15','8269','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - Frenzy'),
('1126112','0','1','0','2','0','0','0','0','0','0','0','7797','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - "%s goes into a killing frenzy!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1126120';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1126120','0','0','37','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - done'),
('1126120','0','1','39','2890101','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Doctor Theolen Krastinov - dead: Gandling, if all six are done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1126301';
DELETE FROM `creature_ai_scripts` WHERE `id`='1126311';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1126311','0','0','94','1000','2','0','0','0','0','0','2','0','0','0','0','0','0','0','0','0','Spectral Projection - its caster up by 1000'),
('1126311','0','1','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Spectral Projection - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1143911';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1143911','0','0','15','15584','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Illusion of Jandice Barov - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1469511';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1469511','0','0','15','20735','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Lord Blackwood - Multi-Shot');
DELETE FROM `creature_ai_scripts` WHERE `id`='1469512';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1469512','0','0','15','11972','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Lord Blackwood - Shield Bash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1469513';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1469513','0','0','67','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Blackwood - his round is his default movement'),
('1469513','0','1','60','2','0','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Blackwood - his round begins (the path of his entry, repeated)');
DELETE FROM `creature_ai_scripts` WHERE `id`='185301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185301','0','0','15','15790','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Darkmaster Gandling - Arcane Missiles');
DELETE FROM `creature_ai_scripts` WHERE `id`='185302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185302','0','0','15','22417','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Darkmaster Gandling - Shadow Shield');
DELETE FROM `creature_ai_scripts` WHERE `id`='185303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185303','0','0','15','18702','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Darkmaster Gandling - Curse');
DELETE FROM `creature_ai_scripts` WHERE `id`='185321';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185321','0','1','23','15732','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','110','Darkmaster Gandling - his Winter Veil look 15732 (game event 2 runs)'),
('185321','0','0','0','1','0','0','0','0','0','0','0','7145','0','0','0','0','0','0','0','0','Darkmaster Gandling - "School is in session!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='185322';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185322','0','0','37','0','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Darkmaster Gandling - done'),
('185322','0','1','0','1','0','0','0','0','0','0','0','289101','0','0','0','0','0','0','0','0','Darkmaster Gandling - "Class...dismissed."'),
('185322','0','2','80','0','0','0','0','43196','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Polkelt opens'),
('185322','0','3','80','0','0','0','0','43203','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Theolen opens'),
('185322','0','4','80','0','0','0','0','43184','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Malicia opens'),
('185322','0','5','80','0','0','0','0','35798','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Illucia opens'),
('185322','0','6','80','0','0','0','0','43188','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Barov opens'),
('185322','0','7','80','0','0','0','0','43187','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - done - the gate of Ravenian opens');
DELETE FROM `creature_ai_scripts` WHERE `id`='185323';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185323','0','0','37','0','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Darkmaster Gandling - failed'),
('185323','0','1','80','0','0','0','0','43196','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Polkelt opens'),
('185323','0','2','80','0','0','0','0','43203','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Theolen opens'),
('185323','0','3','80','0','0','0','0','43184','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Malicia opens'),
('185323','0','4','80','0','0','0','0','35798','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Illucia opens'),
('185323','0','5','80','0','0','0','0','43188','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Barov opens'),
('185323','0','6','80','0','0','0','0','43187','0','14','0','0','0','0','0','0','0','0','0','43001','Darkmaster Gandling - failed - the gate of Ravenian opens');
DELETE FROM `creature_ai_scripts` WHERE `id`='185324';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('185324','0','0','39','2890010','0','0','0','2','0','4','0','100','0','0','0','0','0','0','0','0','Darkmaster Gandling - a random player through the portal');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000001','0','0','37','8','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000001','0','1','37','15','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Polkelt) - one more dead (trt B286)'),
('3000001','0','2','80','0','0','0','0','43196','0','14','0','0','0','0','0','0','0','0','0','289307','Risen Guard (Polkelt) - the guard count reached 3: the gate opens (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000101','0','0','37','9','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000101','0','1','37','16','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Theolen) - one more dead (trt B286)'),
('3000101','0','2','80','0','0','0','0','43203','0','14','0','0','0','0','0','0','0','0','0','289309','Risen Guard (Theolen) - the guard count reached 4: the gate opens (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000201','0','0','37','10','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000201','0','1','37','17','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Malicia) - one more dead (trt B286)'),
('3000201','0','2','80','0','0','0','0','43184','0','14','0','0','0','0','0','0','0','0','0','289311','Risen Guard (Malicia) - the guard count reached 3: the gate opens (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000301','0','0','37','11','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000301','0','1','37','18','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Illucia) - one more dead (trt B286)'),
('3000301','0','2','80','0','0','0','0','35798','0','14','0','0','0','0','0','0','0','0','0','289313','Risen Guard (Illucia) - the guard count reached 3: the gate opens (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000401','0','0','37','12','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000401','0','1','37','19','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Barov) - one more dead (trt B286)'),
('3000401','0','2','80','0','0','0','0','43188','0','14','0','0','0','0','0','0','0','0','0','289315','Risen Guard (Barov) - the guard count reached 4: the gate opens (trt B286)');
DELETE FROM `creature_ai_scripts` WHERE `id`='3000501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('3000501','0','0','37','13','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Risen Guard - Set Instance Data'),
('3000501','0','1','37','20','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','43001','Risen Guard (Ravenian) - one more dead (trt B286)'),
('3000501','0','2','80','0','0','0','0','43187','0','14','0','0','0','0','0','0','0','0','0','289317','Risen Guard (Ravenian) - the guard count reached 3: the gate opens (trt B286)');
REPLACE INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
('14695','1','221.35690307617188','133.58175659179688','109.6401596069336','100','0','0','0','0');
REPLACE INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
('14695','2','221.07569885253906','160.42698669433594','109.6401596069336','100','0','0','0','0');
REPLACE INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
('14695','3','181.7708740234375','159.96717834472656','109.60487365722656','100','0','0','0','0');
REPLACE INTO `creature_movement_template` (`entry`,`point`,`position_x`,`position_y`,`position_z`,`orientation`,`waittime`,`wander_distance`,`script_id`,`path_id`) VALUES
('14695','4','181.93719482421875','133.05226135253906','109.60218811035156','100','0','0','0','0');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10432' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10475' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10480' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10481' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10502' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10503' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10504' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10505' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10507' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10508' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='10901' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11261' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11263' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI', `school_immune_mask`='126' WHERE `entry`='11439' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14695' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='1853' AND `patch`='0';
DELETE FROM `gameobject_scripts` WHERE `id`='43192';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('43192','0','0','37','14','3','0','0','0','0','0','16','0','0','0','0','0','0','0','0','230000','Viewing Room door - opened (14 = 3)');
DELETE FROM `gameobject_scripts` WHERE `id`='43208';
REPLACE INTO `gameobject_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('43208','0','0','32','10289301','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','230000','Brazier of the Herald - Kirtonos in progress or done: nothing more'),
('43208','0','1','37','7','1','0','0','0','0','0','16','0','0','0','0','0','0','0','0','230000','Brazier of the Herald - Kirtonos in progress (7 = 1)'),
('43208','0','2','16','557','0','0','0','0','0','0','18','0','0','0','0','0','0','0','0','230000','Brazier of the Herald - its sound'),
('43208','0','3','10','10506','900000','0','0','0','0','0','16','0','0','-1','7','315.02801513671875','70.5384521484375','102.14959716796875','0.3859714865684509','230000','Brazier of the Herald - Kirtonos the Herald, called by the user'),
('43208','0','4','80','1','0','0','0','18892','0','14','16','0','0','0','0','0','0','0','0','289305','Brazier of the Herald - Kirtonos\'s gate shut');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('43192','0','289319','0','0','0','0','0','Viewing Room door: open again once it was opened');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('43201','0','43001','-1','0','0','0','2890101','Gandling\'s gate: as the map loads, he is called if due');
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (10432, 10475, 10480, 10481, 10502, 10503, 10504, 10505, 10507, 10508, 10901, 11261, 11263, 11439)
  AND `script_name` IN ('boss_boss_ras_frostwhisper', 'boss_doctor_theolen_krastinov', 'boss_illucia_barov', 'boss_instructor_malicia', 'boss_jandice_barov', 'boss_lord_alexei_barov', 'boss_lorekeeper_polkelt', 'boss_the_ravenian', 'boss_vectus', 'mob_illusionofjandicebarov', 'npc_reanimated_corpse', 'npc_scholomance_student', 'npc_spectral_projection', 'npc_unstable_corpse');
