-- riding is allowed in this instance
INSERT INTO `map_trait` (`map_id`, `mount_allowed`, `comment`) VALUES
(509, 1, 'Ruins of Ahn''Qiraj')
ON DUPLICATE KEY UPDATE `mount_allowed` = VALUES(`mount_allowed`);
