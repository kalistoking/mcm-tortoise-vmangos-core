-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
DELETE FROM `broadcast_text` WHERE `entry` IN (5502401,5502402,5502403,5502404,5502405,5502406);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502401,'Let the void claim you...','Let the void claim you...',1,0,0,0,0,0,0,0,0),
(5502402,'Make your peace mortals, void approaches!','Make your peace mortals, void approaches!',1,0,0,0,0,0,0,0,0),
(5502403,'Your struggle is futile.','Your struggle is futile.',1,0,0,0,0,0,0,0,0),
(5502404,'Bask in the power of the infinite void!','Bask in the power of the infinite void!',1,0,0,0,0,0,0,0,0),
(5502405,'Embrace the void!','Embrace the void!',1,0,0,0,0,0,0,0,0),
(5502406,'Perish.','Perish.',1,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502412,5502413,5502414);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502412,1093,5502461,1,0,0,1),
(5502413,1038,75,2,12,0,0),
(5502414,-1,116,5502412,5502413,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502443,5502444,5502447,5502448,5502471,5502472,5502473,5502474,5502475,5502476);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502431,92213,0,4,0,100,0,0,0,0,0,5502431,0,0,'Concavius - the aggro yell (at every pull)'),
(5502432,92213,5502415,0,0,100,128,0,0,0,0,5502432,0,0,'Concavius - Shadowform at 30 % health or less, tried on every update until then, once a fight'),
(5502433,92213,0,0,1,100,129,6001,10001,6001,10001,5502433,0,0,'Concavius - Shadow Shock in Shadowform (counted in the form only)'),
(5502434,92213,0,0,1,100,32905,12001,12001,12001,12001,5502434,0,0,'Concavius - Veil of Shadow on the victim in Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502435,92213,0,0,0,100,32905,3001,6001,3001,6001,5502435,0,0,'Concavius - Drain Life on the victim (a refused cast waits out what was left of its timer, as the C++)'),
(5502436,92213,0,0,0,100,129,6001,16001,1001,1001,5502436,0,0,'Concavius - Blackout on a random target; with none, again in 1 s'),
(5502437,92213,0,0,0,100,129,4001,6001,1001,1001,5502437,0,0,'Concavius - Shadow Bolt on a random target, faster in Shadowform; with none, again in 1 s'),
(5502438,92213,0,0,0,100,129,12001,12001,1001,1001,5502438,0,0,'Concavius - Piercing Shadow on a random target; with none, again in 1 s'),
(5502439,92213,0,0,0,100,128,20000,20000,0,0,5502439,0,0,'Concavius - the warning 10 s before Mana Burn: the visual, the summons, the yell (armed again by the burn)'),
(5502440,92213,0,0,0,100,129,30001,30001,30001,30001,5502440,0,0,'Concavius - Mana Burn every 30 s'),
(5502441,92213,0,0,2,100,32905,12001,12001,9001,12001,5502441,0,0,'Concavius - Void Bolt on the victim out of Shadowform (a refused cast waits out what was left of its timer, as the C++)'),
(5502442,92213,435,5,0,100,1,0,0,0,0,5502442,0,0,'Concavius - a player of level 50 or more killed: the yell and Shadow Volley'),
(5502443,92213,5503202,5,0,100,257,0,0,0,0,5502442,0,0,'Concavius - a pet, guardian or totem of level 50 or more, whoever owns it, killed: the yell and Shadow Volley'),
(5502444,92213,0,6,0,100,2,0,0,0,0,5502444,5502445,5502446,'Concavius - death: the say and a respawn delay of 3, 4 or 5 days'),
(5502447,92213,0,7,0,100,1024,0,0,0,0,5502447,0,0,'Concavius - evade: out of the form phase (the aura stays)'),
(5502448,92213,0,11,0,100,1,2,0,0,0,5502448,0,0,'Concavius - respawn: the yell, out of the form phase'),
(5502471,92210,0,11,0,100,1,0,0,0,0,5502471,0,0,'Gozzo - at every spawn: the channel timer armed'),
(5502472,92211,0,11,0,100,1,0,0,0,0,5502472,0,0,'Liang - at every spawn: the channel timer armed'),
(5502473,92212,0,11,0,100,1,0,0,0,0,5502473,0,0,'Jabiry - at every spawn: the channel timer armed'),
(5502474,92210,999,38,0,100,129,0,0,1,1,5502477,0,0,'Gozzo - on every update out of combat: Dark Channeling if it is off'),
(5502475,92211,999,38,0,100,129,0,0,1,1,5502477,0,0,'Liang - on every update out of combat: Dark Channeling if it is off'),
(5502476,92212,999,38,0,100,129,0,0,1,1,5502477,0,0,'Jabiry - on every update out of combat: Dark Channeling if it is off');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502431,5502432,5502433,5502434,5502435,5502436,5502437,5502438,5502439,5502440,5502441,5502442,5502444,5502445,5502446,5502447,5502448,5502471,5502472,5502473,5502477);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502431,0,0,0,1,0,0,0,0,0,0,0,5502401,0,0,0,0,0,0,0,0,'Concavius - yell at the pull'),
(5502432,0,0,0,1,0,0,0,0,0,0,0,5502404,0,0,0,0,0,0,0,0,'Concavius - yell at the form'),
(5502432,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502432,0,2,15,16592,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadowform on itself as the AI casts'),
(5502432,0,3,15,2148,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Periodic Shadow Storm on itself, triggered (Shadowform is still the current spell)'),
(5502432,0,4,44,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the form phase: Shock and Veil on, Void Bolt off'),
(5502432,0,5,114,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - in the form: the faster bolts'),
(5502433,0,0,15,30138,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Shock on itself as the AI casts (skipped while it casts, the timer rolled anyway)'),
(5502434,0,0,15,22687,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Veil of Shadow on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502435,0,0,15,29155,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Drain Life on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502436,0,0,115,5502436,6001,0,12001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Blackout again in 6-12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502436,0,1,15,15269,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Blackout on a random target as the AI casts (skipped while it casts)'),
(5502437,0,0,115,5502437,3001,0,6001,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt again in 3-6 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502437,0,1,115,5502437,1501,0,3001,0,0,0,0,0,0,0,0,0,0,0,0,409407,'Concavius - in the form: again in 1.5-3 s instead'),
(5502437,0,2,15,17483,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Bolt on a random target as the AI casts (skipped while it casts)'),
(5502438,0,0,115,5502438,12001,0,0,0,0,4,24,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow again in 12 s if a random target is there, else the script ends and the 1 s repeat stands'),
(5502438,0,1,15,16429,16384,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,'Concavius - Piercing Shadow on a random target as the AI casts (skipped while it casts)'),
(5502439,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502439,0,1,15,26638,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - the teleport visual on itself as the AI casts'),
(5502439,0,2,61,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - a map event with the boss as its source, for the victim test of the next step'),
(5502439,0,3,68,5502451,3,0,75,0,0,0,4,5502414,0,0,0,0,0,0,0,0,'Concavius - every living player within 75 yd who is not its victim: the summon script, the boss its target'),
(5502439,0,4,62,5502461,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the map event ends'),
(5502439,0,5,0,1,0,0,0,0,0,0,0,5502405,0,0,0,0,0,0,0,0,'Concavius - yell at the warning'),
(5502440,0,0,0,1,0,0,0,0,0,0,0,5502406,0,0,0,0,0,0,0,0,'Concavius - yell at the burn'),
(5502440,0,1,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - stop the cast it is making'),
(5502440,0,2,15,26049,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Mana Burn on itself as the AI casts'),
(5502440,0,3,115,5502439,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - the next warning in 20 s, 10 s before the next burn'),
(5502441,0,0,15,22709,16384,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,'Concavius - Void Bolt on the victim as the AI casts; a refused cast ends the script, so the event tries again'),
(5502442,0,0,0,1,0,0,0,0,0,0,0,5502403,0,0,0,0,0,0,0,0,'Concavius - yell at the kill'),
(5502442,0,1,15,21341,16384,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius - Shadow Volley on itself as the AI casts (refused while it casts)'),
(5502444,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502444,0,1,100,259200,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 3 days, the respawn time set and saved too'),
(5502445,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502445,0,1,100,345600,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 4 days, the respawn time set and saved too'),
(5502446,0,0,0,0,0,0,0,0,0,0,0,66111,0,0,0,0,0,0,0,0,'Concavius - the death say'),
(5502446,0,1,100,432000,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - respawn delay 5 days, the respawn time set and saved too'),
(5502447,0,0,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - back to the first phase'),
(5502447,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502448,0,0,0,1,0,0,0,0,0,0,0,5502402,0,0,0,0,0,0,0,0,'Concavius - yell at the respawn'),
(5502448,0,1,114,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Concavius - out of the form: the slower bolts'),
(5502471,0,0,115,5502474,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Gozzo - the channel timer due on the next update'),
(5502472,0,0,115,5502475,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Liang - the channel timer due on the next update'),
(5502473,0,0,115,5502476,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Jabiry - the channel timer due on the next update'),
(5502477,0,0,15,21157,38,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Concavius summoner - Dark Channeling on itself, triggered, only while it is not on');
DELETE FROM `generic_scripts` WHERE `id` IN (5502451);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502451,0,0,15,21150,6,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,'Concavius - Summon Player on the player, triggered, the boss the caster');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502415,1041,30,2,1,0,2),
(5503201,1028,2,0,0,0,0),
(5503202,-1,435,5503201,0,0,0);
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (92210,92211,92212,92213) AND `ai_name`='';
