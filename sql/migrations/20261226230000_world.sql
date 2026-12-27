DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261226230000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261226230000');
-- Add your query below.

-- A map can run its own clock: the one a player sees there and the one a local time condition reads
ALTER TABLE `map_trait`
  ADD COLUMN IF NOT EXISTS `time_offset` int(11) NOT NULL DEFAULT 0 COMMENT 'seconds the clock of the map is ahead of the server''s' AFTER `no_movement_sample`;
INSERT INTO `map_trait` (`map_id`, `time_offset`, `comment`) VALUES (1, 43200, 'Kalimdor: the clock is 12 hours ahead')
ON DUPLICATE KEY UPDATE `time_offset` = 43200;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
