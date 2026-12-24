-- riding is allowed in this instance
INSERT INTO `map_trait` (`map_id`, `mount_allowed`, `comment`) VALUES
(269, 1, 'Black Morass')
ON DUPLICATE KEY UPDATE `mount_allowed` = VALUES(`mount_allowed`);
