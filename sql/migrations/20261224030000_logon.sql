DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224030000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224030000');
-- Add your query below.

-- Client fingerprint bans (.ban fingerprint) and fingerprints whose accounts are banned as they show up (.ban banprint).
CREATE TABLE IF NOT EXISTS `fingerprint_banned` (
  `fingerprint` bigint(20) NOT NULL DEFAULT 0,
  `bandate` bigint(20) NOT NULL DEFAULT 0,
  `unbandate` bigint(20) NOT NULL DEFAULT 0,
  `bannedby` varchar(50) NOT NULL,
  `banreason` varchar(255) NOT NULL,
  PRIMARY KEY (`fingerprint`,`bandate`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `fingerprint_autoban` (
  `fingerprint` bigint(20) NOT NULL DEFAULT 0,
  `banreason` varchar(255) NOT NULL DEFAULT 'Unknown',
  PRIMARY KEY (`fingerprint`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
