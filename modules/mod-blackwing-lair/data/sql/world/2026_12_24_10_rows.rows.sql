-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(16000001,-1,329152,329152,0,0,0);
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469101','None of your kind should be here! You\'ve doomed only yourselves!','None of your kind should be here! You\'ve doomed only yourselves!','1','8286','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469106','Too late, friends! Nefarius\' corruption has taken hold...I cannot...control myself.','Too late, friends! Nefarius\' corruption has taken hold...I cannot...control myself.','1','8281','0','1','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469107','Forgive me, $N! Your death only adds to my failure!','Forgive me, $N! Your death only adds to my failure!','1','8284','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469108','Nefarius\' hate has made me stronger than ever before! You should have fled while you could, mortals! The fury of Blackrock courses through my veins!','Nefarius\' hate has made me stronger than ever before! You should have fled while you could, mortals! The fury of Blackrock courses through my veins!','1','8285','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469205','I\'m free! That device shall never torment me again!','I\'m free! That device shall never torment me again!','1','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469206','If I fall into the abyss, I\'ll take all of you mortals with me!','If I fall into the abyss, I\'ll take all of you mortals with me!','1','0','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469208','Clever Mortals but I am not so easily lured away from my sanctum!','Clever Mortals but I am not so easily lured away from my sanctum!','1','8287','0','0','0','0','0','0','0');
REPLACE INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
('469209','%s flinches as its skin shimmers.','%s flinches as its skin shimmers.','2','0','0','0','0','0','0','0','0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016201','10162','469239','11','0','100','1','0','0','0','0','1016201','0','0','Lord Victor Nefarius - spawned: friendly, sitting, gossip, phase 0, no drake killed');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016202','10162','469245','11','0','100','1','0','0','0','0','1016202','0','0','Lord Victor Nefarius - spawned with no pair of drakes yet: the draw, kept by the instance');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016203','10162','469247','11','0','100','1','0','0','0','0','1016203','0','0','Lord Victor Nefarius - spawned with Nefarian done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016204','10162','469268','11','0','100','1','0','0','0','0','1016204','0','0','Lord Victor Nefarius - spawned with the Scepter run in progress: the clock armed again');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016210','10162','469239','4','0','100','0','0','0','0','0','1016210','0','0','Lord Victor Nefarius - aggro: in progress (7), the zone, the door shut');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016211','10162','469239','21','0','100','0','0','0','0','0','1016211','0','0','Lord Victor Nefarius - home: friendly, failed (7), the bones gone, gone for 10 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016220','10162','469239','0','4','100','1','6000','6000','6000','7000','1016220','0','0','Lord Victor Nefarius - a drake at each opening, every 6-7 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016221','10162','469239','0','4','100','1','7000','9000','35000','35000','1016221','0','0','Lord Victor Nefarius - a Chromatic Drakonid at each opening, at 7-9 s, then every 35 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016229','10162','469239','0','6','100','129','0','0','1','1','1016229','0','0','Lord Victor Nefarius - every update: a charmed player without Shadow Command given back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016230','10162','469239','0','6','100','9','5000','5000','3000','10000','1016230','0','0','Lord Victor Nefarius - Shadow Bolt');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016231','10162','469239','0','6','100','9','15000','15000','15000','15000','1016231','0','0','Lord Victor Nefarius - Shadow Bolt Volley');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016232','10162','469239','0','6','100','9','8000','8000','15000','25000','1016232','0','0','Lord Victor Nefarius - Fear');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016233','10162','469239','0','6','100','9','20000','20000','25000','40000','1016233','0','0','Lord Victor Nefarius - Silence');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016234','10162','469239','0','6','100','137','25000','25000','25000','40000','1016234','0','0','Lord Victor Nefarius - Shadow Command on a random player but the top, his threat kept');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016240','10162','469239','0','6','100','1','1000','1000','60000','60000','1016240','0','0','Lord Victor Nefarius - Shadow Blink: 1 s on, then every 20-25 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016250','10162','469264','0','6','100','128','0','0','0','0','1016250','0','0','Lord Victor Nefarius - 40 drakes killed: Nefarian');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016251','10162','469265','0','5','100','128','0','0','0','0','1016251','0','0','Lord Victor Nefarius - 42 drakes killed: the waves stop');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016260','10162','469239','38','0','100','128','0','0','0','0','1016260','0','0','Lord Victor Nefarius - the Scepter clock: a taunt, or the run failed at the end');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016261','10162','469268','38','0','100','129','0','0','1','1','1016261','0','0','Lord Victor Nefarius - the Scepter clock kept every update (17)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016262','10162','469282','1','0','100','129','100','100','100','100','1016262','0','0','Lord Victor Nefarius - out of combat, every 100 ms: the Scepter run begins when special');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016263','10162','469282','0','0','100','129','100','100','100','100','1016263','0','0','Lord Victor Nefarius - in combat, every 100 ms: the Scepter run begins when special');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1016290','10162','4622','11','0','100','1','0','0','0','0','1016290','0','0','Lord Victor Nefarius - spawned in Upper Blackrock Spire: not selectable (the C++: NullAI)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158301','11583','43001','7','0','100','0','0','0','0','0','1158301','0','0','Nefarian - evading: failed (7), Victor evades, gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158302','11583','43001','6','0','100','0','0','0','0','0','1158302','0','0','Nefarian - dead: his yell, the Scepter result, done (7), the door open, Victor gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158303','11583','43001','5','0','20','1','0','0','0','0','1158303','0','0','Nefarian - a player killed: his line, one time in five');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158304','11583','43001','2','0','100','0','19','0','0','0','1158304','0','0','Nefarian - under 20% health: the bones rise');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158305','11583','43001','11','0','100','1','0','0','0','0','1158305','0','0','Nefarian - spawned: nine classes free, Windfury, stage 0 at 100 ms (his Reset)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158310','11583','43001','0','5','100','129','0','0','5000','5000','1158310','0','0','Nefarian - every 5 s, in phase 1: each marked mage with the call polymorphs a unit');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158320','11583','43001','0','4','100','128','25000','35000','0','0','1158320','0','0','Nefarian - a class call, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158322','11583','43001','0','4','100','137','18000','25000','18000','25000','1158322','0','0','Nefarian - Shadow Flame, after the flight, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158323','11583','43001','0','4','100','137','25000','30000','25000','30000','1158323','0','0','Nefarian - Bellowing Roar, after the flight, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158324','11583','43001','0','4','100','137','15000','15000','10000','15000','1158324','0','0','Nefarian - Veil of Shadow, after the flight, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158325','11583','43001','0','4','100','137','7000','10000','7000','10000','1158325','0','0','Nefarian - Cleave, after the flight, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158326','11583','43001','0','4','100','137','10000','10000','4000','8000','1158326','0','0','Nefarian - Tail Lash, after the flight, while he has a victim (nef:314)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158340','11583','43001','29','0','100','1','9','1','0','0','1158340','0','0','Nefarian - the first point reached: on to the second');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1158341','11583','43001','29','0','100','1','9','2','0','0','1158341','0','0','Nefarian - the second point reached: he lands');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198101','11981','0','0','0','100','9','16000','16000','16000','16000','1198101','0','0','Flamegor - Shadow Flame');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198102','11981','0','0','0','100','9','30000','30000','30000','30000','1198102','0','0','Flamegor - Wing Buffet');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198103','11981','11000085','36','0','100','1','23339','0','0','0','1198103','0','0','Flamegor - Wing Buffet hit a player: his threat halved');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198106','11981','0','11','0','100','1','0','0','0','0','1198106','0','0','Flamegor - spawned: Thrash on one swing in three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198107','11981','0','0','0','100','9','10000','10000','10000','10000','1198107','0','0','Flamegor - Frenzy, with its emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198191','11981','0','4','0','100','0','0','0','0','0','1198191','0','0','Flamegor - aggro: in progress (5), the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198192','11981','0','21','0','100','0','0','0','0','0','1198192','0','0','Flamegor - home: failed (5)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198193','11981','0','6','0','100','0','0','0','0','0','1198193','0','0','Flamegor - dead: done (5)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198301','11983','0','0','0','100','9','16000','16000','16000','16000','1198301','0','0','Firemaw - Shadow Flame');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198302','11983','0','0','0','100','9','30000','30000','30000','30000','1198302','0','0','Firemaw - Wing Buffet');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198303','11983','11000085','36','0','100','1','23339','0','0','0','1198303','0','0','Firemaw - Wing Buffet hit a player: his threat halved');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198304','11983','0','0','0','100','9','2000','2000','1800','3000','1198304','0','0','Firemaw - Flame Buffet');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198306','11983','0','11','0','100','1','0','0','0','0','1198306','0','0','Firemaw - spawned: Thrash on one swing in three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198391','11983','0','4','0','100','0','0','0','0','0','1198391','0','0','Firemaw - aggro: in progress (3), the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198392','11983','0','21','0','100','0','0','0','0','0','1198392','0','0','Firemaw - home: failed (3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1198393','11983','0','6','0','100','0','0','0','0','0','1198393','0','0','Firemaw - dead: done (3)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201701','12017','0','0','0','100','9','8000','8000','13000','20000','1201701','0','0','Broodlord Lashlayer - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201702','12017','0','0','0','100','9','20000','20000','20000','35000','1201702','0','0','Broodlord Lashlayer - Blast Wave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201703','12017','0','0','0','100','9','25000','25000','20000','30000','1201703','0','0','Broodlord Lashlayer - Mortal Strike');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201704','12017','0','0','0','100','9','20000','25000','12000','25000','1201704','0','0','Broodlord Lashlayer - Knock Away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201705','12017','0','36','0','100','1','18670','0','0','0','1201705','0','0','Broodlord Lashlayer - Knock Away hit a player: his threat halved');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201791','12017','0','4','0','100','0','0','0','0','0','1201791','0','0','Broodlord Lashlayer - aggro: in progress (2), his trash asleep, his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201792','12017','0','21','0','100','0','0','0','0','0','1201792','0','0','Broodlord Lashlayer - home: failed (2), his trash awake');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201793','12017','0','6','0','100','0','0','0','0','0','1201793','0','0','Broodlord Lashlayer - dead: done (2), his trash awake');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201794','12017','469198','10','0','100','1','1537','40','1000','1000','1201794','0','0','Broodlord Lashlayer - a player within 40 yd, without a stealth aura: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201795','12017','0','0','0','100','1','2000','2000','2000','2000','1201795','0','0','Broodlord Lashlayer - the zone pulled in every 2 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1201796','12017','0','0','0','100','129','2500','2500','2500','2500','1201796','0','0','Broodlord Lashlayer - every 2.5 s at z 448.60 or under: evades with his leash yell');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243501','12435','48002','6','0','100','0','0','0','0','0','1243501','0','0','Razorgore the Untamed - dead: done (0), the six bosses after him loaded');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243502','12435','0','4','0','100','0','0','0','0','0','1243502','0','0','Razorgore the Untamed - aggro: in progress (0), his entry door shut');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243503','12435','0','21','0','100','0','0','0','0','0','1243503','0','0','Razorgore the Untamed - home: failed (0), his entry door open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243510','12435','0','0','0','100','9','9000','9000','5000','10000','1243510','0','0','Razorgore the Untamed - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243511','12435','0','0','0','100','9','22000','22000','25000','45000','1243511','0','0','Razorgore the Untamed - War Stomp');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243512','12435','0','0','0','100','9','7000','7000','15000','20000','1243512','0','0','Razorgore the Untamed - Arcane Volley (Fireball Volley)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243513','12435','0','0','0','100','9','12000','12000','15000','25000','1243513','0','0','Razorgore the Untamed - Conflagration');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243515','12435','84','0','0','100','9','10000','10000','10000','10000','1243515','0','0','Razorgore the Untamed - no path to his victim: Summon Player every 10 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243516','12435','109037','6','0','100','0','0','0','0','0','1243516','0','0','Razorgore the Untamed - dead before the eggs: his yell');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243517','12435','349002','11','0','100','1','0','0','0','0','1243517','0','0','Razorgore the Untamed - spawned: the initial situation 5 s on');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1243518','12435','109037','6','0','100','0','0','0','0','0','1243518','0','0','Razorgore the Untamed - dead before 30 eggs: Explosion on the raid, the encounter failed (0 = 2), up again');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1245780','12457','10469132','11','0','100','1','0','0','0','0','1245780','0','0','Blackwing Spellbinder - spawned with the three drakes\' encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1245980','12459','10469132','11','0','100','1','0','0','0','0','1245980','0','0','Blackwing Warlock - spawned with the three drakes\' encounter done: gone for a week');
DELETE FROM `creature_ai_events` WHERE `id`='1246001';
DELETE FROM `creature_ai_events` WHERE `id`='1246002';
DELETE FROM `creature_ai_events` WHERE `id`='1246003';
DELETE FROM `creature_ai_events` WHERE `id`='1246004';
DELETE FROM `creature_ai_events` WHERE `id`='1246005';
DELETE FROM `creature_ai_events` WHERE `id`='1246006';
DELETE FROM `creature_ai_events` WHERE `id`='1246007';
DELETE FROM `creature_ai_events` WHERE `id`='1246008';
DELETE FROM `creature_ai_events` WHERE `id`='1246009';
DELETE FROM `creature_ai_events` WHERE `id`='1246010';
DELETE FROM `creature_ai_events` WHERE `id`='1246011';
DELETE FROM `creature_ai_events` WHERE `id`='1246012';
DELETE FROM `creature_ai_events` WHERE `id`='1246013';
DELETE FROM `creature_ai_events` WHERE `id`='1246014';
DELETE FROM `creature_ai_events` WHERE `id`='1246015';
DELETE FROM `creature_ai_events` WHERE `id`='1246016';
DELETE FROM `creature_ai_events` WHERE `id`='1246017';
DELETE FROM `creature_ai_events` WHERE `id`='1246018';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246051','12460','0','11','0','100','1','0','0','0','0','1246051','0','0','Death Talon Wyrmguard - spawned: its brood power and vulnerability drawn (one in five each)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246052','12460','0','1','0','100','129','100','100','100','100','1246052','0','0','Death Talon Wyrmguard - every 100 ms out of a fight: a brood power or vulnerability aura gone is put back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246053','12460','0','0','0','100','9','5000','9000','5000','9000','1246053','0','0','Death Talon Wyrmguard - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246054','12460','0','0','0','100','9','8000','8000','8000','14000','1246054','0','0','Death Talon Wyrmguard - War Stomp');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246055','12460','0','4','0','100','0','0','0','0','0','1246055','0','0','Death Talon Wyrmguard - aggro: calls for help');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246056','12460','0','0','0','100','129','100','100','100','100','1246056','0','0','Death Talon Wyrmguard - every 100 ms in a fight: a brood power or vulnerability aura gone is put back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246080','12460','10469132','11','0','100','1','0','0','0','0','1246080','0','0','Death Talon Wyrmguard - spawned with the three drakes\' encounter done: gone for a week');
DELETE FROM `creature_ai_events` WHERE `id`='1246101';
DELETE FROM `creature_ai_events` WHERE `id`='1246102';
DELETE FROM `creature_ai_events` WHERE `id`='1246103';
DELETE FROM `creature_ai_events` WHERE `id`='1246104';
DELETE FROM `creature_ai_events` WHERE `id`='1246105';
DELETE FROM `creature_ai_events` WHERE `id`='1246106';
DELETE FROM `creature_ai_events` WHERE `id`='1246107';
DELETE FROM `creature_ai_events` WHERE `id`='1246108';
DELETE FROM `creature_ai_events` WHERE `id`='1246109';
DELETE FROM `creature_ai_events` WHERE `id`='1246110';
DELETE FROM `creature_ai_events` WHERE `id`='1246111';
DELETE FROM `creature_ai_events` WHERE `id`='1246112';
DELETE FROM `creature_ai_events` WHERE `id`='1246113';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246151','12461','0','11','0','100','1','0','0','0','0','1246151','0','0','Death Talon Overseer - spawned: its brood power and vulnerability drawn (one in five each)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246152','12461','0','1','0','100','129','100','100','100','100','1246152','0','0','Death Talon Overseer - every 100 ms out of a fight: a brood power or vulnerability aura gone is put back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246153','12461','0','0','0','100','9','5000','9000','5000','9000','1246153','0','0','Death Talon Overseer - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246154','12461','0','0','0','100','9','8000','8000','10000','10000','1246154','0','0','Death Talon Overseer - Fire Blast at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246156','12461','0','0','0','100','129','100','100','100','100','1246156','0','0','Death Talon Overseer - every 100 ms in a fight: a brood power or vulnerability aura gone is put back');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246180','12461','10469132','11','0','100','1','0','0','0','0','1246180','0','0','Death Talon Overseer - spawned with the three drakes\' encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246380','12463','3704','11','0','100','1','0','0','0','0','1246380','0','0','Death Talon Flamescale - spawned with Lashlayer\'s encounter done: gone for a week');
DELETE FROM `creature_ai_events` WHERE `id`='1246401';
DELETE FROM `creature_ai_events` WHERE `id`='1246402';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246411','12464','0','0','0','100','9','15000','15000','15000','15000','1246411','0','0','Death Talon Seether - Frenzy, with its emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246412','12464','409407','38','0','100','137','0','0','8000','12000','1246412','0','0','Death Talon Seether - Flame Buffet, 5-10 s after engaging, then every 8-12 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246413','12464','10469504','0','0','100','129','100','100','100','100','1246413','0','0','Death Talon Seether - every 100 ms: his victim in melee reach for the first time, engaged');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246414','12464','0','11','0','100','1','0','0','0','0','1246414','0','0','Death Talon Seether - spawned: not engaged');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246415','12464','0','7','0','100','0','0','0','0','0','1246415','0','0','Death Talon Seether - evading: not engaged');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246480','12464','3704','11','0','100','1','0','0','0','0','1246480','0','0','Death Talon Seether - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246580','12465','3704','11','0','100','1','0','0','0','0','1246580','0','0','Death Talon Wyrmkin - spawned with Lashlayer\'s encounter done: gone for a week');
DELETE FROM `creature_ai_events` WHERE `id`='1246701';
DELETE FROM `creature_ai_events` WHERE `id`='1246702';
DELETE FROM `creature_ai_events` WHERE `id`='1246703';
DELETE FROM `creature_ai_events` WHERE `id`='1246704';
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246711','12467','0','11','0','100','1','0','0','0','0','1246711','0','0','Death Talon Captain - at rest: his Aura of Flames, his pack\'s taken away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246712','12467','0','7','0','100','0','0','0','0','0','1246712','0','0','Death Talon Captain - at rest: his Aura of Flames, his pack\'s taken away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246713','12467','0','6','0','100','0','0','0','0','0','1246713','0','0','Death Talon Captain - dead: his pack\'s Aura of Flames taken away');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246714','12467','0','4','0','100','0','0','0','0','0','1246714','0','0','Death Talon Captain - aggro: his Aura of Flames kept, Commanding Shout');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246715','12467','0','10','0','100','1','1537','29','1000','1000','1246715','0','0','Death Talon Captain - a player within 29 yd: the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246716','12467','0','0','0','100','129','100','100','100','100','1246716','0','0','Death Talon Captain - every second: the Aura of Flames on his pack within 15 yd');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246721','12467','0','0','0','100','9','4000','8000','4000','8000','1246721','0','0','Death Talon Captain - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246722','12467','0','0','0','100','9','12000','25000','12000','25000','1246722','0','0','Death Talon Captain - Commanding Shout');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246723','12467','0','0','0','100','9','6000','6000','15000','15000','1246723','0','0','Death Talon Captain - Mark of Flames at a random attacker');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246724','12467','0','0','0','100','1','10000','10000','20000','20000','1246724','0','0','Death Talon Captain - Mark of Detonation, a random attacker on itself');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246780','12467','3704','11','0','100','1','0','0','0','0','1246780','0','0','Death Talon Captain - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1246880','12468','3704','11','0','100','1','0','0','0','0','1246880','0','0','Death Talon Hatcher - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1255750','12557','0','4','0','100','0','0','0','0','0','1255750','0','0','Grethok the Controller - aggro: the encounter in progress (0) if not started, Razorgore pulled in');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1255780','12557','532000','11','0','100','1','0','0','0','0','1255780','0','0','Grethok the Controller - spawned with Razorgore\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302001','13020','0','11','0','100','1','0','0','0','0','1302001','0','0','Vaelastrasz - spawned: 30% health, his intro mark when created after the room\'s event, at rest 2 s on');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302002','13020','0','7','0','100','0','0','0','0','0','1302002','0','0','Vaelastrasz - evading: 30% health');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302003','13020','0','21','0','100','0','0','0','0','0','1302003','0','0','Vaelastrasz - home: failed (1), hostile and standing, no gossip');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302004','13020','10469115','1','0','100','129','100','100','100','100','1302004','0','0','Vaelastrasz - the room\'s event done: Nefarius\'s intro, once');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302011','13020','0','4','0','100','0','0','0','0','0','1302011','0','0','Vaelastrasz - aggro: in progress (1), Essence of the Red, the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302012','13020','0','6','0','100','0','0','0','0','0','1302012','0','0','Vaelastrasz - dead: done (1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302013','13020','0','5','0','20','1','0','0','0','0','1302013','0','0','Vaelastrasz - a player killed: his line, one time in five');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302014','13020','0','2','0','100','0','14','0','0','0','1302014','0','0','Vaelastrasz - under 15% health: his line');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302021','13020','0','0','0','100','9','6000','6000','5000','10000','1302021','0','0','Vaelastrasz - Cleave');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302022','13020','0','0','0','100','9','8000','8000','5000','10000','1302022','0','0','Vaelastrasz - Flame Breath');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302023','13020','0','0','0','100','9','4000','4000','2000','2000','1302023','0','0','Vaelastrasz - Fire Nova');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302024','13020','0','0','0','100','9','8000','8000','4000','6000','1302024','0','0','Vaelastrasz - Tail Sweep');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302025','13020','0','0','0','100','1','15000','15000','15000','15000','1302025','0','0','Vaelastrasz - Burning Adrenaline, a random mana user of his threat list on itself');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302026','13020','0','0','0','100','9','45000','45000','45000','45000','1302026','0','0','Vaelastrasz - Burning Adrenaline, the tank on itself (retried till it takes)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1302080','13020','532001','11','0','100','1','0','0','0','0','1302080','0','0','Vaelastrasz the Corrupt - spawned with his encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399680','13996','10469132','11','0','100','1','0','0','0','0','1399680','0','0','Blackwing Technician - spawned with the three drakes\' encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399681','13996','469137','11','0','100','1','0','0','0','0','1399681','0','0','Blackwing Technician - spawned in Vaelastrasz\'s room, its event done: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399682','13996','469139','11','0','100','1','0','0','0','0','1399682','0','0','Blackwing Technician - spawned: its work emote, 1 or 3 s on');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399683','13996','531612','7','0','100','0','0','0','0','0','1399683','0','0','Blackwing Technician - evading: its work emote, 1 or 3 s on');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399684','13996','469141','11','0','100','1','0','0','0','0','1399684','0','0','Blackwing Technician - spawned in Vaelastrasz\'s room before Razorgore is done: not attackable');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399685','13996','469509','0','0','100','129','100','100','100','100','1399685','0','0','Blackwing Technician - every 100 ms in sight of its victim: the bottle if due, else the bomb');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399688','13996','43001','4','0','100','0','0','0','0','0','1399688','0','0','Blackwing Technician - aggro: joins the instance threat pool 1, the bottle due in 2 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399689','13996','43001','7','0','100','0','0','0','0','0','1399689','0','0','Blackwing Technician - evading: leaves the pool');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399690','13996','43001','6','0','100','0','0','0','0','0','1399690','0','0','Blackwing Technician - dead: leaves the pool');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399691','13996','0','38','0','100','128','0','0','0','0','1399691','0','0','Blackwing Technician - the bottle is due (1 = 1)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399692','13996','469136','11','0','100','1','0','0','0','0','1399692','0','0','Blackwing Technician - spawned below z 420 (Vaelastrasz\'s room): marked, no aggro by sight, its z watched');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1399693','13996','0','38','0','100','129','0','0','1','1','1399693','0','0','Blackwing Technician - every update, a Vael-room one at z 430 or above: gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402001','14020','48004','11','0','100','1','0','0','0','0','1402001','0','0','Chromaggus - spawned with no pair of breaths yet: the draw, kept by the instance');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402002','14020','0','11','0','100','1','0','0','0','0','1402002','0','0','Chromaggus - spawned: asleep, then by the side door; not engaged, the clock at 0');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402003','14020','0','7','0','100','0','0','0','0','0','1402003','0','0','Chromaggus - evades: the mutated die, the marks and the clock off, the door-state flags');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402010','14020','309010','0','0','100','9','30000','30000','60000','60000','1402010','0','0','Chromaggus - first breath Incinerate: 30 s, then every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402011','14020','509123','0','0','100','9','30000','30000','60000','60000','1402011','0','0','Chromaggus - first breath Time Lapse: 30 s, then every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402012','14020','533112','0','0','100','9','30000','30000','60000','60000','1402012','0','0','Chromaggus - first breath Corrosive Acid: 30 s, then every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402013','14020','509125','0','0','100','9','30000','30000','60000','60000','1402013','0','0','Chromaggus - first breath Ignite Flesh: 30 s, then every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402014','14020','509126','0','0','100','9','30000','30000','60000','60000','1402014','0','0','Chromaggus - first breath Frost Burn: 30 s, then every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402015','14020','14351','0','0','100','9','60000','60000','60000','60000','1402015','0','0','Chromaggus - second breath Incinerate: every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402016','14020','48007','0','0','100','9','60000','60000','60000','60000','1402016','0','0','Chromaggus - second breath Time Lapse: every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402017','14020','48008','0','0','100','9','60000','60000','60000','60000','1402017','0','0','Chromaggus - second breath Corrosive Acid: every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402018','14020','48009','0','0','100','9','60000','60000','60000','60000','1402018','0','0','Chromaggus - second breath Ignite Flesh: every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402019','14020','469210','0','0','100','9','60000','60000','60000','60000','1402019','0','0','Chromaggus - second breath Frost Burn: every 60 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402020','14020','0','0','0','100','9','0','0','20000','20000','1402020','0','0','Chromaggus - a school vulnerability at the pull, then every 20 s');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402021','14020','0','0','0','100','9','15000','15000','15000','15000','1402021','0','0','Chromaggus - Frenzy, with its emote');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402022','14020','0','2','0','100','8','19','0','0','0','1402022','0','0','Chromaggus - under 20% health: Enrage, retried till it takes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402023','14020','0','0','0','100','1','7500','7500','7500','7500','1402023','0','0','Chromaggus - an affliction kind every 7.5 s: 11 to 15 passes');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402024','14020','469231','10','0','100','1','1537','60','1000','1000','1402024','0','0','Chromaggus - engaged once, a player within 54 yd on the ground plane: the attack');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402025','14020','16000001','1','0','100','129','100','100','100','100','1402025','0','0','Chromaggus - not engaged yet, every 100 ms: the door and the lever clock');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402026','14020','0','29','0','100','1','9','0','0','0','1402026','0','0','Chromaggus - point 0 reached: on to the other room');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402027','14020','0','29','0','100','1','9','1','0','0','1402027','0','0','Chromaggus - point 1 reached: back to the lever spot');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402028','14020','0','29','0','100','1','9','2','0','0','1402028','0','0','Chromaggus - point 2 reached: home, the encounter failed (6)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402091','14020','0','4','0','100','0','0','0','0','0','1402091','0','0','Chromaggus - aggro: in progress (6)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402092','14020','0','21','0','100','0','0','0','0','0','1402092','0','0','Chromaggus - home: failed (6)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402093','14020','0','6','0','100','0','0','0','0','0','1402093','0','0','Chromaggus - dead: done (6), his exit door open');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402280','14022','3704','11','0','100','1','0','0','0','0','1402280','0','0','Corrupted Red Whelp - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402281','14022','309310','11','0','100','1','0','0','0','0','1402281','0','0','Corrupted Red Whelp - spawned while Lashlayer is in progress: gone till it respawns');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402282','14022','0','11','0','100','1','0','0','0','0','1402282','0','0','Corrupted Red Whelp - spawned: one of the four colours, with its immunity');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402283','14022','0','7','0','100','0','0','0','0','0','1402283','0','0','Corrupted Red Whelp - evading: the immunity of the colour it now is');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402380','14023','3704','11','0','100','1','0','0','0','0','1402380','0','0','Corrupted Green Whelp - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402381','14023','309310','11','0','100','1','0','0','0','0','1402381','0','0','Corrupted Green Whelp - spawned while Lashlayer is in progress: gone till it respawns');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402382','14023','0','11','0','100','1','0','0','0','0','1402382','0','0','Corrupted Green Whelp - spawned: one of the four colours, with its immunity');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402383','14023','0','7','0','100','0','0','0','0','0','1402383','0','0','Corrupted Green Whelp - evading: the immunity of the colour it now is');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402480','14024','3704','11','0','100','1','0','0','0','0','1402480','0','0','Corrupted Blue Whelp - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402481','14024','309310','11','0','100','1','0','0','0','0','1402481','0','0','Corrupted Blue Whelp - spawned while Lashlayer is in progress: gone till it respawns');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402482','14024','0','11','0','100','1','0','0','0','0','1402482','0','0','Corrupted Blue Whelp - spawned: one of the four colours, with its immunity');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402483','14024','0','7','0','100','0','0','0','0','0','1402483','0','0','Corrupted Blue Whelp - evading: the immunity of the colour it now is');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402580','14025','3704','11','0','100','1','0','0','0','0','1402580','0','0','Corrupted Bronze Whelp - spawned with Lashlayer\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402581','14025','309310','11','0','100','1','0','0','0','0','1402581','0','0','Corrupted Bronze Whelp - spawned while Lashlayer is in progress: gone till it respawns');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402582','14025','0','11','0','100','1','0','0','0','0','1402582','0','0','Corrupted Bronze Whelp - spawned: one of the four colours, with its immunity');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1402583','14025','0','7','0','100','0','0','0','0','0','1402583','0','0','Corrupted Bronze Whelp - evading: the immunity of the colour it now is');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1426185','14261','43001','6','0','100','0','0','0','0','0','1426185','0','0','blue Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1426285','14262','43001','6','0','100','0','0','0','0','0','1426285','0','0','green Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1426385','14263','43001','6','0','100','0','0','0','0','0','1426385','0','0','bronze Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1426485','14264','43001','6','0','100','0','0','0','0','0','1426485','0','0','red Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1426585','14265','43001','6','0','100','0','0','0','0','0','1426585','0','0','black Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1430285','14302','43001','6','0','100','0','0','0','0','0','1430285','0','0','Chromatic Drakonid - dead: one more killed, on Victor Nefarius');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445301','14453','0','38','0','100','129','0','0','100','100','1445301','0','0','Orb trigger - every 100 ms: the fight begun (0 = 1), once');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445302','14453','0','38','0','100','129','0','0','15000','15000','1445302','0','0','Orb trigger - every 15 s from the first 45 s: a wave of four add pops');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445303','14453','0','38','0','100','129','0','0','100','100','1445303','0','0','Orb trigger - every 100 ms: Razorgore possessed, the possession loop');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445304','14453','0','11','0','100','1','0','0','0','0','1445304','0','0','Orb trigger - spawned: no chase, no blows (the C++ trigger never swings)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445650','14456','0','4','0','100','0','0','0','0','0','1445650','0','0','Blackwing Guardsman - aggro: the encounter in progress (0) if not started, Razorgore pulled in');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1445680','14456','532000','11','0','100','1','0','0','0','0','1445680','0','0','Blackwing Guardsman - spawned with Razorgore\'s encounter done: gone for a week');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460101','14601','0','0','0','100','9','16000','16000','16000','16000','1460101','0','0','Ebonroc - Shadow Flame');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460102','14601','0','0','0','100','9','30000','30000','30000','30000','1460102','0','0','Ebonroc - Wing Buffet');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460103','14601','11000085','36','0','100','1','23339','0','0','0','1460103','0','0','Ebonroc - Wing Buffet hit a player: his threat halved');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460104','14601','0','0','0','100','9','8000','8000','8000','8000','1460104','0','0','Ebonroc - Shadow of Ebonroc');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460106','14601','0','11','0','100','1','0','0','0','0','1460106','0','0','Ebonroc - spawned: Thrash on one swing in three');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460191','14601','0','4','0','100','0','0','0','0','0','1460191','0','0','Ebonroc - aggro: in progress (4), the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460192','14601','0','21','0','100','0','0','0','0','0','1460192','0','0','Ebonroc - home: failed (4)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1460193','14601','0','6','0','100','0','0','0','0','0','1460193','0','0','Ebonroc - dead: done (4)');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466201','14662','43001','11','0','100','1','0','0','0','0','1466201','0','0','Corrupted totem 14662 - spawned: rooted and avoiding');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466202','14662','43001','4','0','100','0','0','0','0','0','1466202','0','0','Corrupted totem 14662 - aggro: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466203','14662','43001','0','0','100','0','100','100','0','0','1466203','0','0','Corrupted Fire Nova Totem - in the fight: Fire Nova, gone');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466301','14663','43001','11','0','100','1','0','0','0','0','1466301','0','0','Corrupted totem 14663 - spawned: rooted and avoiding');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466302','14663','43001','4','0','100','0','0','0','0','0','1466302','0','0','Corrupted totem 14663 - aggro: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466303','14663','43001','0','0','100','1','1000','1000','1000','1000','1466303','0','0','Corrupted Stoneskin Totem - every second in the fight: Stoneskin on the creatures within 40 yd, off beyond');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466304','14663','43001','6','0','100','0','0','0','0','0','1466304','0','0','Corrupted Stoneskin Totem - dead: Stoneskin off every creature near');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466401','14664','43001','11','0','100','1','0','0','0','0','1466401','0','0','Corrupted totem 14664 - spawned: rooted and avoiding');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466402','14664','43001','4','0','100','0','0','0','0','0','1466402','0','0','Corrupted totem 14664 - aggro: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466403','14664','43001','0','0','100','1','1000','1000','1000','1000','1466403','0','0','Corrupted Healing Stream Totem - every second in the fight: Healing Stream on the creatures within 40 yd, off beyond');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466404','14664','43001','6','0','100','0','0','0','0','0','1466404','0','0','Corrupted Healing Stream Totem - dead: Healing Stream off every creature near');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466601','14666','43001','11','0','100','1','0','0','0','0','1466601','0','0','Corrupted totem 14666 - spawned: rooted and avoiding');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466602','14666','43001','4','0','100','0','0','0','0','0','1466602','0','0','Corrupted totem 14666 - aggro: the zone into the fight');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466603','14666','43001','0','0','100','1','1000','1000','1000','1000','1466603','0','0','Corrupted Windfury Totem - every second in the fight: Windfury on the creatures within 40 yd, off beyond');
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
('1466604','14666','43001','6','0','100','0','0','0','0','0','1466604','0','0','Corrupted Windfury Totem - dead: Windfury off every creature near');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016201','0','0','22','35','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - friendly'),
('1016201','0','1','28','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - sitting'),
('1016201','0','2','4','147','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - gossip'),
('1016201','0','3','39','4690170','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Victor Nefarius - phase 0'),
('1016201','0','4','114','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - no drake killed (3 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016202','0','0','39','4690191','4690196','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Lord Victor Nefarius - the first drake kind: one in five bronze, else one of the other four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016203';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016203','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016204';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016204','0','0','115','1016260','17','0','0','0','0','0','0','0','0','2','1','0','0','0','0','0','the Scepter run - the clock from slot 17'),
('1016204','0','1','115','1016261','1','0','0','0','0','0','0','0','0','0','1','0','0','0','0','0','the Scepter run - the clock kept every update');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016210';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016210','0','0','37','7','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - in progress'),
('1016210','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the zone into the fight'),
('1016210','0','2','80','1','0','0','0','232298','0','14','0','0','0','0','0','0','0','0','0','0','Nefarian\'s door shut');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016211';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016211','0','0','22','35','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - friendly'),
('1016211','0','1','4','46','33554432','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - selectable'),
('1016211','0','2','37','7','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - failed'),
('1016211','0','3','80','0','0','0','0','232298','0','14','0','0','0','0','0','0','0','0','0','0','Nefarian\'s door open'),
('1016211','0','4','68','4690199','0','179804','250','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the drakonid bones within 250 yd gone'),
('1016211','0','5','115','1016260','17','0','0','0','0','0','0','0','0','1','0','0','0','0','0','229241','Lord Victor Nefarius - the Scepter clock kept (17)'),
('1016211','0','6','100','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - back in 10 s'),
('1016211','0','7','18','0','10','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - gone, back in 10 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016220';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016220','0','0','10','14263','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','229216','bronze drakonid - at the opening, joining the fight'),
('1016220','0','1','10','14263','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','229217','bronze drakonid - at the opening, joining the fight'),
('1016220','0','2','10','14261','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','469251','blue drakonid - at the opening, joining the fight'),
('1016220','0','3','10','14261','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','429070','blue drakonid - at the opening, joining the fight'),
('1016220','0','4','10','14264','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','289318','red drakonid - at the opening, joining the fight'),
('1016220','0','5','10','14264','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','429072','red drakonid - at the opening, joining the fight'),
('1016220','0','6','10','14262','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','469255','green drakonid - at the opening, joining the fight'),
('1016220','0','7','10','14262','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','429074','green drakonid - at the opening, joining the fight'),
('1016220','0','8','10','14265','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','329123','black drakonid - at the opening, joining the fight'),
('1016220','0','9','10','14265','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','429076','black drakonid - at the opening, joining the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016221';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016221','0','0','10','14302','10000','0','0','0','0','4','16','0','4690200','-1','4','-7599.31982421875','-1191.719970703125','475.5450134277344','5','0','Chromatic Drakonid - at the opening, joining the fight'),
('1016221','0','1','10','14302','10000','0','0','0','0','4','16','0','4690200','-1','4','-7526.27001953125','-1135.0400390625','473.44500732421875','5','0','Chromatic Drakonid - at the opening, joining the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016229';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016229','0','0','107','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the scratch slot 0 cleared'),
('1016229','0','1','107','0','0','0','0','1','0','131','16','0','0','0','0','0','0','0','0','469263','Lord Victor Nefarius - a player still charmed copied to slot 0'),
('1016229','0','2','98','3','1','0','0','1','0','131','16','0','0','0','0','0','0','0','0','469261','Lord Victor Nefarius - the threat on a charmed player without Shadow Command set back (slot 1)'),
('1016229','0','3','39','4690904','0','0','0','1','0','131','16','100','0','0','0','0','0','0','0','469261','Lord Victor Nefarius - rooted again after a give-back'),
('1016229','0','4','107','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the charmed slot 1 cleared'),
('1016229','0','5','107','1','0','0','0','0','0','131','16','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the player still charmed back in slot 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016230';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016230','0','0','15','22677','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Shadow Bolt');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016231';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016231','0','0','15','22665','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Shadow Bolt Volley');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016232';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016232','0','0','15','22678','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Fear');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016233';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016233','0','0','15','22666','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Silence');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016234';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016234','0','0','107','1','0','0','0','0','0','5','24','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - a random one but the top remembered (slot 1)'),
('1016234','0','1','98','0','1','0','0','1','0','131','16','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - its threat kept (slot 1)'),
('1016234','0','2','15','22667','32','0','0','1','0','131','24','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - Shadow Command');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016240';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016240','0','0','39','4690216','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the smoke, then the jump');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016250';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016250','0','0','39','4690220','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the hand-off to Nefarian');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016251';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016251','0','0','39','4690217','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Victor Nefarius - phase 2');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016260';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016260','0','0','39','4690221','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','469266','Lord Victor Nefarius - the next taunt'),
('1016260','0','1','39','4690222','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','469267','Lord Victor Nefarius - the run failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016261';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016261','0','0','115','1016260','17','0','0','0','0','0','0','0','0','1','0','0','0','0','0','0','Lord Victor Nefarius - the clock left (17)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016262';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016262','0','0','39','4690224','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the Scepter run begins');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016263';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016263','0','0','39','4690224','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the Scepter run begins');
DELETE FROM `creature_ai_scripts` WHERE `id`='1016290';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016290','0','0','4','46','33554432','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - not selectable');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158301','0','0','37','7','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - failed'),
('1158301','0','1','33','0','0','0','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Victor Nefarius - evades'),
('1158301','0','2','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158302','0','0','0','1','0','0','0','0','0','0','0','9971','0','0','0','0','0','0','0','0','Nefarian - "Defeat... my... minions..."'),
('1158302','0','1','68','4690229','5','0','0','0','0','0','4','469291','0','0','0','0','0','0','0','0','Nefarian - a player with the Scepter quest incomplete'),
('1158302','0','2','39','4690230','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','the Scepter run - the result'),
('1158302','0','3','37','7','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - done'),
('1158302','0','4','80','0','0','0','0','232298','0','14','0','0','0','0','0','0','0','0','0','0','Nefarian\'s door open'),
('1158302','0','5','18','0','604800','0','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158303','0','0','0','1','0','0','0','0','0','0','0','9972','0','0','0','0','0','0','0','0','Nefarian - "I have prepared a special surprise for you..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158304','0','0','39','4690100','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Nefarian - the bones rise');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158305';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158305','0','0','114','2','511','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - nine classes free (2 = 511)'),
('1158305','0','1','151','10610','2','5','3','0','0','0','0','469285','0','0','0','0','0','0','0','0','Nefarian - Windfury Totem (10610) on himself one swing in five after the swing, with the totem aura on him'),
('1158305','0','2','113','4690228','100','100','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - stage 0, 100 ms on'),
('1158305','0','3','44','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - phase 2: the flight, no fight timer counts (nef:102 b_TransitionDone = false)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158310';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158310','0','0','68','4690254','5','0','0','0','0','0','4','10469465','0','0','0','0','0','0','0','0','Nefarian - every mage with the call');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158320';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158320','0','0','39','4690252','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Nefarian - a class call');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158322';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158322','0','0','15','22539','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Nefarian - Shadow Flame');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158323';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158323','0','0','15','22686','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Nefarian - Bellowing Roar');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158324';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158324','0','0','15','22687','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Nefarian - Veil of Shadow');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158325';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158325','0','0','15','20691','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Nefarian - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158326';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158326','0','0','15','23364','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Nefarian - Tail Lash');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158340';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158340','0','0','3','0','4692','0','2','0','0','0','0','2','0','0','0','-7495.9638671875','-1252.4019775390625','476.7950134277344','0','0','Nefarian - to the second point');
DELETE FROM `creature_ai_scripts` WHERE `id`='1158341';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1158341','0','0','113','4690226','100','100','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Nefarian - stage 1, 100 ms on');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198101','0','0','15','22539','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Flamegor - Shadow Flame');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198102','0','0','15','23339','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Flamegor - Wing Buffet');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198103','0','0','29','0','0','0','0','0','0','0','0','0','0','0','0','-50','0','0','0','0','Flamegor - the hit player\'s threat halved');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198106';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198106','0','0','151','3391','0','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','Flamegor - Thrash (3391) on himself, one roll in 3 per swing, before the swing');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198107';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198107','0','1','0','2','0','0','0','0','0','0','0','1191','0','0','0','0','0','0','0','0','Flamegor - "%s goes into a frenzy!"'),
('1198107','0','0','15','23342','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Flamegor - Frenzy, with its emote');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198191';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198191','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Flamegor - the zone into the fight'),
('1198191','0','0','37','5','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Flamegor - in progress');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198192';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198192','0','0','37','5','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Flamegor - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198193';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198193','0','0','37','5','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Flamegor - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198301','0','0','15','22539','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Firemaw - Shadow Flame');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198302','0','0','15','23339','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Firemaw - Wing Buffet');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198303','0','0','29','0','0','0','0','0','0','0','0','0','0','0','0','-50','0','0','0','0','Firemaw - the hit player\'s threat halved');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198304','0','0','15','23341','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Firemaw - Flame Buffet');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198306';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198306','0','0','151','3391','0','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','Firemaw - Thrash (3391) on himself, one roll in 3 per swing, before the swing');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198391';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198391','0','0','37','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firemaw - in progress'),
('1198391','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firemaw - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198392';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198392','0','0','37','3','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firemaw - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1198393';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1198393','0','0','37','3','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Firemaw - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201701';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201701','0','0','15','15284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201702';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201702','0','0','15','23331','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - Blast Wave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201703';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201703','0','0','15','24573','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - Mortal Strike');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201704';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201704','0','0','15','18670','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - Knock Away');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201705';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201705','0','0','29','0','0','0','0','0','0','0','0','0','0','0','0','-50','0','0','0','0','Broodlord Lashlayer - the hit player\'s threat halved');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201791';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201791','0','6','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - the zone'),
('1201791','0','5','0','1','0','0','0','0','0','0','0','469101','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his aggro line'),
('1201791','0','4','68','4690001','2','12461','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash asleep (12461)'),
('1201791','0','3','68','4690001','2','12457','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash asleep (12457)'),
('1201791','0','2','68','4690001','2','13996','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash asleep (13996)'),
('1201791','0','1','68','4690001','2','12459','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash asleep (12459)'),
('1201791','0','0','37','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - in progress');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201792';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201792','0','4','68','4690002','2','12461','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12461)'),
('1201792','0','3','68','4690002','2','12457','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12457)'),
('1201792','0','2','68','4690002','2','13996','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (13996)'),
('1201792','0','1','68','4690002','2','12459','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12459)'),
('1201792','0','0','37','2','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201793';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201793','0','4','68','4690002','2','12461','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12461)'),
('1201793','0','3','68','4690002','2','12457','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12457)'),
('1201793','0','2','68','4690002','2','13996','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (13996)'),
('1201793','0','1','68','4690002','2','12459','300','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his trash awake (12459)'),
('1201793','0','0','37','2','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - done'),
('1201793','0','5','80','0','0','0','0','232297','0','14','0','0','0','0','0','0','0','0','0','0','Broodlord Lashlayer - his door open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201794';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201794','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201795';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201795','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1201796';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1201796','0','0','114','0','3','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Broodlord - his z, in hundredths (0)'),
('1201796','0','1','33','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469199','Broodlord - evades (z 448.60 or under, down the ramp)'),
('1201796','0','2','0','1','0','0','0','0','0','0','0','469208','0','0','0','0','0','0','0','469199','Broodlord - the leash yell');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243501';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243501','0','0','37','0','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - done'),
('1243501','0','1','39','4690012','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Razorgore - the six bosses after him loaded'),
('1243501','0','2','80','0','0','0','0','232302','0','14','0','0','0','0','0','0','0','0','0','0','Razorgore - his exit door open'),
('1243501','0','3','80','0','0','0','0','232301','0','14','0','0','0','0','0','0','0','0','0','0','Razorgore - his entry door open'),
('1243501','0','4','68','4690016','2','13996','1000','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - the Vael room\'s technicians attackable again');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243502';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243502','0','0','37','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - in progress'),
('1243502','0','1','80','1','0','0','0','232301','0','14','0','0','0','0','0','0','0','0','0','0','Razorgore - his entry door shut'),
('1243502','0','2','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - the zone into the fight'),
('1243502','0','3','39','4690017','0','0','0','14453','250','10','18','100','0','0','0','0','0','0','0','0','Razorgore - the orb trigger\'s channel cleared'),
('1243502','0','4','68','4690018','2','12557','150','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - Grethok pulled into the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243503';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243503','0','0','37','0','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - failed'),
('1243503','0','1','80','0','0','0','0','232301','0','14','0','0','0','0','0','0','0','0','0','0','Razorgore - his entry door open'),
('1243503','0','2','39','4690020','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Razorgore - the initial situation'),
('1243503','0','3','39','4690022','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Razorgore - the 30 eggs back'),
('1243503','0','4','0','1','0','0','0','0','0','0','0','469205','0','0','0','0','0','0','0','0','Razorgore - "I\'m free! That device shall never torment me again!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243510';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243510','0','0','15','19632','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Razorgore - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243511';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243511','0','0','15','24375','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Razorgore - War Stomp');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243512';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243512','0','0','15','22425','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Razorgore - Arcane Volley (Fireball Volley)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243513';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243513','0','0','15','23023','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Razorgore - Conflagration');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243515';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243515','0','0','15','24776','2','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Razorgore - Summon Player at his victim');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243516';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243516','0','0','0','1','0','0','0','0','0','0','0','469206','0','0','0','0','0','0','0','0','Razorgore - "If I fall into the abyss, I\'ll take all of you mortals with me!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243517';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243517','0','0','39','4690021','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Razorgore - the initial situation, 5 s on');
DELETE FROM `creature_ai_scripts` WHERE `id`='1243518';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1243518','0','0','68','4690043','5','0','0','0','0','0','0','469182','0','0','0','0','0','0','0','0','Razorgore - every living player but a game master: Explosion'),
('1243518','0','1','37','0','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Razorgore - failed (0 = 2)'),
('1243518','0','2','39','4690053','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Razorgore - up again where he fell, 2 s on, then the initial situation and the eggs'),
('1243518','0','3','80','0','0','0','0','232301','0','14','0','0','0','0','0','0','0','0','0','0','Razorgore - dead before 30 eggs: his entry door open (inst:640-650)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1245780';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1245780','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Spellbinder - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1245980';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1245980','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Warlock - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246001';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246002';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246003';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246004';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246005';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246006';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246007';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246008';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246009';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246010';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246011';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246012';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246013';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246014';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246015';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246016';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246017';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246018';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246051';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246051','0','0','39','4690261','4690271','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Death Talon - the brood power: one in five the first, else one of the other four'),
('1246051','0','1','39','4690266','4690272','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Death Talon - the vulnerability: one in five the first, else one of the other four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246052';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246052','0','0','74','22285','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469476','Death Talon - the brood power 22285, if gone'),
('1246052','0','1','74','22287','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469479','Death Talon - the brood power 22287, if gone'),
('1246052','0','2','74','22286','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469482','Death Talon - the brood power 22286, if gone'),
('1246052','0','3','74','22283','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469485','Death Talon - the brood power 22283, if gone'),
('1246052','0','4','74','22288','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469488','Death Talon - the brood power 22288, if gone'),
('1246052','0','5','74','22277','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469490','Death Talon - the vulnerability 22277, if gone'),
('1246052','0','6','74','22278','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469493','Death Talon - the vulnerability 22278, if gone'),
('1246052','0','7','74','22279','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469496','Death Talon - the vulnerability 22279, if gone'),
('1246052','0','8','74','22280','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469499','Death Talon - the vulnerability 22280, if gone'),
('1246052','0','9','74','22281','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469502','Death Talon - the vulnerability 22281, if gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246053';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246053','0','0','15','15284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Death Talon Wyrmguard - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246054';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246054','0','0','15','24375','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Death Talon Wyrmguard - War Stomp');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246055';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246055','0','0','50','0','0','0','0','0','0','0','0','0','0','0','0','15','0','0','0','0','Death Talon Wyrmguard - calls for help');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246056';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246056','0','0','74','22285','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469476','Death Talon - the brood power 22285, if gone'),
('1246056','0','1','74','22287','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469479','Death Talon - the brood power 22287, if gone'),
('1246056','0','2','74','22286','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469482','Death Talon - the brood power 22286, if gone'),
('1246056','0','3','74','22283','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469485','Death Talon - the brood power 22283, if gone'),
('1246056','0','4','74','22288','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469488','Death Talon - the brood power 22288, if gone'),
('1246056','0','5','74','22277','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469490','Death Talon - the vulnerability 22277, if gone'),
('1246056','0','6','74','22278','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469493','Death Talon - the vulnerability 22278, if gone'),
('1246056','0','7','74','22279','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469496','Death Talon - the vulnerability 22279, if gone'),
('1246056','0','8','74','22280','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469499','Death Talon - the vulnerability 22280, if gone'),
('1246056','0','9','74','22281','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469502','Death Talon - the vulnerability 22281, if gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246080';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246080','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Wyrmguard - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246101';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246102';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246103';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246104';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246105';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246106';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246107';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246108';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246109';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246110';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246111';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246112';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246113';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246151';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246151','0','0','39','4690266','4690272','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Death Talon - the vulnerability: one in five the first, else one of the other four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246152';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246152','0','0','74','22277','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469490','Death Talon - the vulnerability 22277, if gone'),
('1246152','0','1','74','22278','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469493','Death Talon - the vulnerability 22278, if gone'),
('1246152','0','2','74','22279','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469496','Death Talon - the vulnerability 22279, if gone'),
('1246152','0','3','74','22280','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469499','Death Talon - the vulnerability 22280, if gone'),
('1246152','0','4','74','22281','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469502','Death Talon - the vulnerability 22281, if gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246153';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246153','0','0','15','15284','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Death Talon Overseer - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246154';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246154','0','0','15','20623','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Death Talon Overseer - Fire Blast at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246156';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246156','0','0','74','22277','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469490','Death Talon - the vulnerability 22277, if gone'),
('1246156','0','1','74','22278','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469493','Death Talon - the vulnerability 22278, if gone'),
('1246156','0','2','74','22279','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469496','Death Talon - the vulnerability 22279, if gone'),
('1246156','0','3','74','22280','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469499','Death Talon - the vulnerability 22280, if gone'),
('1246156','0','4','74','22281','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','10469502','Death Talon - the vulnerability 22281, if gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246180';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246180','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Overseer - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246380';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246380','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Flamescale - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246401';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246402';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246411';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246411','0','0','15','22428','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Death Talon Seether - Frenzy, with its emote'),
('1246411','0','1','0','2','0','0','0','0','0','0','0','7797','0','0','0','0','0','0','0','0','Death Talon Seether - "goes into a killing frenzy!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246412';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246412','0','0','15','22433','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Death Talon Seether - Flame Buffet');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246413';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246413','0','0','114','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Seether - engaged (0 = 1)'),
('1246413','0','1','115','1246412','5000','0','10000','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Seether - Flame Buffet armed (5-10 s)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246414';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246414','0','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Seether - not engaged (0 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246415';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246415','0','0','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Seether - not engaged (0 = 0)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246480';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246480','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Seether - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246580';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246580','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Wyrmkin - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246701';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246702';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246703';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246704';
DELETE FROM `creature_ai_scripts` WHERE `id`='1246711';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246711','0','0','15','22436','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - Aura of Flames'),
('1246711','0','1','68','4690004','2','12463','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12463)'),
('1246711','0','2','68','4690004','2','12465','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12465)'),
('1246711','0','3','68','4690004','2','12464','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12464)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246712';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246712','0','0','15','22436','32','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - Aura of Flames'),
('1246712','0','1','68','4690004','2','12463','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12463)'),
('1246712','0','2','68','4690004','2','12465','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12465)'),
('1246712','0','3','68','4690004','2','12464','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12464)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246713';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246713','0','0','68','4690004','2','12463','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12463)'),
('1246713','0','1','68','4690004','2','12465','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12465)'),
('1246713','0','2','68','4690004','2','12464','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames off (12464)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246714';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246714','0','0','74','22436','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469105','Death Talon Captain - Aura of Flames, if gone'),
('1246714','0','1','15','22440','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - Commanding Shout');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246715';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246715','0','0','26','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Captain - at the player seen');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246716';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246716','0','0','68','4690005','2','12463','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames by distance (12463)'),
('1246716','0','1','68','4690005','2','12465','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames by distance (12465)'),
('1246716','0','2','68','4690005','2','12464','50','0','0','0','4','0','0','0','0','0','0','0','0','0','Death Talon Captain - the pack\'s Aura of Flames by distance (12464)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246721';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246721','0','0','15','15496','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Death Talon Captain - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246722';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246722','0','0','15','22440','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','9028005','Death Talon Captain - Commanding Shout');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246723';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246723','0','0','15','25050','0','0','0','0','0','4','24','0','0','0','0','0','0','0','0','0','Death Talon Captain - Mark of Flames at a random attacker');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246724';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246724','0','0','15','22438','2','0','0','0','0','4','30','0','0','0','0','0','0','0','0','0','Death Talon Captain - Mark of Detonation (the attacker casts it on itself)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246780';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246780','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Captain - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1246880';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1246880','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Death Talon Hatcher - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1255750';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1255750','0','0','37','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','329002','Grethok the Controller - Razorgore in progress (0 = 1) if not started'),
('1255750','0','1','49','1','0','0','0','12435','250','10','18','0','0','0','0','0','0','0','0','0','Grethok the Controller - Razorgore into the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1255780';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1255780','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Grethok the Controller - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302001','0','0','94','30','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - 30% health'),
('1302001','0','1','114','2','1','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469194','Vaelastrasz - created after the room\'s event: no intro (2 = 1)'),
('1302001','0','2','114','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - created, not respawned again (3 = 1)'),
('1302001','0','3','39','4690006','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Vaelastrasz - at rest');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302002','0','0','94','30','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - 30% health');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302003','0','0','37','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - failed'),
('1302003','0','1','22','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - hostile'),
('1302003','0','2','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - up'),
('1302003','0','3','4','46','512','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - immune to creatures'),
('1302003','0','4','4','147','3','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - no gossip, no quest'),
('1302003','0','5','94','30','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - 30% health'),
('1302003','0','6','80','0','0','0','0','232302','0','14','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - Razorgore\'s exit door open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302004';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302004','0','0','39','4690008','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Vaelastrasz - Nefarius\'s intro'),
('1302004','0','1','114','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - the intro begun (2 = 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302011';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302011','0','0','37','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - in progress'),
('1302011','0','1','15','23513','0','0','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Vaelastrasz - Essence of the Red'),
('1302011','0','2','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - the zone into the fight'),
('1302011','0','3','80','1','0','0','0','232302','0','14','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - Razorgore\'s exit door shut');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302012';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302012','0','0','37','1','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - done'),
('1302012','0','1','80','0','0','0','0','232302','0','14','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - Razorgore\'s exit door open'),
('1302012','0','2','80','0','0','0','0','232300','0','14','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - his door open');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302013';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302013','0','0','0','1','0','0','0','0','0','0','0','469107','0','0','0','0','0','0','0','0','Vaelastrasz - "Forgive me, $n!..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302014';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302014','0','0','0','1','0','0','0','0','0','0','0','469108','0','0','0','0','0','0','0','0','Vaelastrasz - "Nefarius\' hate has made me stronger..."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302021';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302021','0','0','15','19983','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Vaelastrasz - Cleave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302022';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302022','0','0','15','23461','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Vaelastrasz - Flame Breath');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302023';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302023','0','0','15','23462','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Vaelastrasz - Fire Nova');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302024';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302024','0','0','15','15847','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Vaelastrasz - Tail Sweep');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302025';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302025','0','0','15','23620','2','0','0','0','21','136','22','0','0','0','0','0','0','0','0','469197','Vaelastrasz - Burning Adrenaline (a mana user without it casts it on itself)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302026';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302026','0','0','15','23620','2','0','0','0','0','1','14','0','0','0','0','0','0','0','0','469118','Vaelastrasz - Burning Adrenaline (the tank, without it, casts it on itself)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1302080';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302080','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz the Corrupt - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399680';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399680','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399681';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399681','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399682';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399682','0','0','39','4690013','4690014','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Blackwing Technician - its work emote, one of the two');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399683';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399683','0','0','39','4690013','4690014','0','0','0','0','0','0','50','50','0','0','0','0','0','0','0','Blackwing Technician - its work emote, one of the two');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399684';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399684','0','0','4','46','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - not attackable (spawning)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399685';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399685','0','0','15','22334','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','531603','Blackwing Technician - Bomb at its victim (the bottle not due)'),
('1399685','0','1','15','22335','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','531082','Blackwing Technician - Bottle of Poison (due; a failed cast or a not-due update ends the script here)'),
('1399685','0','2','114','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - the bottle not due (1 = 0)'),
('1399685','0','3','115','1399691','3500','0','6000','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - the next bottle due in 3.5-6 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399688';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399688','0','0','153','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - joins pool 1'),
('1399688','0','1','114','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - the bottle not due (1 = 0)'),
('1399688','0','2','115','1399691','2000','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - the bottle due in 2 s');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399689';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399689','0','0','153','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - leaves pool 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399690';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399690','0','0','153','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - leaves pool 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399691';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399691','0','0','114','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - the bottle due (1 = 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399692';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399692','0','0','114','2','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - a Vael-room one (2 = 1)'),
('1399692','0','1','112','0','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - no aggro by sight (its distance and call for help kept)'),
('1399692','0','2','115','1399693','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - its z read every update');
DELETE FROM `creature_ai_scripts` WHERE `id`='1399693';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1399693','0','0','114','0','3','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Technician - its z, in hundredths (0)'),
('1399693','0','1','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469507','Blackwing Technician - at z 430 or above: gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402001';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402001','0','0','39','4690119','4690124','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Chromaggus - the first breath: one in five Incinerate, else one of the other four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402002';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402002','0','0','4','46','33554946','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - not selectable, spawning, immune to creatures (chrom:87)'),
('1402002','0','1','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - not engaged once (0 = 0)'),
('1402002','0','2','114','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the lever clock at 0 (1 = 0)'),
('1402002','0','3','39','4690159','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Chromaggus - the door state of his flags');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402003';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402003','0','0','68','4690160','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the red and mutated marks off'),
('1402003','0','1','68','4690161','5','0','0','0','0','0','0','469234','0','0','0','0','0','0','0','0','Chromaggus - every player with the Chromatic Mutation dies (chrom:127-134)'),
('1402003','0','2','114','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the lever clock at 0 (1 = 0)'),
('1402003','0','3','39','4690159','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Chromaggus - the door state of his flags');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402010';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402010','0','0','15','23308','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Incinerate');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402011';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402011','0','0','15','23310','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Time Lapse');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402012';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402012','0','0','15','23313','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Corrosive Acid');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402013';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402013','0','0','15','23315','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Ignite Flesh');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402014';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402014','0','0','15','23187','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Frost Burn');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402015';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402015','0','0','15','23308','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Incinerate');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402016';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402016','0','0','15','23310','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Time Lapse');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402017';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402017','0','0','15','23313','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Corrosive Acid');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402018';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402018','0','0','15','23315','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Ignite Flesh');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402019';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402019','0','0','15','23187','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Frost Burn');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402020';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402020','0','0','14','22277','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the old vulnerability 22277 off'),
('1402020','0','1','14','22278','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the old vulnerability 22278 off'),
('1402020','0','2','14','22279','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the old vulnerability 22279 off'),
('1402020','0','3','14','22280','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the old vulnerability 22280 off'),
('1402020','0','4','14','22281','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the old vulnerability 22281 off'),
('1402020','0','5','114','2','31','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the pick pool, five bits (2 = 31)'),
('1402020','0','6','134','2','5','3','0','0','0','0','4','0','0','0','0','0','0','0','0','0','Chromaggus - one of the five schools (3 = the pick)'),
('1402020','0','7','15','22277','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','469192','Chromaggus - vulnerability 22277 on himself'),
('1402020','0','8','15','22278','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','533295','Chromaggus - vulnerability 22278 on himself'),
('1402020','0','9','15','22279','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','533296','Chromaggus - vulnerability 22279 on himself'),
('1402020','0','10','15','22280','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','533297','Chromaggus - vulnerability 22280 on himself'),
('1402020','0','11','15','22281','2','0','0','0','0','0','4','0','0','0','0','0','0','0','0','533298','Chromaggus - vulnerability 22281 on himself'),
('1402020','0','12','0','2','0','0','0','0','0','0','8','469209','0','0','0','0','0','0','0','469530','Chromaggus - "%s flinches as its skin shimmers."');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402021';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402021','0','0','15','23128','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Frenzy, with its emote'),
('1402021','0','1','0','2','0','0','0','0','0','0','0','7797','0','0','0','0','0','0','0','0','Chromaggus - "%s goes into a killing frenzy!"');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402022';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402022','0','0','15','28747','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Chromaggus - Enrage');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402023';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402023','0','0','39','4690131','4690156','0','0','0','0','0','0','20','80','0','0','0','0','0','0','0','Chromaggus - one in five blue, else one of the other four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402024';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402024','0','0','26','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - at the player seen');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402025';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402025','0','0','39','4690163','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Chromaggus - the door and the clock');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402026';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402026','0','0','3','0','0','0','2','0','0','0','0','1','0','0','0','-7379.22314453125','-1002.1121826171875','477.0401916503906','3.766200065612793','0','Chromaggus - to point 1');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402027';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402027','0','0','3','0','0','0','2','0','0','0','0','2','0','0','0','-7484.609375','-1075.6781005859375','477.1446228027344','0.6161720156669617','0','Chromaggus - to point 2');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402028';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402028','0','0','37','6','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - failed (the JustReachedHome the C++ gets at home)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402091';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402091','0','0','37','6','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - in progress'),
('1402091','0','1','4','46','33554946','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - awake'),
('1402091','0','2','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402092';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402092','0','0','37','6','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402093';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402093','0','0','37','6','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - done'),
('1402093','0','1','80','0','0','0','0','232299','0','14','0','0','0','0','0','0','0','0','0','0','Chromaggus - his exit door open'),
('1402093','0','2','68','4690160','5','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Chromaggus - dead: the marks off, no heal is retried');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402280';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402280','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Red Whelp - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402281';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402281','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Red Whelp - gone, its own respawn time');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402282';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402282','0','0','39','4690282','4690283','4690284','4690285','0','0','0','1024','0','0','0','0','0','0','0','0','0','Corrupted Red Whelp - the colour, one of four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402283';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402283','0','0','74','7942','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469517','Corrupted Red Whelp - the immunity 7942 again (it is 14022)'),
('1402283','0','1','74','7941','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469518','Corrupted Red Whelp - the immunity 7941 again (it is 14023)'),
('1402283','0','2','74','7940','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469519','Corrupted Red Whelp - the immunity 7940 again (it is 14024)'),
('1402283','0','3','74','33020','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469520','Corrupted Red Whelp - the immunity 33020 again (it is 14025)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402380';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402380','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Green Whelp - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402381';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402381','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Green Whelp - gone, its own respawn time');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402382';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402382','0','0','39','4690282','4690283','4690284','4690285','0','0','0','1024','0','0','0','0','0','0','0','0','0','Corrupted Green Whelp - the colour, one of four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402383';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402383','0','0','74','7942','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469517','Corrupted Green Whelp - the immunity 7942 again (it is 14022)'),
('1402383','0','1','74','7941','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469518','Corrupted Green Whelp - the immunity 7941 again (it is 14023)'),
('1402383','0','2','74','7940','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469519','Corrupted Green Whelp - the immunity 7940 again (it is 14024)'),
('1402383','0','3','74','33020','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469520','Corrupted Green Whelp - the immunity 33020 again (it is 14025)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402480';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402480','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Blue Whelp - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402481';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402481','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Blue Whelp - gone, its own respawn time');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402482';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402482','0','0','39','4690282','4690283','4690284','4690285','0','0','0','1024','0','0','0','0','0','0','0','0','0','Corrupted Blue Whelp - the colour, one of four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402483';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402483','0','0','74','7942','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469517','Corrupted Blue Whelp - the immunity 7942 again (it is 14022)'),
('1402483','0','1','74','7941','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469518','Corrupted Blue Whelp - the immunity 7941 again (it is 14023)'),
('1402483','0','2','74','7940','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469519','Corrupted Blue Whelp - the immunity 7940 again (it is 14024)'),
('1402483','0','3','74','33020','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469520','Corrupted Blue Whelp - the immunity 33020 again (it is 14025)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402580';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402580','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Bronze Whelp - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402581';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402581','0','0','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Bronze Whelp - gone, its own respawn time');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402582';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402582','0','0','39','4690282','4690283','4690284','4690285','0','0','0','1024','0','0','0','0','0','0','0','0','0','Corrupted Bronze Whelp - the colour, one of four');
DELETE FROM `creature_ai_scripts` WHERE `id`='1402583';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1402583','0','0','74','7942','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469517','Corrupted Bronze Whelp - the immunity 7942 again (it is 14022)'),
('1402583','0','1','74','7941','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469518','Corrupted Bronze Whelp - the immunity 7941 again (it is 14023)'),
('1402583','0','2','74','7940','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469519','Corrupted Bronze Whelp - the immunity 7940 again (it is 14024)'),
('1402583','0','3','74','33020','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','469520','Corrupted Bronze Whelp - the immunity 33020 again (it is 14025)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1426185';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1426185','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1426285';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1426285','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1426385';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1426385','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1426485';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1426485','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1426585';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1426585','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1430285';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1430285','0','0','114','3','1','1','0','0','0','132','18','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - one more drake killed (3 + 1)');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445301','0','0','39','4690033','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','10469161','Orb trigger - the fight begun: the zone, the guards and Grethok, the first wave');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445302','0','0','39','4690054','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','10469162','Orb trigger - a wave: the first add pop');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445303','0','0','39','4690035','0','0','0','12435','250','10','16','100','0','0','0','0','0','0','0','469158','Orb trigger - the possession loop, with Razorgore as target');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445304','0','0','43','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Orb trigger - combat movement off'),
('1445304','0','1','42','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Orb trigger - melee off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445650';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445650','0','0','37','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','329002','Blackwing Guardsman - Razorgore in progress (0 = 1) if not started'),
('1445650','0','1','49','1','0','0','0','12435','250','10','18','0','0','0','0','0','0','0','0','0','Blackwing Guardsman - Razorgore into the zone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1445680';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1445680','0','0','18','0','604800','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Blackwing Guardsman - gone, for a week');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460101';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460101','0','0','15','22539','0','0','0','0','0','0','12','0','0','0','0','0','0','0','0','0','Ebonroc - Shadow Flame');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460102';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460102','0','0','15','23339','0','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ebonroc - Wing Buffet');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460103';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460103','0','0','29','0','0','0','0','0','0','0','0','0','0','0','0','-50','0','0','0','0','Ebonroc - the hit player\'s threat halved');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460104';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460104','0','0','15','23340','32','0','0','0','0','1','8','0','0','0','0','0','0','0','0','0','Ebonroc - Shadow of Ebonroc');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460106';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460106','0','0','151','3391','0','3','1','0','0','0','0','0','0','0','0','0','0','0','0','0','Ebonroc - Thrash (3391) on himself, one roll in 3 per swing, before the swing');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460191';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460191','0','1','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ebonroc - the zone into the fight'),
('1460191','0','0','37','4','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ebonroc - in progress');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460192';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460192','0','0','37','4','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ebonroc - failed');
DELETE FROM `creature_ai_scripts` WHERE `id`='1460193';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1460193','0','0','37','4','3','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Ebonroc - done');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466201';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466201','0','0','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - rooted'),
('1466201','0','1','74','23198','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - avoidance');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466202';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466202','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466203';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466203','0','0','74','11311','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Fire Nova Totem - Fire Nova'),
('1466203','0','1','18','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted Fire Nova Totem - gone');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466301';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466301','0','0','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - rooted'),
('1466301','0','1','74','23198','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - avoidance');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466302';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466302','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466303';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466303','0','0','68','4690255','2','11583','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 11583 within 40 yd, without it'),
('1466303','0','1','68','4690255','2','14605','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14605 within 40 yd, without it'),
('1466303','0','2','68','4690255','2','14263','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14263 within 40 yd, without it'),
('1466303','0','3','68','4690255','2','14261','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14261 within 40 yd, without it'),
('1466303','0','4','68','4690255','2','14264','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14264 within 40 yd, without it'),
('1466303','0','5','68','4690255','2','14262','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14262 within 40 yd, without it'),
('1466303','0','6','68','4690255','2','14265','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14265 within 40 yd, without it'),
('1466303','0','7','68','4690255','2','14302','55','0','0','0','4','469468','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14302 within 40 yd, without it'),
('1466303','0','8','68','4690258','2','11583','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 11583 beyond 40 yd, off'),
('1466303','0','9','68','4690258','2','14605','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14605 beyond 40 yd, off'),
('1466303','0','10','68','4690258','2','14263','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14263 beyond 40 yd, off'),
('1466303','0','11','68','4690258','2','14261','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14261 beyond 40 yd, off'),
('1466303','0','12','68','4690258','2','14264','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14264 beyond 40 yd, off'),
('1466303','0','13','68','4690258','2','14262','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14262 beyond 40 yd, off'),
('1466303','0','14','68','4690258','2','14265','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14265 beyond 40 yd, off'),
('1466303','0','15','68','4690258','2','14302','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14302 beyond 40 yd, off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466304';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466304','0','0','68','4690258','2','11583','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 11583, off'),
('1466304','0','1','68','4690258','2','14605','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14605, off'),
('1466304','0','2','68','4690258','2','14263','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14263, off'),
('1466304','0','3','68','4690258','2','14261','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14261, off'),
('1466304','0','4','68','4690258','2','14264','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14264, off'),
('1466304','0','5','68','4690258','2','14262','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14262, off'),
('1466304','0','6','68','4690258','2','14265','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14265, off'),
('1466304','0','7','68','4690258','2','14302','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Stoneskin Totem - the creature 14302, off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466401';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466401','0','0','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - rooted'),
('1466401','0','1','74','23198','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - avoidance');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466402';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466402','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466403';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466403','0','0','68','4690256','2','11583','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 11583 within 40 yd, without it'),
('1466403','0','1','68','4690256','2','14605','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14605 within 40 yd, without it'),
('1466403','0','2','68','4690256','2','14263','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14263 within 40 yd, without it'),
('1466403','0','3','68','4690256','2','14261','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14261 within 40 yd, without it'),
('1466403','0','4','68','4690256','2','14264','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14264 within 40 yd, without it'),
('1466403','0','5','68','4690256','2','14262','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14262 within 40 yd, without it'),
('1466403','0','6','68','4690256','2','14265','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14265 within 40 yd, without it'),
('1466403','0','7','68','4690256','2','14302','55','0','0','0','4','469472','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14302 within 40 yd, without it'),
('1466403','0','8','68','4690259','2','11583','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 11583 beyond 40 yd, off'),
('1466403','0','9','68','4690259','2','14605','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14605 beyond 40 yd, off'),
('1466403','0','10','68','4690259','2','14263','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14263 beyond 40 yd, off'),
('1466403','0','11','68','4690259','2','14261','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14261 beyond 40 yd, off'),
('1466403','0','12','68','4690259','2','14264','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14264 beyond 40 yd, off'),
('1466403','0','13','68','4690259','2','14262','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14262 beyond 40 yd, off'),
('1466403','0','14','68','4690259','2','14265','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14265 beyond 40 yd, off'),
('1466403','0','15','68','4690259','2','14302','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14302 beyond 40 yd, off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466404';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466404','0','0','68','4690259','2','11583','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 11583, off'),
('1466404','0','1','68','4690259','2','14605','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14605, off'),
('1466404','0','2','68','4690259','2','14263','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14263, off'),
('1466404','0','3','68','4690259','2','14261','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14261, off'),
('1466404','0','4','68','4690259','2','14264','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14264, off'),
('1466404','0','5','68','4690259','2','14262','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14262, off'),
('1466404','0','6','68','4690259','2','14265','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14265, off'),
('1466404','0','7','68','4690259','2','14302','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Healing Stream Totem - the creature 14302, off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466601';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466601','0','0','74','17507','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - rooted'),
('1466601','0','1','74','23198','8','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - avoidance');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466602';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466602','0','0','49','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Corrupted totem - the zone into the fight');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466603';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466603','0','0','68','4690257','2','11583','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 11583 within 40 yd, without it'),
('1466603','0','1','68','4690257','2','14605','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14605 within 40 yd, without it'),
('1466603','0','2','68','4690257','2','14263','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14263 within 40 yd, without it'),
('1466603','0','3','68','4690257','2','14261','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14261 within 40 yd, without it'),
('1466603','0','4','68','4690257','2','14264','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14264 within 40 yd, without it'),
('1466603','0','5','68','4690257','2','14262','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14262 within 40 yd, without it'),
('1466603','0','6','68','4690257','2','14265','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14265 within 40 yd, without it'),
('1466603','0','7','68','4690257','2','14302','55','0','0','0','4','469474','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14302 within 40 yd, without it'),
('1466603','0','8','68','4690260','2','11583','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 11583 beyond 40 yd, off'),
('1466603','0','9','68','4690260','2','14605','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14605 beyond 40 yd, off'),
('1466603','0','10','68','4690260','2','14263','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14263 beyond 40 yd, off'),
('1466603','0','11','68','4690260','2','14261','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14261 beyond 40 yd, off'),
('1466603','0','12','68','4690260','2','14264','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14264 beyond 40 yd, off'),
('1466603','0','13','68','4690260','2','14262','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14262 beyond 40 yd, off'),
('1466603','0','14','68','4690260','2','14265','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14265 beyond 40 yd, off'),
('1466603','0','15','68','4690260','2','14302','55','0','0','0','4','469470','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14302 beyond 40 yd, off');
DELETE FROM `creature_ai_scripts` WHERE `id`='1466604';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1466604','0','0','68','4690260','2','11583','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 11583, off'),
('1466604','0','1','68','4690260','2','14605','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14605, off'),
('1466604','0','2','68','4690260','2','14263','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14263, off'),
('1466604','0','3','68','4690260','2','14261','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14261, off'),
('1466604','0','4','68','4690260','2','14264','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14264, off'),
('1466604','0','5','68','4690260','2','14262','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14262, off'),
('1466604','0','6','68','4690260','2','14265','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14265, off'),
('1466604','0','7','68','4690260','2','14302','55','0','0','0','4','116','0','0','0','0','0','0','0','0','Corrupted Windfury Totem - the creature 14302, off');
UPDATE `creature_template` SET `gossip_menu_id`='1016200', `ai_name`='EventAI' WHERE `entry`='10162' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11583' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11981' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='11983' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI', `flags_extra`='32770' WHERE `entry`='12017' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI', `flags_extra`='2147516416' WHERE `entry`='12435' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12457' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12460' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12461' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12463' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12464' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='12465' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI', `flags_extra`='4098' WHERE `entry`='12467' AND `patch`='0';
UPDATE `creature_template` SET `gossip_menu_id`='1302000', `ai_name`='EventAI' WHERE `entry`='13020' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='13996' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI', `flags_extra`='32770' WHERE `entry`='14020' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14022' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14023' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14024' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14025' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14453' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14601' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14662' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14663' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14664' AND `patch`='0';
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`='14666' AND `patch`='0';
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232228','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232229','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232230','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232231','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232232','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232233','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232234','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232235','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232236','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232237','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232238','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232239','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232240','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232241','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232242','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232243','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232244','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232245','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232246','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232247','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232248','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232249','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232250','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232251','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232252','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232253','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232254','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232255','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232256','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232257','0','532000','-1','0','0','1','0','Razorgore\'s egg: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232296','0','230040','0','0','0','0','0','Chromaggus\'s side door: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232297','0','3704','-1','0','0','1','0','Broodlord Lashlayer\'s door: gone once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232299','0','230040','0','0','0','0','0','Chromaggus\'s exit door: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232300','0','532001','0','0','0','0','0','Vaelastrasz\'s door: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232302','0','532000','0','0','0','0','0','Razorgore\'s exit door: open once he is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232793','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232793','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232794','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232794','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232795','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232795','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232796','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232796','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232797','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232797','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232798','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232798','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232799','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232799','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232800','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232800','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232801','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232801','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232802','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232802','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232803','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232803','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232804','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232804','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232805','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232805','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232806','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232806','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232807','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232807','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232808','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232808','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232809','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232809','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232810','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232810','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232811','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232811','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232812','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232812','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232813','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232813','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232814','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232814','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232815','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232815','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232816','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232816','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232817','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232817','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232818','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232818','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232819','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232819','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232820','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232820','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232821','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232821','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232822','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232822','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232823','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232823','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232824','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232824','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232825','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232825','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232826','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232826','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232827','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232827','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232828','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232828','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232829','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232829','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232830','0','3704','-1','0','0','1','0','a Suppression Device: gone once Lashlayer is done');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('232830','1','43001','-1','0','0','0','4690280','a Suppression Device spawned: its first check in 6-12 s');
REPLACE INTO `gameobject_spawn_state` (`guid`,`ord`,`condition_id`,`state`,`flags_set`,`flags_clear`,`despawn`,`script_id`,`comment`) VALUES
('67867','0','532000','-1','0','0','1','0','the Orb of Domination: gone once Razorgore is done');
REPLACE INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
('177807','4690023','43001','1','Razorgore\'s egg: the count, the 30th egg\'s phase switch, Razorgore\'s emote and yell; the egg gone');
REPLACE INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
('177808','4690029','43001','2','the Orb of Domination: Razorgore possessed by its user unless Mind Exhausted, possessed, out of combat or the eggs done');
REPLACE INTO `gameobject_use_generic_script` (`entry`,`script_id`,`condition_id`,`flags`,`comment`) VALUES
('179784','4690279','469514','2','a Suppression Device used from within 5 yd: off, its next check in 4-6 s (beyond 5 yd the use is the default)');
DELETE FROM `generic_scripts` WHERE `id`='4690060';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690060','0','0','10','12416','0','0','0','12435','250','10','16','0','4690042','-1','5','-7547.888671875','-1041.3543701171875','407.20599365234375','0','0','Blackwing Legionnaire - summoned at spot 1b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690062';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690062','0','0','10','12420','0','0','0','12435','250','10','16','0','4690042','-1','5','-7547.888671875','-1041.3543701171875','407.20599365234375','0','0','Blackwing Mage - summoned at spot 1b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690064';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690064','0','0','10','12422','0','0','0','12435','250','10','16','0','4690042','-1','5','-7547.888671875','-1041.3543701171875','407.20599365234375','0','0','Death Talon Dragonspawn - summoned at spot 1b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690073';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690073','0','0','10','12416','0','0','0','12435','250','10','16','0','4690042','-1','5','-7643.79736328125','-1065.25146484375','407.2070007324219','0','0','Blackwing Legionnaire - summoned at spot 2b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690075';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690075','0','0','10','12420','0','0','0','12435','250','10','16','0','4690042','-1','5','-7643.79736328125','-1065.25146484375','407.2070007324219','0','0','Blackwing Mage - summoned at spot 2b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690077';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690077','0','0','10','12422','0','0','0','12435','250','10','16','0','4690042','-1','5','-7643.79736328125','-1065.25146484375','407.2070007324219','0','0','Death Talon Dragonspawn - summoned at spot 2b, to Razorgore\'s fight');
DELETE FROM `generic_scripts` WHERE `id`='4690228';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('4690228','0','4','0','1','0','0','0','0','0','0','16','9973','0','0','0','0','0','0','0','0','Nefarian - "Well done, my minions..."'),
('4690228','0','5','3','0','7576','0','2','0','0','0','16','1','0','0','0','-7449.14501953125','-1320.64697265625','476.7950134277344','0','0','Nefarian - to the first point'),
('4690228','0','3','15','22992','2','0','0','0','0','0','20','0','0','0','0','0','0','0','0','0','Nefarian - Shadow Flame, the first'),
('4690228','0','0','43','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Nefarian - no chase while he flies'),
('4690228','0','1','49','1','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Nefarian - the zone into the fight'),
('4690228','0','2','77','1','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Nefarian - flying');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1016200','7134','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1016201','7198','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1016202','7199','0','0');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1302000','7156','0','532000');
REPLACE INTO `gossip_menu` (`entry`,`text_id`,`script_id`,`condition_id`) VALUES
('1302001','7256','0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1016200','0','0','I\'ve made no mistakes.','0','1','1','1016201','0','0','0','0',NULL,'0','230040');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1016201','0','0','You have lost your mind. You speak in riddles.','0','1','1','1016202','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1016202','0','0','Please do.','0','1','1','-1','0','1016200','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1302000','0','0','I cannot, Vaelastrasz! Surely something can be done to heal you!','9847','1','1','1302001','0','0','0','0',NULL,'0','0');
REPLACE INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,`option_broadcast_text`,`option_id`,`npc_option_npcflag`,`action_menu_id`,`action_poi_id`,`action_script_id`,`box_coded`,`box_money`,`box_text`,`box_broadcast_text`,`condition_id`) VALUES
('1302001','0','0','Vaelastrasz, no!!!','10011','1','1','-1','0','1302000','0','0',NULL,'0','0');
DELETE FROM `gossip_scripts` WHERE `id`='1016200';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1016200','0','0','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - up'),
('1016200','0','1','4','147','1','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - no gossip'),
('1016200','0','2','4','46','33554432','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Lord Victor Nefarius - not selectable'),
('1016200','0','3','39','4690198','0','0','0','0','0','0','0','100','0','0','0','0','0','0','0','0','Lord Victor Nefarius - the games');
DELETE FROM `gossip_scripts` WHERE `id`='1302000';
REPLACE INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('1302000','0','0','28','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - up'),
('1302000','0','1','4','147','3','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - no gossip, no quest'),
('1302000','0','2','0','1','0','0','0','0','0','0','0','469106','0','0','0','0','0','0','0','0','Vaelastrasz - "Too late, friends!..."'),
('1302000','0','3','37','9','2','0','0','0','0','0','0','0','0','0','0','0','0','0','0','229240','Vaelastrasz - the Scepter run failed: no one took his quest'),
('1302000','0','4','39','4690009','0','0','0','0','0','0','4','100','0','0','0','0','0','0','0','0','Vaelastrasz - his speech, then the fight'),
('1302000','36','5','22','14','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - hostile'),
('1302000','36','6','26','0','0','0','0','0','0','0','16','0','0','0','0','0','0','0','0','0','Vaelastrasz - at the one who spoke to him');
DELETE FROM `quest_start_scripts` WHERE `id`='8730';
REPLACE INTO `quest_start_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('8730','0','0','32','43001','0','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - over on a module-on map (the C++ QuestAccept takes it)'),
('8730','0','1','70','8730','0','0','0','0','0','0','1','0','0','0','0','0','0','0','0','469195','Vaelastrasz - the Scepter run is taken already: the quest fails for the late taker'),
('8730','0','2','32','469195','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - over if the Scepter run is taken'),
('8730','0','3','37','9','4','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - the Scepter run taken (9 = 4)'),
('8730','0','4','130','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Vaelastrasz - the instance bound to the one who took it');
UPDATE `quest_template` SET `RequiredCondition`='229240', `StartScript`='8730' WHERE `entry`='8730' AND `patch`='0';
UPDATE `creature_template` SET `script_name`='' WHERE `ai_name`='EventAI' AND `entry` IN (10162, 11583, 11981, 11983, 12017, 12435, 12460, 12461, 12464, 12467, 13020, 13996, 14020, 14022, 14023, 14024, 14025, 14453, 14601, 14662, 14663, 14664, 14666)
  AND `script_name` IN ('boss_broodlord', 'boss_chromaggus', 'boss_ebonroc', 'boss_firemaw', 'boss_flamegor', 'boss_nefarian', 'boss_razorgore', 'boss_vaelastrasz', 'boss_victor_nefarius', 'npc_blackwing_technician', 'npc_corrupted_totem', 'npc_corrupted_whelp', 'npc_death_talon', 'npc_death_talon_Captain', 'npc_death_talon_Seether', 'trigger_orb_of_command');
