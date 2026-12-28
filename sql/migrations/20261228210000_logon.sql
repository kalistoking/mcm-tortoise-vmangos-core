DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261228210000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261228210000');
-- Add your query below.

-- The failed login count the autoban reads (WrongPass.MaxCount).
ALTER TABLE `account` ADD COLUMN IF NOT EXISTS `failed_logins` int(11) unsigned NOT NULL DEFAULT 0;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
