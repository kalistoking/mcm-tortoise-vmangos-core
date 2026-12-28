DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261228200000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261228200000');
-- Add your query below.

CREATE TABLE IF NOT EXISTS `race_opposite` (
  `race` tinyint(3) unsigned NOT NULL,
  `opposite_race` tinyint(3) unsigned NOT NULL COMMENT 'a race change turns a mount of race into one of this race; no row: the mount stays',
  PRIMARY KEY (`race`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `race_opposite` VALUES
(1, 2), (2, 1), (3, 8), (4, 5), (5, 4), (6, 6), (7, 6), (8, 3), (9, 9), (10, 9);

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
