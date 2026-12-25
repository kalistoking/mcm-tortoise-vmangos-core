DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224190200');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224190200');
-- Add your query below.

-- unequipping Petrified Scarab removes none of its auras
INSERT IGNORE INTO `item_kept_aura` (`item_id`, `comment`) VALUES (21685, 'Petrified Scarab');

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
