-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `gossip_scripts` WHERE `id`=6249801;
INSERT INTO `gossip_scripts` (`id`,`delay`,`priority`,`command`,`datalong`,`datalong2`,`datalong3`,`datalong4`,`target_param1`,`target_param2`,`target_type`,`data_flags`,`dataint`,`dataint2`,`dataint3`,`dataint4`,`x`,`y`,`z`,`o`,`condition_id`,`comments`) VALUES
(6249801,0,0,32,209060,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Champion Razjal the Quick - the arena idle, or nothing'),
(6249801,0,1,37,5,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Farraki arena - the challenge (5 = 1)'),
(6249801,0,2,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Champion Razjal the Quick - remembers the challenger (the C++ starter)'),
(6249801,0,3,4,147,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,'Champion Razjal the Quick - no more gossip'),
(6249801,5,4,0,1,0,0,0,0,0,0,0,6249803,0,0,0,0,0,0,0,9938,'Champion Razjal the Quick - "You challenge me?..."'),
(6249801,5,5,37,5,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,9938,'Farraki arena - Kath\'zen (5 = 2)'),
(6249801,13,6,22,14,3,0,0,2589528,0,11,2,0,0,0,0,0,0,0,0,209062,'Kath\'zen the Brutal - hostile until the fight ends'),
(6249801,13,7,0,1,0,0,0,2589528,0,11,2,6249601,0,0,0,0,0,0,0,209062,'Kath\'zen the Brutal - his line'),
(6249801,13,8,49,1,0,0,0,2589528,0,11,2,0,0,0,0,0,0,0,0,209062,'Kath\'zen the Brutal - the zone into the fight'),
(6249801,13,9,26,0,0,0,0,2589528,0,11,3,0,0,0,0,0,0,0,0,209062,'Kath\'zen the Brutal - at the challenger'),
(6249801,43,10,22,14,3,0,0,2589527,0,11,2,0,0,0,0,0,0,0,0,209062,'Juthza the Cunning - hostile before the attack'),
(6249801,43,11,26,0,0,0,0,2589527,0,11,19,0,0,0,0,0,0,0,0,209062,'Juthza the Cunning - at the challenger'),
(6249801,43,14,39,2090017,0,0,0,0,0,0,4,100,0,0,0,0,0,0,0,209062,'Farraki arena - Juthza, 30 s on'),
(6249801,73,12,22,14,3,0,0,2589526,0,11,2,0,0,0,0,0,0,0,0,33004,'Champion Razjal the Quick - hostile before the attack'),
(6249801,73,13,26,0,0,0,0,2589526,0,11,19,0,0,0,0,0,0,0,0,33004,'Champion Razjal the Quick - at the challenger');
