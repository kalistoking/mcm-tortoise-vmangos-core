-- Warsong Gulch rules the core reads
INSERT INTO `map_trait` (`map_id`, `undermap_z`, `hidden_in_who`, `comment`) VALUES
(489, 250, 1, 'Warsong Gulch')
ON DUPLICATE KEY UPDATE `undermap_z` = VALUES(`undermap_z`), `hidden_in_who` = VALUES(`hidden_in_who`);

REPLACE INTO `movement_forbidden_area` (`map_id`, `team`, `waiting_battleground_only`, `airborne_allowed`, `axis`, `above`, `value`, `comment`) VALUES
(489, 0, 0, 1, 2, 1, 380, 'only reachable with malfunctioning engineering items'),
(489, 469, 1, 0, 0, 0, 1490, 'Alliance outside its start area'),
(489, 67, 1, 0, 0, 1, 957, 'Horde outside its start area');
