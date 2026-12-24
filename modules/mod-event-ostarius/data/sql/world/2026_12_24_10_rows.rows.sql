-- Rows of this module: what stands in for its C++ where the module's C++ switch is off (the installer applies
-- *.rows.sql only there). Idempotent.
DELETE FROM `generic_scripts` WHERE `id`='5503801';
REPLACE INTO `generic_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
('5503801','0','2','114','2','1','1','0','0','0','0','2','0','0','0','0','0','0','0','0','0','Defense Portal - Ostarius lists the construct'),
('5503801','0','0','32','5503833','0','1','0','0','0','0','2','0','0','0','0','0','0','0','0','0','Defense Portal - 50 constructs listed: nothing more'),
('5503801','0','1','10','80938','10000','0','0','0','0','0','10','327682','5503802','-1','2','0','0','0','0','0','Defense Portal - Ostarius summons a Gate Construct on it, 10 s or corpse');
