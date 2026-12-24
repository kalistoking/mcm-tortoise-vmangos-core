-- Alterac Valley rules the core reads
INSERT INTO `map_trait` (`map_id`, `drop_unreachable_threat`, `hidden_in_who`, `comment`) VALUES
(30, 1, 1, 'Alterac Valley')
ON DUPLICATE KEY UPDATE `drop_unreachable_threat` = VALUES(`drop_unreachable_threat`), `hidden_in_who` = VALUES(`hidden_in_who`);

REPLACE INTO `movement_forbidden_area` (`map_id`, `team`, `waiting_battleground_only`, `airborne_allowed`, `axis`, `above`, `value`, `comment`) VALUES
(30, 469, 1, 0, 0, 0, 770, 'Alliance outside its start area'),
(30, 67, 1, 0, 1, 1, -540, 'Horde outside its start area');

-- both values read as indoors (flags & 0xf000 = 0x2000), as the core always did
REPLACE INTO `wmo_group_flag` (`map_id`, `root_id`, `group_id`, `mogp_flags`, `comment`) VALUES
(30, 0, -1, 10245, 'Alterac Valley tunnels and towers'),
(30, 4013, -1, 10245, 'Alterac Valley tunnels and towers'),
(30, 4193, -1, 10245, 'Alterac Valley tunnels and towers'),
(30, 4293, -1, 10245, 'Alterac Valley tunnels and towers');

INSERT INTO `gameobject_trait` (`id`, `id_is_display`, `respawn_delay`, `comment`) VALUES
(178786, 0, 60, 'Coldtooth Supplies'),
(178787, 0, 60, 'Coldtooth Supplies'),
(178788, 0, 60, 'Irondeep Supplies'),
(178789, 0, 60, 'Irondeep Supplies')
ON DUPLICATE KEY UPDATE `respawn_delay` = VALUES(`respawn_delay`);
