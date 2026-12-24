-- riding is allowed in this instance
INSERT INTO `map_trait` (`map_id`, `mount_allowed`, `comment`) VALUES
(807, 1, 'Emerald Sanctum')
ON DUPLICATE KEY UPDATE `mount_allowed` = VALUES(`mount_allowed`);
