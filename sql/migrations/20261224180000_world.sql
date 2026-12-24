DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224180000');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224180000');
-- Add your query below.

-- Rules the core reads by id, for every install.

CREATE TABLE IF NOT EXISTS `transport_mount_spot` (
  `display_id` int(10) unsigned NOT NULL COMMENT 'transport game object display',
  `x` float NOT NULL, `y` float NOT NULL, `z` float NOT NULL COMMENT 'position on the deck',
  `radius` float NOT NULL,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`display_id`, `x`, `y`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `transport_mount_spot` VALUES
(3015, 6.21, 0.12, 14.05, 1.1, 'ship'),
(3015, -10.46, 6.62, 17.77, 1.0, 'ship'),
(3015, 1.55, -4.51, 11.30, 0.5, 'ship'),
(3031, -21.77, -7.90, -13.27, 1.1, 'zeppelin');

CREATE TABLE IF NOT EXISTS `race_ghost_form` (
  `known_spell` int(10) unsigned NOT NULL,
  `form_spell` int(10) unsigned NOT NULL COMMENT 'cast on a ghost that knows known_spell',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`known_spell`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `race_ghost_form` VALUES (20585, 20584, 'night elf wisp');

CREATE TABLE IF NOT EXISTS `race_change_spell` (
  `class` tinyint(3) unsigned NOT NULL,
  `race` tinyint(3) unsigned NOT NULL,
  `slot` tinyint(3) unsigned NOT NULL COMMENT 'a race change turns the old race''s spell of a slot into the new race''s',
  `spell_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`class`, `race`, `slot`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `race_change_spell` VALUES
(5, 1, 0, 13908),
(5, 1, 1, 13896),
(5, 5, 0, 2652),
(5, 5, 1, 2944),
(5, 3, 0, 13908),
(5, 3, 1, 6346),
(5, 4, 0, 10797),
(5, 4, 1, 2651),
(5, 8, 0, 9035),
(5, 8, 1, 18137),
(5, 10, 0, 46042),
(5, 10, 1, 46043),
(7, 6, 0, 45500),
(7, 8, 0, 45504),
(7, 2, 0, 45505);

CREATE TABLE IF NOT EXISTS `race_capital` (
  `race` tinyint(3) unsigned NOT NULL,
  `faction_id` int(10) unsigned NOT NULL COMMENT 'reputation of the capital',
  `map_id` int(10) unsigned NOT NULL, `zone_id` int(10) unsigned NOT NULL,
  `x` float NOT NULL, `y` float NOT NULL, `z` float NOT NULL, `o` float NOT NULL COMMENT 'home after a team change',
  PRIMARY KEY (`race`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `race_capital` VALUES
(1, 72, 0, 1519, -8867.68, 673.373, 97.9034, 0),
(2, 76, 1, 1637, 1633.33, -4439.11, 15.7588, 0),
(3, 47, 0, 1519, -8867.68, 673.373, 97.9034, 0),
(4, 69, 0, 1519, -8867.68, 673.373, 97.9034, 0),
(5, 68, 1, 1637, 1633.33, -4439.11, 15.7588, 0),
(6, 81, 1, 1637, 1633.33, -4439.11, 15.7588, 0),
(7, 47, 0, 1519, -8867.68, 673.373, 97.9034, 0),
(8, 76, 1, 1637, 1633.33, -4439.11, 15.7588, 0),
(9, 1001, 1, 1637, 1633.33, -4439.11, 15.7588, 0),
(10, 269, 0, 1519, -8867.68, 673.373, 97.9034, 0);

CREATE TABLE IF NOT EXISTS `vendor_discount_faction` (
  `faction_id` int(10) unsigned NOT NULL COMMENT 'its vendors give honor rank 3 and higher 10 % off',
  PRIMARY KEY (`faction_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `vendor_discount_faction` VALUES
(72), (47), (54), (69), (269), (730), (68), (76), (81), (530), (1001), (893), (729);

CREATE TABLE IF NOT EXISTS `item_kept_aura` (
  `item_id` int(10) unsigned NOT NULL COMMENT 'unequipping it removes no aura',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `item_kept_aura` VALUES (5522, 'Spellstone'), (13602, 'Greater Spellstone'), (13603, 'Major Spellstone');

CREATE TABLE IF NOT EXISTS `class_caster_rule` (
  `class` tinyint(3) unsigned NOT NULL,
  `spell_id` int(10) unsigned NOT NULL COMMENT '0: the default of the class',
  `caster` tinyint(3) unsigned NOT NULL COMMENT 'creature spell targeting treats the unit as a caster',
  PRIMARY KEY (`class`, `spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `class_caster_rule` VALUES
(1, 0, 0), (2, 0, 0), (2, 20216, 1), (3, 0, 1), (4, 0, 0), (5, 0, 1), (7, 0, 1), (7, 17364, 0),
(8, 0, 1), (9, 0, 1), (11, 0, 0), (11, 24858, 1), (11, 18562, 1);

CREATE TABLE IF NOT EXISTS `totem_threat_icon` (
  `icon_id` int(10) unsigned NOT NULL COMMENT 'a totem whose spell has this icon draws threat',
  PRIMARY KEY (`icon_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `totem_threat_icon` VALUES (33), (37), (680), (689);

CREATE TABLE IF NOT EXISTS `ghost_sight_aura` (
  `spell_id` int(10) unsigned NOT NULL COMMENT 'who has this aura is unseen by the living',
  PRIMARY KEY (`spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `ghost_sight_aura` VALUES (9036);

CREATE TABLE IF NOT EXISTS `pet_dismiss_sound` (
  `summon_spell` int(10) unsigned NOT NULL,
  `model_id` int(10) unsigned NOT NULL COMMENT 'model whose dismiss sound the summoned pet uses',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`summon_spell`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
INSERT IGNORE INTO `pet_dismiss_sound` VALUES (688, 11, 'Imp');

ALTER TABLE `gameobject_trait`
  ADD COLUMN IF NOT EXISTS `kept_by_client` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'stays visible at any distance once seen' AFTER `custom_anim`;
INSERT INTO `gameobject_trait` (`id`, `id_is_display`, `kept_by_client`, `comment`) VALUES (181223, 0, 1, 'Naxxramas necropolis')
  ON DUPLICATE KEY UPDATE `kept_by_client` = 1;

INSERT INTO `spell_extra_flag` (`spell_id`, `flags`, `comment`) VALUES
(2836, 67108864, 'Detect Traps is no stealth detection'),
(19977, 268435456, 'Blessing of Light: one per target'),
(19978, 268435456, 'Blessing of Light: one per target'),
(19979, 268435456, 'Blessing of Light: one per target'),
(25890, 268435456, 'Greater Blessing of Light: one per target'),
(20424, 536870912, 'Seal of Command takes no bonus twice')
  ON DUPLICATE KEY UPDATE `flags` = `flags` | VALUES(`flags`);

-- only where the spell exists: the loader reports a row without one
INSERT INTO `spell_extra_flag` (`spell_id`, `flags`, `comment`)
SELECT 41592, 134217728, 'Frostmane Ritual heals of several casters stack' FROM DUAL
  WHERE EXISTS (SELECT 1 FROM `spell_template` WHERE `entry` = 41592)
  ON DUPLICATE KEY UPDATE `flags` = `flags` | 134217728;

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
