-- Arathi Basin rules the core reads
INSERT INTO `map_trait` (`map_id`, `hidden_in_who`, `comment`) VALUES
(529, 1, 'Arathi Basin')
ON DUPLICATE KEY UPDATE `hidden_in_who` = VALUES(`hidden_in_who`);

REPLACE INTO `movement_forbidden_area` (`map_id`, `team`, `waiting_battleground_only`, `airborne_allowed`, `axis`, `above`, `value`, `comment`) VALUES
(529, 469, 1, 0, 0, 0, 1270, 'Alliance outside its start area'),
(529, 67, 1, 0, 0, 1, 730, 'Horde outside its start area');
