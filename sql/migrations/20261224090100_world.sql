DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224090100');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224090100');
-- Add your query below.

-- Messages of the removed built-in battleground bots.
DELETE FROM `mangos_string` WHERE `entry` IN (180, 181, 185, 186) AND `content_default` LIKE '%battlebot%';

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
