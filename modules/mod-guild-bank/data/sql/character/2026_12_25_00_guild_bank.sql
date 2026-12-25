-- the guild bank of mod-guild-bank: the tables of the Tortoise core
CREATE TABLE IF NOT EXISTS `guild_bank` (
  `guildid` int(10) unsigned NOT NULL,
  `guid` int(11) NOT NULL,
  `isInferno` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `tab` int(10) unsigned NOT NULL DEFAULT 0,
  `slot` tinyint(3) unsigned NOT NULL,
  `item_template` int(10) unsigned NOT NULL,
  `creatorGuid` int(10) unsigned NOT NULL DEFAULT 0,
  `giftCreatorGuid` int(10) unsigned NOT NULL DEFAULT 0,
  `count` int(10) unsigned NOT NULL DEFAULT 0,
  `duration` int(11) NOT NULL DEFAULT 0,
  `charges` tinytext CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL,
  `flags` mediumint(8) unsigned NOT NULL DEFAULT 0,
  `enchantments` text CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `randomPropertyId` smallint(6) NOT NULL DEFAULT 0,
  `transmogrifyId` int(10) unsigned NOT NULL DEFAULT 0,
  `durability` smallint(5) unsigned NOT NULL DEFAULT 0,
  `text` int(10) unsigned NOT NULL DEFAULT 0,
  `generated_loot` tinyint(4) DEFAULT 0,
  UNIQUE KEY `guildidandguidandinferno` (`guildid`,`guid`,`isInferno`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `guild_bank_log` (
  `log_id` int(11) NOT NULL AUTO_INCREMENT,
  `isInferno` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `guildid` int(11) NOT NULL,
  `player` int(11) NOT NULL,
  `action` int(11) NOT NULL,
  `tab` int(11) NOT NULL DEFAULT 1,
  `item` int(11) NOT NULL,
  `randomPropertyId` int(11) NOT NULL DEFAULT 0,
  `enchant` int(11) NOT NULL DEFAULT 0,
  `count` int(11) NOT NULL,
  `stamp` bigint(20) NOT NULL,
  PRIMARY KEY (`log_id`) USING BTREE,
  KEY `stamp` (`stamp`,`isInferno`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

CREATE TABLE IF NOT EXISTS `guild_bank_money` (
  `guildid` int(11) NOT NULL,
  `isInferno` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `money` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`guildid`,`isInferno`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

CREATE TABLE IF NOT EXISTS `guild_bank_tabs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `guildid` int(11) NOT NULL,
  `isInferno` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `tabs` int(11) NOT NULL DEFAULT 0,
  `name1` varchar(64) NOT NULL DEFAULT 'Tab1',
  `name2` varchar(64) NOT NULL DEFAULT 'Tab2',
  `name3` varchar(64) NOT NULL DEFAULT 'Tab3',
  `name4` varchar(64) NOT NULL DEFAULT 'Tab4',
  `name5` varchar(64) NOT NULL DEFAULT 'Tab5',
  `icon1` varchar(128) NOT NULL DEFAULT 'inv_misc_bag_08',
  `icon2` varchar(128) NOT NULL DEFAULT 'inv_misc_bag_05',
  `icon3` varchar(128) NOT NULL DEFAULT 'inv_misc_bag_03',
  `icon4` varchar(128) NOT NULL DEFAULT 'inv_misc_bag_06',
  `icon5` varchar(128) NOT NULL DEFAULT 'inv_misc_bag_02',
  `withdrawal1` int(11) NOT NULL DEFAULT 0,
  `withdrawal2` int(11) NOT NULL DEFAULT 0,
  `withdrawal3` int(11) NOT NULL DEFAULT 0,
  `withdrawal4` int(11) NOT NULL DEFAULT 0,
  `withdrawal5` int(11) NOT NULL DEFAULT 0,
  `minrank1` int(11) NOT NULL DEFAULT 0,
  `minrank2` int(11) NOT NULL DEFAULT 0,
  `minrank3` int(11) NOT NULL DEFAULT 0,
  `minrank4` int(11) NOT NULL DEFAULT 0,
  `minrank5` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;
