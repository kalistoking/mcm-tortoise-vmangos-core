-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502501,'I remember well the sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion falls over this world. It is only a matter of time until all of your failed creation... is undone.','',1,0,0,0,0,0,0,0,0),
(5502502,'The Legion will conquer all!','',1,0,0,0,0,0,0,0,0),
(5502503,'All mortals will perish!','',1,0,0,0,0,0,0,0,0),
(5502504,'For the Legion! For Kil\'Jaeden!','',1,0,0,0,0,0,0,0,0),
(5502505,'All life must be eradicated!','',1,0,0,0,0,0,0,0,0),
(5502506,'I\'ll rip the flesh from your bones!','',1,0,0,0,0,0,0,0,0),
(5502507,'Kazzak is Supreme!','',1,0,0,0,0,0,0,0,0),
(5502508,'Your own strength feeds me!','',1,0,0,0,0,0,0,0,0),
(5502509,'The Legion... will never... fall.','',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502525,5503201,5503202);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502525,-1,435,533745,533741,531140,0),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502541,5502542);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502531,12397,0,11,0,100,1,2,0,0,0,5502531,0,0,'Lord Kazzak - respawned: the intro yell (repeatable, so at every respawn)'),
(5502532,12397,0,4,0,100,0,0,0,0,0,5502532,0,0,'Lord Kazzak - aggro: not enraged, one of three yells (at every pull)'),
(5502533,12397,0,0,0,100,129,8001,12001,4001,6001,5502533,0,0,'Lord Kazzak - Shadow Bolt Volley (dropped while the boss casts, its timer rolled again; 1 s once enraged)'),
(5502534,12397,0,0,0,100,32905,3001,3001,7001,10001,5502534,0,0,'Lord Kazzak - Cleave (a refused cast waits out what was left of its timer, as the C++)'),
(5502535,12397,0,0,0,100,32905,4001,8001,7501,12001,5502535,0,0,'Lord Kazzak - Thunderclap (a refused cast waits out what was left of its timer, as the C++)'),
(5502536,12397,0,0,0,100,32905,10001,10001,9001,12001,5502536,0,0,'Lord Kazzak - Void Bolt (a refused cast waits out what was left of its timer, as the C++)'),
(5502537,12397,0,0,0,100,32905,10001,10001,10001,10001,5502537,0,0,'Lord Kazzak - Mark of Kazzak (a refused cast waits out what was left of its timer, as the C++)'),
(5502538,12397,0,0,0,100,32905,12001,12001,15001,15001,5502538,0,0,'Lord Kazzak - Twisted Reflection (a refused cast waits out what was left of its timer, as the C++)'),
(5502539,12397,0,0,0,100,129,180001,180001,600001,600001,5502539,0,0,'Lord Kazzak - the enrage: the frenzy emote, the first time a yell and the 1 s volley'),
(5502540,12397,435,5,0,100,1,0,0,0,0,5502540,0,0,'Lord Kazzak - a player of level 50 or more killed: Capture Soul and the yell'),
(5502541,12397,5503202,5,0,100,257,0,0,0,0,5502540,0,0,'Lord Kazzak - a pet, guardian or totem of level 50 or more, whoever owns it, killed: Capture Soul and the yell'),
(5502542,12397,0,6,0,100,0,0,0,0,0,5502542,0,0,'Lord Kazzak - death: the death yell');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502531,5502532,5502533,5502534,5502535,5502536,5502537,5502538,5502539,5502540,5502542);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502531,0,0,0,1,0,0,0,0,0,0,4,5502501,0,0,0,0,0,0,0,0,'Lord Kazzak - the intro yell'),
(5502532,0,0,114,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - not enraged: its number 0 set to 0'),
(5502532,0,1,0,1,0,0,0,0,0,0,4,5502502,5502503,5502504,0,0,0,0,0,0,'Lord Kazzak - one of the three aggro yells at random'),
(5502533,0,0,15,21341,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Shadow Bolt Volley on itself (plain cast; a refused cast is lost, the event has rolled its timer already)'),
(5502533,0,1,115,5502533,1001,0,0,0,0,0,4,0,0,0,0,0,0,0,0,533219,'Lord Kazzak - enraged: the next volley in 1 s, over the roll the event made'),
(5502534,0,0,15,16044,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Cleave on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502535,0,0,15,8078,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Thunderclap on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502536,0,0,15,22709,16384,0,0,0,0,1,8,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502537,0,0,15,21056,16384,0,0,6,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Mark of Kazzak on a random attacking player with mana as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502538,0,0,15,21063,16384,0,0,256,0,4,24,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Twisted Reflection on a random attacker, no totem as the AI casts; none or a refused cast ends the script, so the event tries again'),
(5502539,0,0,0,2,0,0,0,0,0,0,4,1191,0,0,0,0,0,0,0,0,'Lord Kazzak - the frenzy emote'),
(5502539,0,1,0,1,0,0,0,0,0,0,4,5502505,5502506,5502507,0,0,0,0,0,229525,'Lord Kazzak - not enraged yet: one of the three supreme yells at random'),
(5502539,0,2,114,0,1,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - enraged: its number 0 set to 1'),
(5502540,0,0,15,21054,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Lord Kazzak - Capture Soul on itself as the AI casts (fails while it casts; the yell comes anyway)'),
(5502540,0,1,0,1,0,0,0,0,0,0,4,5502508,0,0,0,0,0,0,0,0,'Lord Kazzak - the kill yell'),
(5502542,0,0,0,1,0,0,0,0,0,0,4,5502509,0,0,0,0,0,0,0,0,'Lord Kazzak - the death yell');
DELETE FROM `locales_broadcast_text` WHERE `entry` IN (5502501,5502502,5502503,5502504,5502505,5502506,5502507,5502508,5502509);
INSERT INTO `locales_broadcast_text` (`entry`,`male_text_loc1`,`male_text_loc2`,`male_text_loc3`,`male_text_loc4`,`male_text_loc5`,`male_text_loc6`,`male_text_loc7`,`male_text_loc8`,`female_text_loc1`,`female_text_loc2`,`female_text_loc3`,`female_text_loc4`,`female_text_loc5`,`female_text_loc6`,`female_text_loc7`,`female_text_loc8`) VALUES
(5502501,'','Je me rappelle bien le goÃ»t amer de la dÃ©faite Ã  la fin de la TroisiÃ¨me guerre. J\'ai attendu bien trop longtemps l\'occasion de me venger. Maintenant, l\'ombre de la LÃ©gion tombe sur cette terre. Votre crÃ©ation ratÃ©e sera bientÃ´tâ€¦ dÃ©faite. Ce n\'est qu\'une question de temps.','','我清楚地记得第三次战争结束时失败的刺痛。我为复仇已经等待太久了。现在军团的阴影笼罩了这个世界。你所有失败的创造...都被撤销只是时间问题。','','','','','','','','','','','',''),
(5502502,'','La LÃ©gion envahira l\'universÂ !','','军团将征服一切！','','','','','','','','','','','',''),
(5502503,'','Que les mortels pÃ©rissent tousÂ !','','所有凡人都会灭亡！','','','','','','','','','','','',''),
(5502504,'','Pour la Legion! Pour Kil\'Jaeden!','','为了军团！为了基尔加丹！','','','','','','','','','','','',''),
(5502505,'','Toute vie doit Ãªtre Ã©radiquÃ©eÂ !','','所有的生命都必须被消灭！','','','','','','','','','','','',''),
(5502506,'','J\'arracherai la chair de vos osÂ !','','我要把你身上的肉从骨头上撕下来！','','','','','','','','','','','',''),
(5502507,'','Kazzak est Immortel!','','卡扎克是至高无上的！','','','','','','','','','','','',''),
(5502508,'','Votre propre force me nourrie!','','你自己的力量养活了我！','','','','','','','','','','','',''),
(5502509,'','La LÃ©gionâ€¦ ne tomberaâ€¦ jamais.','','军团……永远……不会倒下。','','','','','','','','','','','','');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(531140,1079,0,0,0,0,1),
(533219,1071,0,1,0,0,0),
(533741,1028,1,0,0,0,0),
(533745,1028,0,0,0,0,1);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (12397) AND `ai_name`='';
