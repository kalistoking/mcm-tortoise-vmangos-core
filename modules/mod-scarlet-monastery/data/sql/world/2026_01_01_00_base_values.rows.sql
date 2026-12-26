-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `broadcast_text` WHERE `entry` IN (397513,397630,397631,397632,397633,397634,397635,397636);
INSERT INTO `broadcast_text` (`entry`,`male_text`,`female_text`,`chat_type`,`sound_id`,`language_id`,`emote_id1`,`emote_id2`,`emote_id3`,`emote_delay1`,`emote_delay2`,`emote_delay3`) VALUES
(397513,'The master has fallen! Avenge him my brethren!','The master has fallen! Avenge him my brethren!',1,5834,0,0,0,0,0,0,0),
(397630,'Bow down! Kneel before the Ashbringer! A new dawn approaches, brothers and sisters! Our message will be delivered to the filth of this world through the chosen one!','Bow down! Kneel before the Ashbringer! A new dawn approaches, brothers and sisters! Our message will be delivered to the filth of this world through the chosen one!',6,0,0,0,0,0,0,0,0),
(397631,'You hold my father\'s blade. My soldiers are yours to control, my Lord. Take them... Lead them... The impure must be purged. They must be cleansed of their taint.','You hold my father\'s blade. My soldiers are yours to control, my Lord. Take them... Lead them... The impure must be purged. They must be cleansed of their taint.',0,0,0,0,0,0,0,0,0),
(397632,'Father... But... How?','Father... But... How?',0,0,0,0,0,0,0,0,0),
(397633,'Forgive me, father! Please...','Forgive me, father! Please...',0,0,0,0,0,0,0,0,0),
(397634,'Renault...','Renault...',0,0,0,0,0,0,0,0,0),
(397635,'Did you think that your betrayal would be forgotten? Lost in the carefully planned cover up of my death? Blood of my blood, the blade felt your cruelty long after my heart had stopped beating. And in death, I knew what you had done. But now, the chains of Kel\'thuzad hold me no more. I come to serve justice. I AM ASHBRINGER.','Did you think that your betrayal would be forgotten? Lost in the carefully planned cover up of my death? Blood of my blood, the blade felt your cruelty long after my heart had stopped beating. And in death, I knew what you had done. But now, the chains of Kel\'thuzad hold me no more. I come to serve justice. I AM ASHBRINGER.',0,0,0,0,0,0,0,0,0),
(397636,'You are forgiven...','You are forgiven...',0,0,0,0,0,0,0,0,0);
DELETE FROM `conditions` WHERE `condition_entry` IN (10189023,10189024,189001,189004,189010,189011,189012,189013,189014,189015,189020);
INSERT INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(10189023,-1,43001,189020,209053,0,0),
(10189024,-1,43001,309310,0,0,0),
(189001,1,9438,0,0,0,3),
(189004,1066,196509,-43161,32,0,1),
(189010,50,32250,3600101,0,0,0),
(189011,50,32250,800010,0,0,0),
(189012,-1,43001,189010,0,0,0),
(189013,-1,43001,189011,0,0,0),
(189014,1041,24,2,0,0,2),
(189015,-1,43001,121,0,0,0),
(189020,3,22691,0,0,0,0);
DELETE FROM `generic_scripts` WHERE `id` IN (397510,397511,397513,397514,397519,397520,397521,397610,397620,397621,397622,397623,397624,397625,397626);
INSERT INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(397510,0,0,63,3975,0,0,0,0,0,0,16,0,0,0,397511,0,0,0,0,0,'Scarlet Myrmidon - in Herod\'s map event'),
(397511,0,0,18,0,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,1100,'Scarlet Myrmidon - Herod\'s event over, gone if alive and not fighting'),
(397511,2,1,18,0,0,0,0,0,0,0,20,0,0,0,0,0,0,0,0,1100,'Scarlet Myrmidon - Herod\'s event over, asked again 2 s on: one whose own evade came after his is gone too (he:144 alive, no victim)'),
(397513,0,0,0,1,0,0,0,0,0,0,16,397513,0,0,0,0,0,0,0,0,'Scarlet Trainee - "The master has fallen! Avenge him my brethren!"'),
(397513,0,1,3,0,0,0,0,0,0,0,20,0,0,0,0,1940.260009765625,-434.4540100097656,17.094499588012695,0,0,'Scarlet Trainee - to its flank (1)'),
(397513,0,2,44,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Trainee - flank 1'),
(397514,0,0,3,0,0,0,0,0,0,0,20,0,0,0,0,1940.260009765625,-434.4540100097656,17.094499588012695,0,0,'Scarlet Trainee - to its flank (1)'),
(397514,0,1,44,1,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Trainee - flank 1'),
(397519,0,0,3,0,0,0,0,0,0,0,20,0,0,0,0,1940.510009765625,-428.82598876953125,17.09510040283203,0,0,'Scarlet Trainee - to its flank (2)'),
(397519,0,1,44,2,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Trainee - flank 2'),
(397520,0,0,80,0,0,0,0,32250,0,14,16,0,0,0,0,0,0,0,0,0,'Herod\'s Door - open'),
(397521,0,0,80,1,0,0,0,32250,0,14,16,0,0,0,0,0,0,0,0,0,'Herod\'s Door - shut'),
(397610,0,0,26,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet of the Cathedral - at the unit Mograine fights'),
(397620,0,0,37,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Ashbringer poll - the event has begun (slot 2)'),
(397620,0,1,68,397624,2,4294,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4294) within 2000 yd of the bearer - friendly'),
(397620,0,2,68,397624,2,4295,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4295) within 2000 yd of the bearer - friendly'),
(397620,0,3,68,397624,2,4298,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4298) within 2000 yd of the bearer - friendly'),
(397620,0,4,68,397624,2,4299,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4299) within 2000 yd of the bearer - friendly'),
(397620,0,5,68,397624,2,4300,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4300) within 2000 yd of the bearer - friendly'),
(397620,0,6,68,397624,2,4301,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4301) within 2000 yd of the bearer - friendly'),
(397620,0,7,68,397624,2,4302,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4302) within 2000 yd of the bearer - friendly'),
(397620,0,8,68,397624,2,4303,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4303) within 2000 yd of the bearer - friendly'),
(397620,0,9,68,397624,2,4540,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4540) within 2000 yd of the bearer - friendly'),
(397620,0,10,68,397624,2,3976,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (3976) within 2000 yd of the bearer - friendly'),
(397620,0,11,68,397624,2,4542,2000,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet (4542) within 2000 yd of the bearer - friendly'),
(397620,0,12,2,10,0,1,0,40029,0,11,18,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - charmed by the bearer, as the C++'),
(397620,0,13,80,0,0,0,0,11875,0,14,16,0,0,0,0,0,0,0,0,0,'Chapel Door - open for the bearer, for good'),
(397620,0,14,0,0,0,3976,0,0,0,0,16,397630,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - "Bow down!" over the map'),
(397621,0,0,22,35,1,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - friendly'),
(397621,0,1,2,4,1073741824,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - twice the size'),
(397621,0,2,15,28688,2,0,0,0,0,0,20,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Mograine Cometh'),
(397621,0,3,3,0,30704,0,2,0,0,0,16,0,0,0,0,1148,1398.7099609375,32,0,0,'Highlord Mograine - walks to the Chapel'),
(397621,30,0,1,25,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - points'),
(397621,30,1,0,0,0,0,0,0,0,0,16,397634,0,0,0,0,0,0,0,0,'Highlord Mograine - "Renault..."'),
(397621,40,0,0,0,0,0,0,0,0,0,16,397635,0,0,0,0,0,0,0,0,'Highlord Mograine - "...I AM ASHBRINGER."'),
(397621,51,0,1,53,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - battle roar'),
(397621,58,0,15,28697,0,0,0,40029,0,11,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - Forgiveness on the Commander'),
(397621,62,0,0,0,0,0,0,0,0,0,16,397636,0,0,0,0,0,0,0,0,'Highlord Mograine - "You are forgiven..."'),
(397621,67,0,18,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Highlord Mograine - gone'),
(397622,0,0,0,0,0,0,0,0,0,0,16,12378,12379,12380,12381,0,0,0,0,3600104,'Scarlet - one of four kneel lines'),
(397622,0,1,105,2000,397626,0,0,11875,0,14,18,0,0,0,0,0,0,0,0,3600104,'Chapel Door - its timer ends the kneel-line gap in 2 s'),
(397622,0,2,37,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3600104,'the kneel-line gap begins (slot 3)'),
(397623,0,0,0,0,0,0,0,0,0,0,16,12382,12383,12384,0,0,0,0,0,3600104,'Scarlet - one of three kneel lines'),
(397623,0,1,105,2000,397626,0,0,11875,0,14,18,0,0,0,0,0,0,0,0,3600104,'Chapel Door - its timer ends the kneel-line gap in 2 s'),
(397623,0,2,37,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3600104,'the kneel-line gap begins (slot 3)'),
(397624,0,0,22,35,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet - friendly to the bearer of the Ashbringer'),
(397625,0,2,35,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - faces the bearer'),
(397625,1,3,51,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - unarmed'),
(397625,1,4,28,8,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - kneels'),
(397625,3,5,0,0,0,0,0,0,0,0,16,397631,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - "You hold my father\'s blade..."'),
(397625,13,6,10,16062,400000,0,0,0,0,0,16,16,397621,-1,3,1065.1300048828125,1399.3499755859375,30.763700485229492,6.282959938049316,0,'Scarlet Commander Mograine - Highlord Mograine arrives'),
(397625,43,7,35,0,0,0,0,16062,100,10,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - faces the Highlord'),
(397625,47,8,28,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - stands up'),
(397625,49,9,0,0,0,0,0,0,0,0,16,397632,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - "Father... But... How?"'),
(397625,68,10,51,0,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - unarmed'),
(397625,68,11,1,20,0,0,0,0,0,0,16,0,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - begs'),
(397625,68,12,0,0,0,0,0,0,0,0,16,397633,0,0,0,0,0,0,0,0,'Scarlet Commander Mograine - "Forgive me, father!"'),
(397626,0,0,37,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'the kneel-line gap is over (slot 3)');
DELETE FROM `instance_data_slot` WHERE (`map`=189 AND `slot`=1) OR (`map`=189 AND `slot`=2) OR (`map`=189 AND `slot`=3);
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(189,1,4,'mograine_whitemane_stage'),
(189,2,4,'ashbringer_active'),
(189,3,4,'kneel_line_gap');
DELETE FROM `map_player_script` WHERE (`map_id`=189 AND `event`=2 AND `script_id`=397620);
INSERT INTO `map_player_script` (`map_id`,`event`,`script_id`,`condition_id`,`flags`,`interval`,`comment`) VALUES
(189,2,397620,10189023,5,5000,'Scarlet Monastery - the Ashbringer poll: the bearer, the event not begun');
INSERT IGNORE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(309310,34,2,1,0,0,0),
(3600104,34,3,0,0,0,0);
