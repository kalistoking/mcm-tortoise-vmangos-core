DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224160500');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224160500');
-- Add your query below.

-- Tables and rows for the rules the engine reads about places, transports, services, forms and spells, for every
-- install: the modules' own rows need these tables.

CREATE TABLE IF NOT EXISTS `map_trait` (
  `map_id` int(10) unsigned NOT NULL,
  `mount_allowed` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a dungeon or raid one may ride in',
  `drop_unreachable_threat` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a creature drops the threat of a victim it cannot reach',
  `undermap_z` float NOT NULL DEFAULT 0 COMMENT 'a player below this height is under the map; 0 is none',
  `login_exit_map` int(11) NOT NULL DEFAULT -1 COMMENT 'where a player who cannot be put back goes, for a map without an exit trigger; -1 is none',
  `login_exit_x` float NOT NULL DEFAULT 0,
  `login_exit_y` float NOT NULL DEFAULT 0,
  `login_exit_z` float NOT NULL DEFAULT 0,
  `login_exit_o` float NOT NULL DEFAULT 0,
  `hidden_in_who` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'from inside, /who does not show the players of another instance of the zone',
  `no_movement_sample` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'ServerTools restarts its movement sample here',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`map_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `movement_forbidden_area` (
  `map_id` int(10) unsigned NOT NULL,
  `team` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '469 Alliance, 67 Horde, 0 both',
  `waiting_battleground_only` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'only before the battleground starts',
  `airborne_allowed` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a jumping or falling player is left alone',
  `axis` tinyint(3) unsigned NOT NULL COMMENT '0 x, 1 y, 2 z',
  `above` tinyint(3) unsigned NOT NULL COMMENT '1: forbidden above the value, 0: below it',
  `value` float NOT NULL,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`map_id`, `team`, `axis`, `above`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `movement_transport_area` (
  `zone_id` int(10) unsigned NOT NULL,
  `area_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 is the whole zone',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`zone_id`, `area_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `wmo_group_flag` (
  `map_id` int(11) NOT NULL DEFAULT -1 COMMENT '-1 is every map',
  `root_id` int(11) NOT NULL DEFAULT -1 COMMENT '-1 is every WMO',
  `group_id` int(11) NOT NULL DEFAULT -1 COMMENT '-1 is every group',
  `mogp_flags` int(10) unsigned NOT NULL COMMENT 'replaces the flags of the client data when the core tells indoors from outdoors',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`map_id`, `root_id`, `group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

ALTER TABLE `gameobject_trait`
  ADD COLUMN IF NOT EXISTS `use_needs_los` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a button that is used only in line of sight (rows by display id)',
  ADD COLUMN IF NOT EXISTS `no_transport_path` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'a transport display with no model to path on (rows by display id)',
  ADD COLUMN IF NOT EXISTS `respawn_delay` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'respawn delay in seconds when a battleground spawns the object (rows by entry)';

CREATE TABLE IF NOT EXISTS `transport_path_refresh` (
  `path_id` int(10) unsigned NOT NULL COMMENT 'taxi path',
  `keyframe` int(10) unsigned NOT NULL COMMENT 'the client is told about the transport again here',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`path_id`, `keyframe`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `auction_house_faction` (
  `faction_template` int(10) unsigned NOT NULL,
  `house_id` int(10) unsigned NOT NULL COMMENT 'AuctionHouse.dbc',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`faction_template`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `trainer_refusal_text` (
  `trainer_type` int(10) unsigned NOT NULL COMMENT '0 class, 1 mounts, 2 tradeskills, 3 pets',
  `trainer_class` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'creature_template.trainer_class; for mount trainers compared as a race id; 0 for types 2 and 3',
  `npc_text` int(10) unsigned NOT NULL,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`trainer_type`, `trainer_class`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `faction_fallback` (
  `faction_template` int(10) unsigned NOT NULL COMMENT 'a faction template a script sets that the server''s patch may not have',
  `fallback` int(10) unsigned NOT NULL COMMENT 'the one used then',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`faction_template`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `shapeshift_display` (
  `form` int(10) unsigned NOT NULL,
  `native_model` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'CreatureModelData id of the native model; 0 is every other',
  `display_alliance` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'a player of the Alliance',
  `display_horde` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'a player of the Horde',
  `display_creature` int(11) NOT NULL DEFAULT 0 COMMENT 'a creature; -1: by the team of its race, as a player',
  `scale` float NOT NULL DEFAULT 1,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`form`, `native_model`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_chain_correction` (
  `spell_id` int(10) unsigned NOT NULL,
  `forward_spell_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'the next rank; 0 leaves the spell out of the chains',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_trait` (
  `spell_id` int(10) unsigned NOT NULL,
  `flag` int(10) unsigned NOT NULL COMMENT 'one bit of enum SpellExtraFlags, added to spell_extra_flag.flags',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`, `flag`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `duel_arena_area` (
  `area_id` int(10) unsigned NOT NULL,
  `outer_ring` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT '0 the arena floor, 1 the ring around it, counted only where asked',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`area_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

ALTER TABLE `spell_mod`
  ADD COLUMN IF NOT EXISTS `speed` float NOT NULL DEFAULT -1 COMMENT '-1 keeps the value of spell_template';

-- ---------------------------------------------- client and world data every install needs
REPLACE INTO `map_trait` (`map_id`, `no_movement_sample`, `comment`) VALUES
(369, 1, 'Deeprun Tram');

REPLACE INTO `movement_transport_area` (`zone_id`, `area_id`, `comment`) VALUES
(1497, 1497, 'Undercity lift'),
(2257, 0, 'Deeprun Tram'),
(400, 485, 'Thousand Needles lift');

-- both values read as indoors (flags & 0xf000 = 0x2000), as the core always did
REPLACE INTO `wmo_group_flag` (`map_id`, `root_id`, `group_id`, `mogp_flags`, `comment`) VALUES
(-1, -1, 19307, 10757, 'Warsong Gulch entrance'),
(-1, -1, 19343, 10757, 'Warsong Gulch entrance');

INSERT INTO `gameobject_trait` (`id`, `id_is_display`, `use_needs_los`, `comment`) VALUES
(295, 1, 1, 'Lever: used only in line of sight')
ON DUPLICATE KEY UPDATE `use_needs_los` = VALUES(`use_needs_los`);

INSERT INTO `gameobject_trait` (`id`, `id_is_display`, `no_transport_path`, `comment`) VALUES
(462, 1, 1, 'Transport with no model to path on'),
(562, 1, 1, 'Transport with no model to path on')
ON DUPLICATE KEY UPDATE `no_transport_path` = VALUES(`no_transport_path`);

REPLACE INTO `transport_path_refresh` (`path_id`, `keyframe`, `comment`) VALUES
(303, 12, 'Feathermoon ferry'),
(293, 12, 'Teldrassil ferry');

REPLACE INTO `auction_house_faction` (`faction_template`, `house_id`, `comment`) VALUES
(11, 1, 'Human'), (12, 1, 'Human'),
(29, 6, 'Orc'), (85, 6, 'Orc'),
(55, 2, 'Dwarf'), (57, 2, 'Dwarf'),
(68, 4, 'Undead'), (71, 4, 'Undead'),
(79, 3, 'Night Elf'), (80, 3, 'Night Elf'),
(104, 5, 'Tauren'), (105, 5, 'Tauren'),
(120, 7, 'Booty Bay'),
(474, 7, 'Gadgetzan'),
(534, 2, 'Alliance generic'),
(855, 7, 'Everlook');

REPLACE INTO `trainer_refusal_text` (`trainer_type`, `trainer_class`, `npc_text`, `comment`) VALUES
(0, 1, 4985, 'Warrior trainer'), (0, 2, 1635, 'Paladin trainer'), (0, 3, 10090, 'Hunter trainer'),
(0, 4, 4797, 'Rogue trainer'), (0, 5, 4436, 'Priest trainer'), (0, 7, 5003, 'Shaman trainer'),
(0, 8, 328, 'Mage trainer'), (0, 9, 5836, 'Warlock trainer'), (0, 11, 4913, 'Druid trainer'),
(1, 1, 5861, 'Human mounts'), (1, 2, 5863, 'Orc mounts'), (1, 3, 5865, 'Dwarf mounts'),
(1, 4, 5862, 'Night Elf mounts'), (1, 5, 624, 'Undead mounts'), (1, 6, 5864, 'Tauren mounts'),
(1, 7, 4881, 'Gnome mounts'), (1, 8, 5816, 'Troll mounts'), (1, 9, 5861, 'Goblin mounts'),
(1, 10, 5861, 'High Elf mounts'),
(2, 0, 11031, 'Tradeskill trainer without the required skill'),
(3, 0, 3620, 'Pet trainer');

REPLACE INTO `faction_fallback` (`faction_template`, `fallback`, `comment`) VALUES
(1621, 150, 'Theramore duel, blue team: added in 1.10'),
(1622, 168, 'Theramore duel, red team: added in 1.10');

REPLACE INTO `shapeshift_display` (`form`, `native_model`, `display_alliance`, `display_horde`, `display_creature`, `scale`, `comment`) VALUES
(1, 0, 892, 8571, 892, 0.8, 'Cat'),
(2, 0, 864, 864, 864, 1, 'Tree'),
(3, 0, 632, 632, 632, 0.8, 'Travel'),
(4, 0, 2428, 2428, 2428, 0.8, 'Aquatic'),
(5, 0, 2281, 2289, 2281, 1, 'Bear'),
(7, 0, 10045, 0, -1, 1, 'Ghoul'),
(8, 0, 2281, 2289, 2281, 1, 'Dire Bear'),
(9, 0, 2451, 864, 15374, 1, 'Tree of Life'),
(14, 0, 902, 902, 902, 1, 'Creature bear'),
(14, 55, 2281, 2281, 2281, 1, 'Creature bear, night elf'),
(14, 56, 2281, 2281, 2281, 1, 'Creature bear, night elf'),
(14, 59, 2289, 2289, 2289, 1, 'Creature bear, tauren'),
(14, 60, 2289, 2289, 2289, 1, 'Creature bear, tauren'),
(16, 0, 4613, 4613, 4613, 0.8, 'Ghost Wolf'),
(31, 0, 15374, 15375, 15374, 1, 'Moonkin'),
(32, 0, 16031, 16031, 16031, 1, 'Spirit of Redemption');

REPLACE INTO `spell_chain_correction` (`spell_id`, `forward_spell_id`, `comment`) VALUES
(2366, 2368, 'Herb Gathering: the client data names no next rank'),
(20154, 0, 'Seal of Righteousness: a chain would double it in the spellbook');

INSERT INTO `spell_mod` (`Id`, `speed`, `Comment`) VALUES
(1543, 0, 'Flare: no travel time')
ON DUPLICATE KEY UPDATE `speed` = VALUES(`speed`);
INSERT INTO `spell_mod` (`Id`, `speed`, `Comment`) VALUES
(20424, 10, 'Seal of Command proc: minor delay')
ON DUPLICATE KEY UPDATE `speed` = VALUES(`speed`);

INSERT INTO `spell_effect_mod` (`Id`, `EffectIndex`, `EffectItemType`, `Comment`) VALUES
(20216, 0, 2149588992, 'Divine Favor: mask that takes in the Holy Light base spell')
ON DUPLICATE KEY UPDATE `EffectItemType` = VALUES(`EffectItemType`);

-- Spell traits that follow from the client data of the spells, taken from the rows the server loads
-- 0x10000 pets cast it on their own only while fighting
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x10000, 'pet autocast only in combat' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellIconId` = 153;
-- 0x40000 a heal over time on another unit ends with its caster
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x40000, 'ends with the life of its caster' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellVisual1` = 163;
-- 0x100000 priest-family food buffs
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x100000, 'Well Fed buff of the priest family' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellFamilyName` = 6 AND `spellIconId` IN (52, 79);
-- 0x1000000 a trainer's spell the player casts on himself
INSERT IGNORE INTO `spell_trait` (`spell_id`, `flag`, `comment`)
SELECT `entry`, 0x1000000, 'trainer spell cast by the player' FROM `spell_template` t
WHERE `build` = (SELECT MAX(`build`) FROM `spell_template` u WHERE u.`entry` = t.`entry` AND u.`build` <= 5875)
  AND `spellVisual1` = 222;
-- 0x800000 the enchant's data asks for a weapon, it goes on a cloak
REPLACE INTO `spell_trait` (`spell_id`, `flag`, `comment`) VALUES
(13419, 0x800000, 'Enchant Cloak - Minor Agility: any item class');

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
