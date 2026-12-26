-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=1618401;
DELETE FROM `creature_ai_scripts` WHERE `id`=1618401;
DELETE FROM `broadcast_text` WHERE `entry` IN (5502001);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(5502001,'|cffff8040%s explodes.|r','|cffff8040%s explodes.|r',3,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (5502011,5502012,5502014,5502015);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(5502011,1078,1,0,0,0,1),
(5502012,1,29484,-1,0,0,0),
(5502014,-1,5502012,116,0,0,2),
(5502015,1024,0,0,0,0,0);
DELETE FROM `creature_ai_events` WHERE `id` IN (5502019,5502020,5502021,5502022,5502023,5502024,5502025,5502026,5502027,5502028);
INSERT INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(5502019,16184,5502015,1,0,100,129,0,0,1000,1000,5502019,0,0,'Nerubian Overseer - below the second content phase: off the map (out of combat)'),
(5502020,16184,5502015,0,0,100,129,0,0,1000,1000,5502019,0,0,'Nerubian Overseer - below the second content phase: off the map (in combat)'),
(5502021,16184,0,0,0,100,128,9001,9001,5502026,0,5502021,0,0,'Nerubian Overseer - the web explodes 9 s after the first spray'),
(5502022,16184,0,0,0,100,128,8001,8001,5502025,0,5502021,0,0,'Nerubian Overseer - the web explodes 8 s after a later spray'),
(5502023,16184,0,0,0,100,129,5001,5001,30001,30001,5502023,0,0,'Nerubian Overseer - Venom Spit'),
(5502024,16184,0,0,0,100,129,15001,15001,8001,12001,5502024,0,0,'Nerubian Overseer - Shadow Shock'),
(5502025,16184,0,0,0,100,128,24001,24001,5502026,0,5502026,0,0,'Nerubian Overseer - Web Spray 24 s after the one before (set again by each spray)'),
(5502026,16184,0,0,0,100,128,20001,20001,0,0,5502026,0,0,'Nerubian Overseer - the first Web Spray'),
(5502027,16184,0,0,0,100,129,30001,30001,30001,30001,5502027,0,0,'Nerubian Overseer - Corrosive Poison on the victim'),
(5502028,16184,0,6,0,100,0,0,0,0,0,5502028,0,0,'Nerubian Overseer - death: Shadow Bolt Volley and a respawn of 5 to 7 days');
DELETE FROM `creature_ai_scripts` WHERE `id` IN (5502019,5502021,5502023,5502024,5502026,5502027,5502028);
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5502019,0,0,18,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - off the map, no respawn and no corpse (back when its grid loads again)'),
(5502021,0,0,0,3,0,0,0,0,0,131,26,5502001,0,0,0,0,0,0,0,5502014,'Nerubian Overseer - the webbed player emotes that he explodes; not on the map, dead or no longer webbed: nothing more'),
(5502021,0,1,15,24840,6,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Poison Cloud at the webbed player'),
(5502021,0,2,114,0,1,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - the spot of the webbed player kept on the boss: x'),
(5502021,0,3,114,1,2,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - the spot of the webbed player kept on the boss: y'),
(5502021,0,4,114,2,3,3,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - the spot of the webbed player kept on the boss: z'),
(5502021,0,5,48,100,1,0,0,0,0,131,16,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - the webbed player is killed (his whole health)'),
(5502021,0,6,10,51539,30000,0,0,30,4,0,16,918016,0,130,2,0,0,0,0,0,'Nerubian Overseer - a Nerubling on the spot kept, attacking the nearest player of the threat list within 30 yd'),
(5502021,0,7,10,51539,30000,0,0,30,4,0,16,918016,0,130,2,0,0,0,0,0,'Nerubian Overseer - a Nerubling on the spot kept, attacking the nearest player of the threat list within 30 yd'),
(5502021,0,8,10,51539,30000,0,0,30,4,0,16,918016,0,130,2,0,0,0,0,0,'Nerubian Overseer - a Nerubling on the spot kept, attacking the nearest player of the threat list within 30 yd'),
(5502021,0,9,10,51539,30000,0,0,30,4,0,16,918016,0,130,2,0,0,0,0,0,'Nerubian Overseer - a Nerubling on the spot kept, attacking the nearest player of the threat list within 30 yd'),
(5502021,0,10,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - the webbed player is forgotten'),
(5502023,0,0,15,25053,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Venom Spit'),
(5502024,0,0,15,20603,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Shadow Shock'),
(5502026,0,0,107,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Web Spray: the last target is forgotten'),
(5502026,0,1,107,0,0,0,0,16386,45,7,16,0,0,0,0,0,0,0,0,5502011,'Nerubian Overseer - Web Spray: the farthest player of the threat list within 45 yd by plain distance, if not immune'),
(5502026,0,2,74,29484,0,1,0,0,0,131,18,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Web Spray: the web on him, the boss its caster'),
(5502026,0,3,115,5502025,24001,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Web Spray: the next one in 24 s'),
(5502027,0,0,15,24111,6,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Corrosive Poison'),
(5502028,0,0,15,28407,6,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - Shadow Bolt Volley at death'),
(5502028,0,1,100,432000,1,604800,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Nerubian Overseer - respawn in 5 to 7 days (any second)');
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry` IN (16184) AND `ai_name`='';
