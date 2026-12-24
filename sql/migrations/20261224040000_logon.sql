DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224040000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224040000');
-- Add your query below.

-- What the account analyser reads: logins per address, and the hardware prints that are watched or auto banned.
CREATE TABLE IF NOT EXISTS `account_ip_logins` (
  `account_id` int(10) unsigned NOT NULL,
  `account_ip` varchar(32) NOT NULL DEFAULT '0.0.0.0',
  `login_count` int(10) unsigned NOT NULL DEFAULT 0,
  PRIMARY KEY (`account_id`,`account_ip`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `hwprint_autobans` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `extendedPrint` bigint(20) unsigned NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `hwprint_marks` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `extendedPrint` bigint(20) unsigned NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
