DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224090000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224090000');
-- Add your query below.

-- The core has no bots of its own: bots come from a module, which keeps its own tables.
DROP TABLE IF EXISTS `playerbot`;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
