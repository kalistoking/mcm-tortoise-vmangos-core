DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224190300');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224190300');
-- Add your query below.

-- Piercing Shots is a bleed laid by a shot already paid for; it takes no ammunition of its own
INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`) VALUES (51514, 128, 'takes no ammo')
ON DUPLICATE KEY UPDATE `traits` = `traits` | 128;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
