-- Dragonmaw Retreat with the rows standing in for instance_dragonmaw_retreat: the map had no instance data (no
-- `instance_data_slot` row), so the Enchanters' count was never kept and Searistrasz's Enchanting Flames never
-- came on or off. Slot 2 is the C++'s own (DATA_DRAGONMAW_ENCHANTERS_DEAD), saved as it counts.
DELETE FROM `instance_data_slot` WHERE `map`=816 AND `slot`=2;
INSERT INTO `instance_data_slot` (`map`,`slot`,`flags`,`name`) VALUES
(816,2,0,'Dragonmaw Enchanters dead (count)');
