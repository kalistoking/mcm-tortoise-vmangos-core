-- Jandice Barov's illusions take no magic damage and nothing more, as the C++ (mob_illusionofjandicebarovAI::Reset,
-- boss_jandice_barov.cpp): a damage immunity to schools 126. The template's school immune mask also refused every
-- hostile magic spell (Polymorph, Frost Nova, curses). Spell 1302 carries that damage immunity; it is put on
-- passive and permanent (flags 12) at the spawn and again after an evade. Safe to run twice.
UPDATE `creature_template` SET `school_immune_mask` = 0 WHERE `entry` = 11439;
REPLACE INTO `creature_ai_events` (`id`,`creature_id`,`condition_id`,`event_type`,`event_inverse_phase_mask`,`event_chance`,`event_flags`,`event_param1`,`event_param2`,`event_param3`,`event_param4`,`action1_script`,`action2_script`,`action3_script`,`comment`) VALUES
(1143912,11439,0,11,0,100,0,0,0,0,0,1143912,0,0,'Illusion of Jandice Barov - spawned: no magic damage'),
(1143913,11439,0,7,0,100,1025,0,0,0,0,1143912,0,0,'Illusion of Jandice Barov - evade: no magic damage again');
DELETE FROM `creature_ai_scripts` WHERE `id` = 1143912;
INSERT INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(1143912,0,0,74,1302,12,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Illusion of Jandice Barov - damage immunity, all magic schools (1302)');
