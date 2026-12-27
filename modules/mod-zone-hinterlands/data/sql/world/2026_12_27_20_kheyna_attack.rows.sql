-- Kheyna carries "immune to NPC" from her template. The C++ fight does not check it (AddThreat and Unit::Attack), but
-- SCRIPT_COMMAND_ATTACK_START does: it refused the attack with a console error and she stood by. Take the flag off
-- around each of the two attack steps and put it back at once, as she keeps it through the C++ fight. Safe to run twice.
DELETE FROM `generic_scripts` WHERE `id` IN (5500367,5500368);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(5500367,0,0,22,11,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - faction 11'),
(5500367,0,1,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - immune to NPC off for the attack'),
(5500367,0,2,26,0,0,0,0,5500350,81265,24,16,0,0,0,0,0,0,0,0,0,'Kheyna - attack Antnormi'),
(5500367,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - immune to NPC back'),
(5500367,0,4,0,0,0,0,0,0,0,0,0,5500357,0,0,0,0,0,0,0,0,'Kheyna - say: let\'s kill'),
(5500367,0,5,4,46,256,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - immune to players'),
(5500367,0,6,3,0,800,0,4,0,0,0,0,0,0,0,0,681.4400024414062,-4093.860107421875,100.70999908447266,0,0,'Kheyna - run to the fight'),
(5500367,0,7,15,8357,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,0,'Kheyna - the whelp form'),
(5500368,0,0,0,0,0,0,0,0,0,0,0,66156,0,0,0,0,0,0,0,0,'Kheyna - say: focus on Antnormi'),
(5500368,0,1,4,46,512,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - immune to NPC off for the attack'),
(5500368,0,2,26,0,0,0,0,5500350,81265,24,16,0,0,0,0,0,0,0,0,0,'Kheyna - attack Antnormi'),
(5500368,0,3,4,46,512,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Kheyna - immune to NPC back');
