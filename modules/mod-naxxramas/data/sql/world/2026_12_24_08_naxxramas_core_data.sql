-- Naxxramas has no exit trigger: where a player who cannot be put back in goes
INSERT INTO `map_trait` (`map_id`, `login_exit_map`, `login_exit_x`, `login_exit_y`, `login_exit_z`, `login_exit_o`, `comment`) VALUES
(533, 0, 3362.15, -3379.35, 144.782, 6.28319, 'Naxxramas')
ON DUPLICATE KEY UPDATE `login_exit_map` = VALUES(`login_exit_map`), `login_exit_x` = VALUES(`login_exit_x`), `login_exit_y` = VALUES(`login_exit_y`), `login_exit_z` = VALUES(`login_exit_z`), `login_exit_o` = VALUES(`login_exit_o`);
