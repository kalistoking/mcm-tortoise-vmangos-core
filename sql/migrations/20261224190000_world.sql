DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224190000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224190000');
-- Add your query below.

-- the mid-course refresh belongs to the Rut'theran - Auberdine ship (path 117), the Feathermoon ferry (122)
-- and the Orgrimmar - Thunder Bluff zeppelin (295); no transport uses 303 or 293
DELETE FROM `transport_path_refresh` WHERE `path_id` IN (303, 293);
REPLACE INTO `transport_path_refresh` (`path_id`, `keyframe`, `comment`) VALUES
(117, 12, 'Teldrassil ferry'),
(122, 12, 'Feathermoon ferry'),
(295, 12, 'Orgrimmar - Thunder Bluff zeppelin');

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
