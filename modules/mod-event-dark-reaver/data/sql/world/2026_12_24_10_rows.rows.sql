-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
REPLACE INTO `conditions` (`condition_entry`,`type`,`value1`,`value2`,`value3`,`value4`,`flags`) VALUES
(16000001,-1,329152,329152,0,0,0);
DELETE FROM `creature_ai_scripts` WHERE `id`='5503466';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5503466','0','0','107','0','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Dark Reaver of Karazhan - the shadow: the victim by default'),
('5503466','0','1','107','0','0','0','0','35','145','136','16','0','0','0','0','0','0','0','0','5503416','Dark Reaver of Karazhan - the shadow: a random player within 35 yd, not the victim, alive, in sight and attackable'),
('5503466','0','2','10','81266','5000','0','0','0','0','131','16','327680','5503491','-1','4','0','0','0','6.28318977355957','0','Dark Reaver of Karazhan - the Lurking Shadow at him, 5 s out-of-combat despawn');
DELETE FROM `creature_ai_scripts` WHERE `id`='5503467';
REPLACE INTO `creature_ai_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5503467','0','0','107','0','0','0','0','0','0','1','0','0','0','0','0','0','0','0','0','0','Dark Reaver of Karazhan - the wave: the victim by default'),
('5503467','0','1','107','0','0','0','0','35','145','136','16','0','0','0','0','0','0','0','0','5503416','Dark Reaver of Karazhan - the wave: a random player within 35 yd, not the victim, alive, in sight and attackable'),
('5503467','0','2','10','80937','5000','0','0','0','0','131','16','327680','5503490','-1','4','5','0','0','0','0','Dark Reaver of Karazhan - a Forlorn Spirit at the player, 5 yd off, 5 s out-of-combat despawn'),
('5503467','0','3','10','80937','5000','0','0','0','0','131','16','327680','5503490','-1','4','-5','0','0','0','0','Dark Reaver of Karazhan - a Forlorn Spirit at the player, 5 yd off, 5 s out-of-combat despawn'),
('5503467','0','4','10','80937','5000','0','0','0','0','131','16','327680','5503490','-1','4','0','5','0','0','0','Dark Reaver of Karazhan - a Forlorn Spirit at the player, 5 yd off, 5 s out-of-combat despawn'),
('5503467','0','5','10','80937','5000','0','0','0','0','131','16','327680','5503490','-1','4','0','-5','0','0','0','Dark Reaver of Karazhan - a Forlorn Spirit at the player, 5 yd off, 5 s out-of-combat despawn'),
('5503467','0','6','115','5503466','24001','0','32001','0','0','0','0','0','0','0','0','0','0','0','0','16000001','Dark Reaver of Karazhan - the shadow after this wave: 24-32 s (first slot, even waves)'),
('5503467','0','7','115','5503467','24001','0','32001','0','0','0','0','0','0','0','0','0','0','0','0','409407','Dark Reaver of Karazhan - the shadow after this wave: 24-32 s (second slot, odd waves)'),
('5503467','0','8','114','0','1','1','0','0','0','0','0','0','0','0','0','0','0','0','0','0','Dark Reaver of Karazhan - the wave counted'),
('5503467','0','9','114','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','0','531332','Dark Reaver of Karazhan - the count back to 0 after two');
