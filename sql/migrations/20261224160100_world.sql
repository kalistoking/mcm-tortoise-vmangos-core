DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224160100');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224160100');
-- Add your query below.

-- Columns the core reads at startup for what it does differently for single spells and objects, and their
-- rows. The rows are picked from the install's own spell_template, so custom spells are covered where they exist.
IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'spell_extra_flag' AND COLUMN_NAME = 'traits') THEN
ALTER TABLE `spell_extra_flag` ADD COLUMN `traits` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'core enum SpellTraits' AFTER `negative_effects`;
END IF;
IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'spell_extra_flag' AND COLUMN_NAME = 'dispel_max_level') THEN
ALTER TABLE `spell_extra_flag` ADD COLUMN `dispel_max_level` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'highest poison spell level a dispel removes, 0 any' AFTER `traits`;
END IF;
IF NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'gameobject_trait' AND COLUMN_NAME = 'loot_ignores_los') THEN
ALTER TABLE `gameobject_trait` ADD COLUMN `loot_ignores_los` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a chest opened without line of sight' AFTER `custom_anim`;
END IF;

-- the spell rows the server loads (the latest build up to 1.12.1)
DROP TEMPORARY TABLE IF EXISTS `tmp_trait_spell`;
CREATE TEMPORARY TABLE `tmp_trait_spell` AS
SELECT `t`.`entry`, `t`.`spellIconId` AS `icon`, `t`.`spellVisual1` AS `visual`, `t`.`spellFamilyName` AS `family`, `t`.`spellFamilyFlags` AS `mask`
FROM `spell_template` `t`
WHERE `t`.`build` = (SELECT MAX(`b`.`build`) FROM `spell_template` `b` WHERE `b`.`entry` = `t`.`entry` AND `b`.`build` <= 5875);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000001, 'triggers procs' FROM `tmp_trait_spell`
WHERE `entry` IN (20424, 25997) OR (`family` = 10 AND `mask` = 0 AND `icon` = 25)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000002, 'no ranged proc flags' FROM `tmp_trait_spell`
WHERE `entry` IN (2094, 23577)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000004, 'procs as area spell' FROM `tmp_trait_spell`
WHERE `family` = 5 AND (`mask` & 0x40) <> 0 AND `icon` = 937
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000008, 'proc spell in base points' FROM `tmp_trait_spell`
WHERE `entry` IN (19993)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000010, 'melee procs' FROM `tmp_trait_spell`
WHERE ((`mask` & 0x400) <> 0 AND `icon` = 25) OR (`family` = 10 AND `icon` = 561 AND `visual` = 0)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000020, 'acts on unseen targets' FROM `tmp_trait_spell`
WHERE `entry` IN (6358)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000040, 'start sent as triggered' FROM `tmp_trait_spell`
WHERE `entry` IN (25648)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000080, 'takes no ammo' FROM `tmp_trait_spell`
WHERE `entry` IN (2094, 13099, 13119, 23577)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000100, 'may help a duelist' FROM `tmp_trait_spell`
WHERE `entry` IN (28697)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000200, 'refused on a pending duel' FROM `tmp_trait_spell`
WHERE `entry` IN (7266)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000400, 'battleground portal' FROM `tmp_trait_spell`
WHERE `entry` IN (45407)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00000800, 'may summon the caster' FROM `tmp_trait_spell`
WHERE `entry` IN (7720)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00001000, 'autocast when attacked' FROM `tmp_trait_spell`
WHERE `family` = 5 AND (`mask` & 0x800000) <> 0 AND `visual` = 289
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00002000, 'ignores creature type' FROM `tmp_trait_spell`
WHERE `entry` IN (2641, 23356)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00004000, 'any creature, no players' FROM `tmp_trait_spell`
WHERE `entry` IN (603)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00008000, 'never hits players' FROM `tmp_trait_spell`
WHERE `entry` IN (25099, 27745)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00010000, 'rear cone' FROM `tmp_trait_spell`
WHERE `visual` = 3879
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00020000, 'narrow cone' FROM `tmp_trait_spell`
WHERE `visual` IN (7441, 7619)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00040000, 'keeps stealth' FROM `tmp_trait_spell`
WHERE `icon` IN (103, 250, 252)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00080000, 'area leaves out PvP players' FROM `tmp_trait_spell`
WHERE `entry` IN (7353, 7358)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00100000, 'ranged hit only' FROM `tmp_trait_spell`
WHERE `entry` IN (22780)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00200000, 'execute that can miss' FROM `tmp_trait_spell`
WHERE `entry` IN (20647)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00400000, 'spell magnet takes it' FROM `tmp_trait_spell`
WHERE `visual` = 7250
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x00800000, 'targets an edible corpse' FROM `tmp_trait_spell`
WHERE `entry` IN (20577)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x01000000, 'client cooldown cleared on failure' FROM `tmp_trait_spell`
WHERE `entry` IN (18540)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `traits`, `comment`)
SELECT `entry`, 0x02000000, 'owner passes creature type checks' FROM `tmp_trait_spell`
WHERE `entry` IN (8179)
ON DUPLICATE KEY UPDATE `traits` = `traits` | VALUES(`traits`);

INSERT INTO `spell_extra_flag` (`spell_id`, `dispel_max_level`, `comment`)
SELECT `entry`, 25, 'anti-venom cap' FROM `tmp_trait_spell` WHERE `entry` = 7932
ON DUPLICATE KEY UPDATE `dispel_max_level` = VALUES(`dispel_max_level`);

INSERT INTO `spell_extra_flag` (`spell_id`, `dispel_max_level`, `comment`)
SELECT `entry`, 35, 'anti-venom cap' FROM `tmp_trait_spell` WHERE `entry` = 7933
ON DUPLICATE KEY UPDATE `dispel_max_level` = VALUES(`dispel_max_level`);

INSERT INTO `spell_extra_flag` (`spell_id`, `dispel_max_level`, `comment`)
SELECT `entry`, 60, 'anti-venom cap' FROM `tmp_trait_spell` WHERE `entry` = 23786
ON DUPLICATE KEY UPDATE `dispel_max_level` = VALUES(`dispel_max_level`);

DROP TEMPORARY TABLE `tmp_trait_spell`;

INSERT INTO `gameobject_trait` (`id`, `id_is_display`, `loot_ignores_los`, `comment`) VALUES (160845, 0, 1, 'Dark Coffer')
ON DUPLICATE KEY UPDATE `loot_ignores_los` = 1;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
