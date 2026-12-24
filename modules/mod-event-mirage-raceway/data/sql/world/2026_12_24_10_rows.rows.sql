-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `generic_scripts` WHERE `id`='5502915';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5502915','0','0','10','50513','300000','0','0','0','0','0','0','327682','0','0','10','0','0','0','0','0','Mirage Raceway - a sheep at the marker, as the manager summons it');
DELETE FROM `generic_scripts` WHERE `id`='5502916';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5502916','0','0','10','5502905','0','0','0','0','0','0','6','327680','5502918','0','8','0','0','0','0','0','Mirage Raceway - a speed bonus trigger at the marker');
