DROP PROCEDURE IF EXISTS add_migration;
DELIMITER ??
CREATE PROCEDURE `add_migration`()
BEGIN
DECLARE v INT DEFAULT 1;
SET v = (SELECT COUNT(*) FROM `migrations` WHERE `id`='20261224150300');
IF v = 0 THEN
INSERT INTO `migrations` VALUES ('20261224150300');
-- Add your query below.

-- Tables the core reads at startup and their rows. Every install applies this, whatever modules or world
-- database it uses; rows already there (from the database repository) are left as they are.

CREATE TABLE IF NOT EXISTS `spell_debuff_limit` (
  `spell_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'first rank of the spell; 0 matches by family',
  `spell_family` int(10) unsigned NOT NULL DEFAULT 0,
  `family_mask` bigint(20) unsigned NOT NULL DEFAULT 0,
  `score` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT '0 is pushed off the visible debuff slots first',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`, `spell_family`, `family_mask`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_extra_flag` (
  `spell_id` int(10) unsigned NOT NULL,
  `flags` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'core enum SpellExtraFlags',
  `positive_effects` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'bit per effect index that is positive',
  `negative_effects` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'bit per effect index that is negative',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `gameobject_trait` (
  `id` int(10) unsigned NOT NULL COMMENT 'gameobject_template entry, or a display id',
  `id_is_display` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `trap_radius` float NOT NULL DEFAULT 0 COMMENT '0 keeps the template radius',
  `uses_summon_target` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'summoning ritual cast on the summoned player',
  `custom_anim` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'the display has a custom animation (rows by display id)',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`id`, `id_is_display`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `creature_trait` (
  `entry` int(10) unsigned NOT NULL COMMENT 'creature_template entry',
  `killed_at_zero_health` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `pet_no_melee` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `pet_attack_power_per_strength` float NOT NULL DEFAULT 0 COMMENT '0 keeps the core factor',
  `pet_summon_text` int(10) unsigned NOT NULL DEFAULT 0,
  `pet_summon_text_build_max` int(10) unsigned NOT NULL DEFAULT 0,
  `pet_aggro_text_chance` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `pet_aggro_texts` varchar(255) NOT NULL DEFAULT '',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`entry`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_diminishing_rule` (
  `priority` int(10) unsigned NOT NULL,
  `spell_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `spell_family` int(11) NOT NULL DEFAULT -1 COMMENT '-1 any',
  `family_mask` bigint(20) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `mechanic` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `spell_visual` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `dr_group` tinyint(3) unsigned NOT NULL,
  `build_min` int(10) unsigned NOT NULL DEFAULT 0,
  `build_max` int(10) unsigned NOT NULL DEFAULT 65535,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`priority`, `spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_location` (
  `spell_id` int(10) unsigned NOT NULL,
  `map_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 anywhere, else a battleground map the player is in',
  `battleground_started` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `required_area` int(10) unsigned NOT NULL DEFAULT 0,
  `build_min` int(10) unsigned NOT NULL DEFAULT 0,
  `build_max` int(10) unsigned NOT NULL DEFAULT 65535,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`, `build_min`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_stack_rule` (
  `priority` int(10) unsigned NOT NULL,
  `family_1` int(11) NOT NULL DEFAULT -1 COMMENT 'spell family of the first aura, -1 any',
  `family_2` int(11) NOT NULL DEFAULT -1,
  `spell_1` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `icon_1` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `visual_1` int(11) NOT NULL DEFAULT -1 COMMENT '-1 any',
  `mask_1` bigint(20) unsigned NOT NULL DEFAULT 0 COMMENT 'family flags, 0 any unless exact',
  `mask_1_exact` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `spell_2` int(10) unsigned NOT NULL DEFAULT 0,
  `icon_2` int(10) unsigned NOT NULL DEFAULT 0,
  `visual_2` int(11) NOT NULL DEFAULT -1,
  `mask_2` bigint(20) unsigned NOT NULL DEFAULT 0,
  `mask_2_exact` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `same_icon` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `disjoint_masks` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'the two family flags share no bit',
  `periodic_damage` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'both first effects are periodic damage auras',
  `result` tinyint(3) unsigned NOT NULL COMMENT '1 both stay, 2 exclusive, 3 a shared icon alone does not exclude',
  `build_min` int(10) unsigned NOT NULL DEFAULT 0,
  `build_max` int(10) unsigned NOT NULL DEFAULT 65535,
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`priority`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_fixed_coefficient` (
  `spell_id` int(10) unsigned NOT NULL,
  `done_coefficient` float NOT NULL COMMENT 'spell power coefficient of the bonus done',
  `taken_coefficient` float NOT NULL COMMENT 'of the bonus taken',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `spell_cast_refusal` (
  `spell_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 any',
  `spell_effect` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'spells with this effect, 0 any',
  `map_id` int(11) NOT NULL DEFAULT -1 COMMENT 'the player is on this map, -1 any',
  `area_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'the player is in this area, 0 any',
  `caster_min_map` int(10) unsigned NOT NULL DEFAULT 0 COMMENT 'the caster is on this map id or a higher one, 0 any',
  `team_only` int(11) NOT NULL DEFAULT -1 COMMENT 'in a battleground only this team may (0 alliance, 1 horde), -1 any',
  `result` int(10) unsigned NOT NULL COMMENT '1 unavailable, 2 only battlegrounds, 3 no mounts allowed, 4 fizzle',
  `comment` varchar(255) NOT NULL DEFAULT '',
  PRIMARY KEY (`spell_id`, `spell_effect`, `map_id`, `area_id`, `caster_min_map`, `team_only`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- patch_min/patch_max: the content patch (mangosd WowPatch, 0 = 1.2 ... 10 = 1.12) the row applies to; build_min/build_max: the server client build.
CREATE TABLE IF NOT EXISTS `item_spell_correction` (
  `item_id` int(10) unsigned NOT NULL DEFAULT 0 COMMENT '0 every item',
  `spell_id` int(10) unsigned NOT NULL,
  `spell_trigger` smallint(6) NOT NULL DEFAULT -1 COMMENT '-1 any',
  `new_spell_id` int(11) NOT NULL DEFAULT -1 COMMENT '-1 keep, 0 removes the spell',
  `new_spell_trigger` smallint(6) NOT NULL DEFAULT -1 COMMENT '-1 keep',
  `patch_min` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `patch_max` tinyint(3) unsigned NOT NULL DEFAULT 10,
  `build_min` int(10) unsigned NOT NULL DEFAULT 0,
  `build_max` int(10) unsigned NOT NULL DEFAULT 65535,
  PRIMARY KEY (`item_id`, `spell_id`, `spell_trigger`, `patch_max`, `build_min`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT IGNORE INTO `item_spell_correction` (`item_id`, `spell_id`, `spell_trigger`, `new_spell_id`, `new_spell_trigger`, `patch_min`, `patch_max`, `build_min`, `build_max`) VALUES
(0, 7513, -1, 7514, -1, 0, 4, 4545, 65535),
(0, 7514, -1, 7515, -1, 0, 4, 4545, 65535),
(0, 7515, -1, 7517, -1, 0, 4, 4545, 65535),
(0, 7516, -1, 7518, -1, 0, 4, 4545, 65535),
(0, 7517, -1, 13384, -1, 0, 4, 4545, 65535),
(0, 7518, -1, 13385, -1, 0, 4, 4545, 65535),
(0, 7678, -1, 7677, -1, 0, 1, 4298, 65535),
(0, 7679, -1, 7678, -1, 0, 1, 4298, 65535),
(0, 7680, -1, 7679, -1, 0, 1, 4298, 65535),
(0, 7681, -1, 7680, -1, 0, 1, 4298, 65535),
(0, 7684, -1, 7683, -1, 0, 1, 4298, 65535),
(0, 7685, -1, 7684, -1, 0, 1, 4298, 65535),
(0, 7686, -1, 7685, -1, 0, 1, 4298, 65535),
(0, 7687, -1, 7685, -1, 0, 1, 4298, 65535),
(0, 7688, -1, 7686, -1, 0, 1, 4298, 65535),
(0, 7689, -1, 7687, -1, 0, 1, 4298, 65535),
(0, 7691, -1, 7690, -1, 0, 1, 4298, 65535),
(0, 7692, -1, 7691, -1, 0, 1, 4298, 65535),
(0, 7693, -1, 7692, -1, 0, 1, 4298, 65535),
(0, 7694, -1, 7692, -1, 0, 1, 4298, 65535),
(0, 7695, -1, 7693, -1, 0, 1, 4298, 65535),
(0, 7696, -1, 7694, -1, 0, 1, 4298, 65535),
(0, 7698, -1, 7697, -1, 0, 1, 4298, 65535),
(0, 7699, -1, 7698, -1, 0, 1, 4298, 65535),
(0, 7700, -1, 7699, -1, 0, 1, 4298, 65535),
(0, 7701, -1, 7699, -1, 0, 1, 4298, 65535),
(0, 7702, -1, 7700, -1, 0, 1, 4298, 65535),
(0, 7703, -1, 7701, -1, 0, 1, 4298, 65535),
(0, 7705, -1, 7704, -1, 0, 1, 4298, 65535),
(0, 7706, -1, 7705, -1, 0, 1, 4298, 65535),
(0, 7707, -1, 7706, -1, 0, 1, 4298, 65535),
(0, 7708, -1, 7706, -1, 0, 1, 4298, 65535),
(0, 7709, -1, 7708, -1, 0, 1, 4298, 65535),
(0, 7710, -1, 7707, -1, 0, 1, 4298, 65535),
(0, 9294, -1, 9399, -1, 0, 1, 4298, 65535),
(0, 9295, -1, 9399, -1, 0, 1, 4298, 65535),
(0, 9296, -1, 9400, -1, 0, 1, 4298, 65535),
(0, 9297, -1, 9401, -1, 0, 1, 4298, 65535),
(0, 9298, -1, 9401, -1, 0, 1, 4298, 65535),
(0, 9304, -1, 9402, -1, 0, 1, 4298, 65535),
(0, 9305, -1, 9402, -1, 0, 1, 4298, 65535),
(0, 9306, -1, 9403, -1, 0, 1, 4298, 65535),
(0, 9307, -1, 9404, -1, 0, 1, 4298, 65535),
(0, 9308, -1, 9404, -1, 0, 1, 4298, 65535),
(0, 9314, -1, 9408, -1, 0, 1, 4298, 65535),
(0, 9315, -1, 9314, -1, 0, 1, 4298, 65535),
(0, 9316, -1, 9315, -1, 0, 1, 4298, 65535),
(0, 9317, -1, 9315, -1, 0, 1, 4298, 65535),
(0, 9318, -1, 9316, -1, 0, 1, 4298, 4878),
(0, 9318, -1, 25067, -1, 0, 1, 4879, 65535),
(0, 9324, -1, 9412, -1, 0, 1, 4298, 65535),
(0, 9325, -1, 9412, -1, 0, 1, 4298, 65535),
(0, 9326, -1, 9413, -1, 0, 1, 4298, 65535),
(0, 9327, -1, 9414, -1, 0, 1, 4298, 65535),
(0, 9328, -1, 9414, -1, 0, 1, 4298, 65535),
(0, 9342, -1, 9397, -1, 0, 1, 4298, 65535),
(0, 9343, -1, 9398, -1, 0, 1, 4298, 65535),
(0, 9344, -1, 9415, -1, 0, 1, 4298, 65535),
(0, 9345, -1, 9415, -1, 0, 1, 4298, 65535),
(0, 9346, -1, 9415, -1, 0, 1, 4298, 65535),
(0, 9357, -1, 9409, -1, 0, 1, 4298, 65535),
(0, 9358, -1, 9409, -1, 0, 1, 4298, 65535),
(0, 9359, -1, 9410, -1, 0, 1, 4298, 65535),
(0, 9360, -1, 9411, -1, 0, 1, 4298, 65535),
(0, 9361, -1, 9411, -1, 0, 1, 4298, 65535),
(0, 9393, -1, 9392, -1, 0, 1, 4298, 65535),
(0, 9394, -1, 9393, -1, 0, 1, 4298, 65535),
(0, 9395, -1, 9393, -1, 0, 1, 4298, 65535),
(0, 9396, -1, 9393, -1, 0, 1, 4298, 65535),
(0, 9397, -1, 9394, -1, 0, 1, 4298, 65535),
(0, 9398, -1, 9394, -1, 0, 1, 4298, 65535),
(0, 9399, -1, 7687, -1, 0, 1, 4298, 65535),
(0, 9400, -1, 7688, -1, 0, 1, 4298, 65535),
(0, 9401, -1, 7689, -1, 0, 1, 4298, 65535),
(0, 9402, -1, 7701, -1, 0, 1, 4298, 65535),
(0, 9403, -1, 7702, -1, 0, 1, 4298, 65535),
(0, 9404, -1, 7703, -1, 0, 1, 4298, 65535),
(0, 9406, -1, 7681, -1, 0, 1, 4298, 65535),
(0, 9407, -1, 9406, -1, 0, 1, 4298, 65535),
(0, 9408, -1, 9407, -1, 0, 1, 4298, 65535),
(0, 9409, -1, 7694, -1, 0, 1, 4298, 65535),
(0, 9411, -1, 7696, -1, 0, 1, 4298, 65535),
(0, 9412, -1, 7708, -1, 0, 1, 4298, 65535),
(0, 9413, -1, 7710, -1, 0, 1, 4298, 65535),
(0, 9414, -1, 7709, -1, 0, 1, 4298, 65535),
(0, 9415, -1, 9395, -1, 0, 1, 4298, 65535),
(0, 9416, -1, 9396, -1, 0, 1, 4298, 65535),
(0, 9417, -1, 9397, -1, 0, 1, 4298, 65535),
(0, 12019, -1, 9415, -1, 0, 1, 4298, 65535),
(9394, 13327, -1, 22641, -1, 0, 10, 4223, 65535),
(10588, 13327, -1, 22641, -1, 0, 10, 4223, 65535),
(0, 13383, -1, 13387, -1, 0, 4, 4545, 65535),
(0, 13384, -1, 13388, -1, 0, 4, 4545, 65535),
(0, 13385, -1, 13390, -1, 0, 4, 4545, 65535),
(0, 13386, -1, 18185, -1, 0, 4, 4545, 65535),
(0, 13387, -1, 21408, -1, 0, 4, 4545, 65535),
(0, 13388, -1, 14249, -1, 0, 4, 4545, 65535),
(0, 13389, -1, 21422, -1, 0, 4, 4545, 65535),
(0, 13390, -1, 18196, -1, 0, 4, 4545, 65535),
(0, 13591, -1, 13590, -1, 0, 1, 4298, 65535),
(0, 13592, -1, 13591, -1, 0, 1, 4298, 65535),
(0, 13593, -1, 13592, -1, 0, 1, 4298, 65535),
(0, 13594, -1, 13592, -1, 0, 1, 4298, 65535),
(0, 13595, -1, 13593, -1, 0, 1, 4298, 65535),
(0, 13596, -1, 13594, -1, 0, 1, 4298, 65535),
(0, 13597, -1, 13594, -1, 0, 1, 4298, 65535),
(0, 13598, -1, 13595, -1, 0, 1, 4298, 65535),
(0, 13599, -1, 13596, -1, 0, 1, 4298, 65535),
(0, 13601, -1, 13597, -1, 0, 1, 4298, 65535),
(0, 13602, -1, 13597, -1, 0, 1, 4298, 65535),
(0, 13603, -1, 13598, -1, 0, 1, 4298, 65535),
(0, 13604, -1, 13599, -1, 0, 1, 4298, 65535),
(0, 13605, -1, 13599, -1, 0, 1, 4298, 65535),
(0, 13830, -1, 9298, -1, 0, 1, 4298, 65535),
(0, 13831, -1, 9308, -1, 0, 1, 4298, 65535),
(0, 13881, -1, 15714, -1, 0, 1, 4298, 65535),
(0, 14047, -1, 9344, -1, 0, 1, 4298, 65535),
(0, 14054, -1, 14254, -1, 0, 1, 4298, 65535),
(0, 14055, -1, 13881, -1, 0, 1, 4298, 65535),
(0, 14127, -1, 14248, -1, 0, 1, 4298, 65535),
(0, 14248, -1, 9417, -1, 0, 1, 4298, 65535),
(0, 14249, -1, 21416, -1, 0, 4, 4545, 65535),
(0, 14254, -1, 9416, -1, 0, 1, 4298, 65535),
(0, 14793, -1, 9324, -1, 0, 1, 4298, 65535),
(0, 14794, -1, 9325, -1, 0, 1, 4298, 65535),
(0, 14798, -1, 14047, -1, 0, 1, 4298, 65535),
(0, 14799, -1, 9416, -1, 0, 1, 4298, 65535),
(0, 15696, -1, 18034, -1, 0, 1, 4298, 65535),
(0, 15714, -1, 9343, -1, 0, 1, 4298, 65535),
(0, 15715, -1, 9345, -1, 0, 1, 4298, 65535),
(0, 15804, -1, 24775, -1, 0, 4, 4545, 65535),
(0, 16638, -1, 17991, -1, 0, 1, 4298, 65535),
(0, 17280, -1, 18055, -1, 0, 1, 4298, 65535),
(0, 17320, -1, 18045, -1, 0, 1, 4298, 65535),
(0, 17367, -1, 15715, -1, 0, 1, 4298, 65535),
(0, 17371, -1, 18031, -1, 0, 1, 4298, 65535),
(0, 17493, -1, 18056, -1, 0, 1, 4298, 65535),
(0, 17513, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 17684, -1, 17873, -1, 0, 1, 4298, 65535),
(0, 17747, -1, 9294, -1, 0, 1, 4298, 65535),
(0, 17819, -1, 9361, -1, 0, 1, 4298, 65535),
(0, 17821, -1, 13601, -1, 0, 1, 4298, 65535),
(0, 17823, -1, 13602, -1, 0, 1, 4298, 65535),
(0, 17824, -1, 13604, -1, 0, 1, 4298, 65535),
(0, 17825, -1, 13605, -1, 0, 1, 4298, 65535),
(0, 17826, -1, 17822, -1, 0, 1, 4298, 65535),
(0, 17827, -1, 17823, -1, 0, 1, 4298, 65535),
(0, 17828, -1, 17824, -1, 0, 1, 4298, 65535),
(0, 17829, -1, 17826, -1, 0, 1, 4298, 65535),
(0, 17830, -1, 17827, -1, 0, 1, 4298, 65535),
(0, 17832, -1, 17829, -1, 0, 1, 4298, 65535),
(0, 17837, -1, 17830, -1, 0, 1, 4298, 65535),
(0, 17838, -1, 17832, -1, 0, 1, 4298, 65535),
(0, 17839, -1, 17838, -1, 0, 1, 4298, 65535),
(0, 17840, -1, 17839, -1, 0, 1, 4298, 65535),
(0, 17844, -1, 17844, -1, 0, 1, 4298, 65535),
(0, 17845, -1, 17846, -1, 0, 1, 4298, 65535),
(0, 17846, -1, 17847, -1, 0, 1, 4298, 65535),
(0, 17847, -1, 17849, -1, 0, 1, 4298, 65535),
(0, 17848, -1, 26704, -1, 0, 1, 5087, 65535),
(0, 17866, -1, 9295, -1, 0, 1, 4298, 65535),
(0, 17867, -1, 9295, -1, 0, 1, 4298, 65535),
(0, 17868, -1, 9297, -1, 0, 1, 4298, 65535),
(0, 17869, -1, 17866, -1, 0, 1, 4298, 65535),
(0, 17870, -1, 17867, -1, 0, 1, 4298, 65535),
(0, 17871, -1, 17868, -1, 0, 1, 4298, 65535),
(0, 17872, -1, 17869, -1, 0, 1, 4298, 65535),
(0, 17873, -1, 17870, -1, 0, 1, 4298, 65535),
(0, 17874, -1, 17872, -1, 0, 1, 4298, 65535),
(0, 17875, -1, 17874, -1, 0, 1, 4298, 65535),
(0, 17876, -1, 17875, -1, 0, 1, 4298, 65535),
(0, 17878, -1, 17876, -1, 0, 1, 4298, 65535),
(0, 17881, -1, 17881, -1, 0, 1, 4298, 65535),
(0, 17882, -1, 17884, -1, 0, 1, 4298, 65535),
(0, 17884, -1, 17885, -1, 0, 1, 4298, 65535),
(0, 17885, -1, 17887, -1, 0, 1, 4298, 65535),
(0, 17886, -1, 17887, -1, 0, 1, 4298, 65535),
(0, 17889, -1, 9304, -1, 0, 1, 4298, 65535),
(0, 17890, -1, 9305, -1, 0, 1, 4298, 65535),
(0, 17891, -1, 9305, -1, 0, 1, 4298, 65535),
(0, 17892, -1, 9307, -1, 0, 1, 4298, 65535),
(0, 17893, -1, 17890, -1, 0, 1, 4298, 65535),
(0, 17894, -1, 17891, -1, 0, 1, 4298, 65535),
(0, 17895, -1, 17892, -1, 0, 1, 4298, 65535),
(0, 17896, -1, 17893, -1, 0, 1, 4298, 65535),
(0, 17897, -1, 17894, -1, 0, 1, 4298, 65535),
(0, 17898, -1, 17896, -1, 0, 1, 4298, 65535),
(0, 17899, -1, 17897, -1, 0, 1, 4298, 65535),
(0, 17900, -1, 17898, -1, 0, 1, 4298, 65535),
(0, 17901, -1, 17900, -1, 0, 1, 4298, 65535),
(0, 17902, -1, 17901, -1, 0, 1, 4298, 65535),
(0, 17906, -1, 17906, -1, 0, 1, 4298, 65535),
(0, 17907, -1, 17908, -1, 0, 1, 4298, 65535),
(0, 17908, -1, 17909, -1, 0, 1, 4298, 65535),
(0, 17909, -1, 17911, -1, 0, 1, 4298, 65535),
(0, 17987, -1, 9357, -1, 0, 1, 4298, 65535),
(0, 17988, -1, 9358, -1, 0, 1, 4298, 65535),
(0, 17989, -1, 9358, -1, 0, 1, 4298, 65535),
(0, 17990, -1, 9360, -1, 0, 1, 4298, 65535),
(0, 17991, -1, 17988, -1, 0, 1, 4298, 65535),
(0, 17993, -1, 17990, -1, 0, 1, 4298, 65535),
(0, 17994, -1, 17993, -1, 0, 1, 4298, 65535),
(0, 17995, -1, 16638, -1, 0, 1, 4298, 65535),
(0, 17996, -1, 17994, -1, 0, 1, 4298, 65535),
(0, 17997, -1, 17995, -1, 0, 1, 4298, 65535),
(0, 17998, -1, 17997, -1, 0, 1, 4298, 65535),
(0, 17999, -1, 17998, -1, 0, 1, 4298, 65535),
(0, 18002, -1, 18002, -1, 0, 1, 4298, 65535),
(0, 18003, -1, 18004, -1, 0, 1, 4298, 65535),
(0, 18004, -1, 18005, -1, 0, 1, 4298, 65535),
(0, 18005, -1, 18007, -1, 0, 1, 4298, 65535),
(0, 18006, -1, 18007, -1, 0, 1, 4298, 65535),
(0, 18008, -1, 9325, -1, 0, 1, 4298, 65535),
(0, 18009, -1, 9327, -1, 0, 1, 4298, 65535),
(0, 18010, -1, 9328, -1, 0, 1, 4298, 65535),
(0, 18011, -1, 14794, -1, 0, 1, 4298, 65535),
(0, 18012, -1, 18008, -1, 0, 1, 4298, 65535),
(0, 18013, -1, 18009, -1, 0, 1, 4298, 65535),
(0, 18014, -1, 18011, -1, 0, 1, 4298, 65535),
(0, 18015, -1, 18012, -1, 0, 1, 4298, 65535),
(0, 18016, -1, 18014, -1, 0, 1, 4298, 65535),
(0, 18017, -1, 18015, -1, 0, 1, 4298, 65535),
(0, 18018, -1, 18016, -1, 0, 1, 4298, 65535),
(0, 18019, -1, 18018, -1, 0, 1, 4298, 65535),
(0, 18020, -1, 18019, -1, 0, 1, 4298, 65535),
(0, 18023, -1, 18023, -1, 0, 1, 4298, 65535),
(0, 18024, -1, 18025, -1, 0, 1, 4298, 65535),
(0, 18025, -1, 18026, -1, 0, 1, 4298, 65535),
(0, 18026, -1, 18028, -1, 0, 1, 4298, 65535),
(0, 18027, -1, 18028, -1, 0, 1, 4298, 5086),
(0, 18027, -1, 26728, -1, 0, 1, 5087, 65535),
(0, 18028, -1, 26729, -1, 0, 1, 5087, 65535),
(0, 18029, -1, 9317, -1, 0, 1, 4298, 65535),
(0, 18030, -1, 9318, -1, 0, 1, 4298, 65535),
(0, 18031, -1, 18029, -1, 0, 1, 4298, 65535),
(0, 18032, -1, 18030, -1, 0, 1, 4298, 65535),
(0, 18033, -1, 18032, -1, 0, 1, 4298, 65535),
(0, 18034, -1, 17371, -1, 0, 1, 4298, 65535),
(0, 18035, -1, 18033, -1, 0, 1, 4298, 65535),
(0, 18036, -1, 18034, -1, 0, 1, 4298, 65535),
(0, 18037, -1, 18035, -1, 0, 1, 4298, 65535),
(0, 18038, -1, 15696, -1, 0, 1, 4298, 65535),
(0, 18039, -1, 18036, -1, 0, 1, 4298, 65535),
(0, 18040, -1, 18037, -1, 0, 1, 4298, 65535),
(0, 18041, -1, 18038, -1, 0, 1, 4298, 65535),
(0, 18042, -1, 18039, -1, 0, 1, 4298, 65535),
(0, 18043, -1, 18040, -1, 0, 1, 4298, 65535),
(0, 18044, -1, 18041, -1, 0, 1, 4298, 65535),
(0, 18045, -1, 18042, -1, 0, 1, 4298, 65535),
(0, 18046, -1, 18043, -1, 0, 1, 4298, 65535),
(0, 18047, -1, 18043, -1, 0, 1, 4298, 65535),
(0, 18048, -1, 18044, -1, 0, 1, 4298, 65535),
(0, 18049, -1, 9346, -1, 0, 1, 4298, 65535),
(0, 18050, -1, 18049, -1, 0, 1, 4298, 65535),
(0, 18052, -1, 14127, -1, 0, 1, 4298, 65535),
(0, 18053, -1, 14798, -1, 0, 1, 4298, 65535),
(0, 18054, -1, 17367, -1, 0, 1, 4298, 65535),
(0, 18055, -1, 18050, -1, 0, 1, 4298, 65535),
(0, 18056, -1, 14055, -1, 0, 1, 4298, 65535),
(0, 18057, -1, 18053, -1, 0, 1, 4298, 65535),
(0, 18058, -1, 18054, -1, 0, 1, 4298, 65535),
(0, 18185, -1, 21412, -1, 0, 4, 4545, 65535),
(0, 18196, -1, 21418, -1, 0, 4, 4545, 65535),
(0, 18369, -1, 21410, -1, 0, 4, 4545, 65535),
(0, 20885, -1, 20969, -1, 0, 7, 5087, 65535),
(0, 20969, -1, 21345, -1, 0, 5, 4696, 65535),
(0, 21109, -1, 20885, -1, 0, 7, 5087, 65535),
(17076, 21153, -1, 15280, -1, 0, 7, 5087, 65535),
(0, 21168, -1, 21587, -1, 0, 5, 4696, 65535),
(0, 21345, -1, 21587, -1, 0, 7, 5087, 65535),
(0, 21347, -1, 21168, -1, 0, 7, 5087, 65535),
(0, 21348, -1, 21347, -1, 0, 7, 5087, 65535),
(0, 21349, -1, 21348, -1, 0, 7, 5087, 65535),
(0, 21350, -1, 21604, -1, 0, 7, 5087, 65535),
(0, 21407, -1, 13389, -1, 0, 4, 4545, 65535),
(0, 21408, -1, 21413, -1, 0, 4, 4545, 65535),
(0, 21409, -1, 21414, -1, 0, 4, 4545, 65535),
(0, 21410, -1, 17513, -1, 0, 4, 4545, 65535),
(0, 21411, -1, 21419, -1, 0, 4, 4545, 65535),
(0, 21412, -1, 21421, -1, 0, 4, 4545, 65535),
(0, 21413, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21414, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21415, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21416, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21417, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21418, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21419, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21420, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21421, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21422, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21423, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21424, -1, 21423, -1, 0, 4, 4545, 65535),
(0, 21500, -1, 21499, -1, 0, 1, 4298, 65535),
(0, 21501, -1, 21500, -1, 0, 1, 4298, 65535),
(0, 21502, -1, 21501, -1, 0, 1, 4298, 65535),
(0, 21503, -1, 21501, -1, 0, 1, 4298, 65535),
(0, 21504, -1, 21502, -1, 0, 1, 4298, 65535),
(0, 21505, -1, 21503, -1, 0, 1, 4298, 65535),
(0, 21506, -1, 21503, -1, 0, 1, 4298, 65535),
(0, 21507, -1, 21504, -1, 0, 1, 4298, 65535),
(0, 21508, -1, 21505, -1, 0, 1, 4298, 65535),
(0, 21509, -1, 21506, -1, 0, 1, 4298, 65535),
(0, 21510, -1, 21506, -1, 0, 1, 4298, 65535),
(0, 21511, -1, 21507, -1, 0, 1, 4298, 65535),
(0, 21512, -1, 21508, -1, 0, 1, 4298, 65535),
(0, 21513, -1, 21508, -1, 0, 1, 4298, 65535),
(0, 21514, -1, 21509, -1, 0, 1, 4298, 65535),
(0, 21515, -1, 21510, -1, 0, 1, 4298, 65535),
(0, 21516, -1, 21510, -1, 0, 1, 4298, 65535),
(0, 21517, -1, 21512, -1, 0, 1, 4298, 65535),
(0, 21518, -1, 21513, -1, 0, 1, 4298, 65535),
(0, 21519, -1, 21515, -1, 0, 1, 4298, 65535),
(0, 21520, -1, 21516, -1, 0, 1, 4298, 65535),
(0, 21521, -1, 21517, -1, 0, 1, 4298, 65535),
(0, 21522, -1, 21519, -1, 0, 1, 4298, 65535),
(0, 21523, -1, 21520, -1, 0, 1, 4298, 65535),
(0, 21524, -1, 21522, -1, 0, 1, 4298, 65535),
(0, 21525, -1, 21523, -1, 0, 1, 4298, 65535),
(0, 21526, -1, 21524, -1, 0, 1, 4298, 65535),
(0, 21527, -1, 21526, -1, 0, 1, 4298, 65535),
(0, 21528, -1, 21527, -1, 0, 1, 4298, 65535),
(0, 21531, -1, 21531, -1, 0, 1, 4298, 65535),
(0, 21532, -1, 21533, -1, 0, 1, 4298, 65535),
(0, 21533, -1, 21534, -1, 0, 1, 4298, 65535),
(0, 21534, -1, 21536, -1, 0, 1, 4298, 65535),
(0, 21535, -1, 21536, -1, 0, 1, 4298, 65535),
(0, 21590, -1, 21587, -1, 0, 7, 5087, 65535),
(0, 21592, -1, 21345, -1, 0, 7, 5087, 65535),
(0, 21593, -1, 21345, -1, 0, 7, 5087, 65535),
(0, 21594, -1, 21345, -1, 0, 7, 5087, 65535),
(0, 21595, -1, 21168, -1, 0, 7, 5087, 65535),
(0, 21596, -1, 21168, -1, 0, 7, 5087, 65535),
(0, 21597, -1, 21168, -1, 0, 7, 5087, 65535),
(0, 21598, -1, 21347, -1, 0, 7, 5087, 65535),
(0, 21599, -1, 21347, -1, 0, 7, 5087, 65535),
(0, 21600, -1, 21347, -1, 0, 7, 5087, 65535),
(0, 21601, -1, 20969, -1, 0, 7, 5087, 65535),
(0, 21602, -1, 20969, -1, 0, 7, 5087, 65535),
(0, 21603, -1, 20969, -1, 0, 7, 5087, 65535),
(0, 21604, -1, 21348, -1, 0, 7, 5087, 65535),
(0, 21605, -1, 21348, -1, 0, 7, 5087, 65535),
(0, 21606, -1, 21348, -1, 0, 7, 5087, 65535),
(0, 21607, -1, 21600, -1, 0, 7, 5087, 65535),
(0, 21608, -1, 21600, -1, 0, 7, 5087, 65535),
(0, 21609, -1, 21600, -1, 0, 7, 5087, 65535),
(0, 21610, -1, 21600, -1, 0, 7, 5087, 65535),
(0, 21611, -1, 20885, -1, 0, 7, 5087, 65535),
(0, 21612, -1, 20885, -1, 0, 7, 5087, 65535),
(0, 21613, -1, 20885, -1, 0, 7, 5087, 65535),
(0, 21614, -1, 21604, -1, 0, 7, 5087, 65535),
(0, 21615, -1, 21604, -1, 0, 7, 5087, 65535),
(0, 21616, -1, 21604, -1, 0, 7, 5087, 65535),
(0, 21617, -1, 21349, -1, 0, 7, 5087, 65535),
(0, 21978, 0, -1, 1, 0, 10, 5087, 65535),
(0, 22747, -1, 15714, -1, 0, 1, 4298, 65535),
(0, 22748, -1, 18035, -1, 0, 1, 4298, 65535),
(18713, 23193, -1, 0, -1, 0, 10, 4696, 65535),
(18715, 23194, -1, 0, -1, 0, 10, 4696, 65535),
(0, 23210, -1, 21350, -1, 0, 7, 5087, 65535);

CREATE TABLE IF NOT EXISTS `display_id_correction` (
  `object_type` tinyint(3) unsigned NOT NULL COMMENT '0 creature_template, 1 item_template',
  `entry` int(10) unsigned NOT NULL,
  `display_id` int(10) unsigned NOT NULL,
  `new_display_id` int(10) unsigned NOT NULL,
  `patch_min` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `patch_max` tinyint(3) unsigned NOT NULL DEFAULT 10,
  `build_min` int(10) unsigned NOT NULL DEFAULT 0,
  `build_max` int(10) unsigned NOT NULL DEFAULT 65535,
  PRIMARY KEY (`object_type`, `entry`, `display_id`, `build_min`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT IGNORE INTO `display_id_correction` (`object_type`, `entry`, `display_id`, `new_display_id`, `patch_min`, `patch_max`, `build_min`, `build_max`) VALUES
(0, 347, 15092, 15099, 0, 4, 4545, 65535),
(0, 644, 1124, 14403, 0, 0, 4223, 65535),
(0, 1178, 740, 1122, 0, 0, 4223, 65535),
(0, 1179, 645, 6692, 0, 0, 4223, 65535),
(0, 1180, 1124, 14403, 0, 0, 4223, 65535),
(0, 1210, 8431, 1054, 0, 0, 4223, 65535),
(0, 2253, 10711, 610, 0, 0, 4223, 65535),
(0, 2254, 11530, 655, 0, 0, 4223, 65535),
(0, 2256, 11529, 416, 0, 0, 4223, 65535),
(0, 2287, 11531, 536, 0, 0, 4223, 65535),
(0, 2416, 154, 415, 0, 0, 4223, 65535),
(0, 5974, 11541, 14402, 0, 0, 4223, 65535),
(0, 5976, 11535, 11584, 0, 0, 4223, 65535),
(0, 5977, 11540, 14401, 0, 0, 4223, 65535),
(0, 9197, 11575, 11543, 0, 0, 4223, 65535),
(0, 9201, 11580, 11562, 0, 0, 4223, 65535),
(0, 10036, 8432, 10704, 0, 0, 4223, 65535),
(0, 14981, 15093, 15098, 0, 4, 4545, 65535),
(0, 14982, 15094, 15100, 0, 4, 4545, 65535),
(0, 15103, 15261, 15388, 0, 5, 4696, 65535),
(1, 16811, 31692, 31718, 3, 3, 4450, 65535),
(1, 18411, 31712, 31732, 3, 3, 4450, 65535),
(1, 19107, 31713, 32146, 3, 3, 4450, 65535);

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(0, 7, 4096, 2, 'Druid Rake Claw'),
(0, 7, 8388608, 2, 'Druid Rip Bite'),
(0, 7, 8192, 3, 'Druid Bash'),
(0, 7, 8, 4, 'Druid Demoralizing Roar'),
(339, 0, 0, 0, 'Entangling Roots (Ranks 1 to 6)'),
(2908, 0, 0, 0, 'Soothe Animal (Ranks 1 to 3)'),
(19970, 0, 0, 0, 'Entangling Roots (Rank 6) (Proc from Nature''s Grasp)'),
(19971, 0, 0, 0, 'Entangling Roots (Rank 5) (Proc from Nature''s Grasp)'),
(19972, 0, 0, 0, 'Entangling Roots (Rank 4) (Proc from Nature''s Grasp)'),
(19973, 0, 0, 0, 'Entangling Roots (Rank 3) (Proc from Nature''s Grasp)'),
(19974, 0, 0, 0, 'Entangling Roots (Rank 2) (Proc from Nature''s Grasp)'),
(19975, 0, 0, 0, 'Entangling Roots (Rank 1) (Proc from Nature''s Grasp)'),
(8921, 0, 0, 2, 'Moonfire (Ranks 1 to 10)'),
(770, 0, 0, 3, 'Faerie Fire (Ranks 1 to 4)'),
(2637, 0, 0, 3, 'Hibernate (Ranks 1 to 3)'),
(5209, 0, 0, 3, 'Challenging Roar'),
(5570, 0, 0, 3, 'Insect Swarm (Ranks 1 to 5)'),
(16857, 0, 0, 3, 'Faerie Fire (Feral) (Ranks 1 to 4)'),
(16914, 0, 0, 3, 'Hurricane (Ranks 1 to 3)'),
(19675, 0, 0, 3, 'Feral Charge Effect'),
(25999, 0, 0, 3, 'Boar Charge'),
(6795, 0, 0, 4, 'Growl');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(24864, 16, 0, 0, 'Feline Swiftness Passive 2a');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(10, -1, -1, 24907, 0, -1, 0, 0, 28142, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Moonkin Aura and Power of the Guardian'),
(20, -1, -1, 24907, 0, -1, 0, 0, 28143, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Moonkin Aura and Power of the Guardian'),
(30, -1, -1, 24907, 0, -1, 0, 0, 28144, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Moonkin Aura and Power of the Guardian'),
(40, -1, -1, 24907, 0, -1, 0, 0, 28145, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Moonkin Aura and Power of the Guardian'),
(130, 0, 0, 0, 240, 0, 0, 0, 0, 240, 78, 0, 0, 0, 0, 0, 1, 0, 65535, 'Heart of the Wild and Primal Instinct or Agility'),
(140, 0, 0, 0, 240, 78, 0, 0, 0, 240, 0, 0, 0, 0, 0, 0, 1, 0, 65535, 'Heart of the Wild and Primal Instinct or Agility'),
(290, 0, 7, 0, 312, 216, 0, 0, 24932, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Scroll of Stamina and Leader of the Pack'),
(700, 7, 7, 0, 493, -1, 0, 0, 0, 493, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Cat Form and Feline Swiftness'),
(710, 7, 7, 0, 108, -1, 0, 1, 0, 0, -1, 9007199254740992, 0, 0, 0, 0, 1, 0, 65535, 'Omen of Clarity and Blood Frenzy'),
(720, 7, 7, 0, 0, -1, 9007199254740992, 0, 0, 108, -1, 0, 1, 0, 0, 0, 1, 0, 65535, 'Omen of Clarity and Blood Frenzy'),
(730, 7, -1, 24932, 0, -1, 0, 0, 0, 312, 216, 0, 0, 0, 0, 0, 1, 0, 65535, 'Leader of the Pack and Scroll of Stamina');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(3355, 0, 0, 0, 'Freezing Trap Effect (Rank 1)'),
(14308, 0, 0, 0, 'Freezing Trap Effect (Rank 2)'),
(14309, 0, 0, 0, 'Freezing Trap Effect (Rank 3)'),
(2974, 0, 0, 1, 'Wing Clip (Ranks 1 to 3)'),
(3043, 0, 0, 1, 'Scorpid Sting (Ranks 1 to 4)'),
(1978, 0, 0, 2, 'Serpent Sting (Ranks 1 to 9)'),
(13797, 0, 0, 2, 'Immolation Trap Effect (Ranks 1 to 5)'),
(24583, 0, 0, 2, 'Scorpid Poison'),
(24586, 0, 0, 2, 'Scorpid Poison'),
(24587, 0, 0, 2, 'Scorpid Poison'),
(24640, 0, 0, 2, 'Scorpid Poison (Ranks 1 to 4)'),
(1130, 0, 0, 3, 'Hunter''s Mark (Ranks 1 to 4)'),
(1510, 0, 0, 3, 'Volley (Ranks 1 to 3)'),
(1543, 0, 0, 3, 'Flare'),
(3034, 0, 0, 3, 'Viper Sting (Ranks 1 to 3)'),
(5116, 0, 0, 3, 'Concussive Shot'),
(13810, 0, 0, 3, 'Frost Trap Aura'),
(13812, 0, 0, 3, 'Explosive Trap Effect (Ranks 1 to 3)'),
(19503, 0, 0, 3, 'Scatter Shot'),
(24423, 0, 0, 3, 'Screech (Ranks 1 to 4)'),
(24577, 0, 0, 3, 'Screech'),
(24578, 0, 0, 3, 'Screech'),
(24579, 0, 0, 3, 'Screech'),
(17331, 0, 0, 4, 'Fang of the Crystal Spider');

-- What the core does differently for these creatures (columns: core struct CreatureTrait).
INSERT IGNORE INTO `creature_trait` (`entry`, `killed_at_zero_health`, `pet_no_melee`, `pet_attack_power_per_strength`, `pet_summon_text`, `pet_summon_text_build_max`, `pet_aggro_text_chance`, `pet_aggro_texts`, `comment`) VALUES
(4263, 0, 0, 0, 1413, 4544, 0, '', 'Deepmoss Hatchling');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(30, 0, 9, 8, 0, 0, 14, 5087, 65535, 'Freezing Trap');

-- id is a gameobject_template entry, or with id_is_display = 1 a display id.
INSERT IGNORE INTO `gameobject_trait` (`id`, `id_is_display`, `trap_radius`, `uses_summon_target`, `custom_anim`, `comment`) VALUES
(2561, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164638, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164639, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164839, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164872, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164873, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164874, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164875, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164876, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164877, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164879, 0, 2.5, 0, 0, 'Hunter trap radius'),
(164880, 0, 2.5, 0, 0, 'Hunter trap radius'),
(3071, 1, 0, 0, 1, 'freezing trap'),
(3072, 1, 0, 0, 1, 'explosive trap'),
(3073, 1, 0, 0, 1, 'frost trap, fixed trap'),
(3074, 1, 0, 0, 1, 'immolation trap');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(13161, 32, 0, 0, 'Aspect of the Beast'),
(75, 64, 0, 0, 'Auto Shot'),
(19506, 64, 0, 0, 'Trueshot Aura'),
(20905, 64, 0, 0, 'Trueshot Aura'),
(20906, 64, 0, 0, 'Trueshot Aura'),
(13812, 128, 0, 0, 'Explosive Trap Effect'),
(14314, 128, 0, 0, 'Explosive Trap Effect'),
(14315, 128, 0, 0, 'Explosive Trap Effect'),
(1543, 256, 0, 0, 'Flare');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(310, 0, 9, 19410, 0, -1, 0, 0, 5116, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Concussive Shot and Improved Concussive Shot'),
(320, 0, 9, 19229, 0, -1, 0, 0, 0, 0, -1, 64, 0, 0, 0, 0, 1, 0, 65535, 'Improved Wing Clip and Wing Clip'),
(750, 9, 9, 0, 0, -1, 32, 0, 0, 0, -1, 2199023255552, 0, 0, 0, 0, 1, 0, 65535, 'Rapid Fire and Quick Shots'),
(760, 9, 9, 0, 0, -1, 2199023255552, 0, 0, 0, -1, 32, 0, 0, 0, 0, 1, 0, 65535, 'Rapid Fire and Quick Shots'),
(770, 9, 9, 0, 0, -1, 4, 0, 0, 0, -1, 16384, 0, 0, 0, 0, 1, 0, 65535, 'Serpent Sting and trap effects'),
(780, 9, 9, 0, 0, -1, 16384, 0, 0, 0, -1, 4, 0, 0, 0, 0, 1, 0, 65535, 'Serpent Sting and trap effects'),
(790, 9, 9, 0, 0, -1, 65536, 0, 0, 0, -1, 4, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(800, 9, 9, 0, 0, -1, 4, 0, 0, 0, -1, 65536, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(810, 9, 9, 0, 0, -1, 4, 0, 0, 0, -1, 824633720832, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(820, 9, 9, 0, 0, -1, 824633720832, 0, 0, 0, -1, 4, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(830, 9, 9, 0, 0, -1, 549755813888, 0, 0, 0, -1, 274877906944, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(840, 9, 9, 0, 0, -1, 274877906944, 0, 0, 0, -1, 549755813888, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(850, 9, 9, 0, 0, -1, 16384, 0, 0, 0, -1, 274877906944, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(860, 9, 9, 0, 0, -1, 274877906944, 0, 0, 0, -1, 16384, 0, 0, 0, 0, 1, 0, 65535, 'Poison Spit, Lacerate, trap effects and Serpent Sting'),
(870, 9, 9, 0, 1680, -1, 0, 0, 0, 1680, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Bestial Wrath'),
(880, 9, -1, 0, 0, -1, 64, 0, 19229, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Wing Clip and Improved Wing Clip'),
(890, 9, -1, 5116, 0, -1, 0, 0, 19410, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Concussive Shot and Improved Concussive Shot');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(120, 13181, 0, 0, 0, 0, 0, 0, 4695, 'Gnomish Mind Control Cap');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(13139, 0, 0, 1, 'Net-o-Matic'),
(23445, 0, 0, 1, 'Evil Twin'),
(24740, 0, 2, 0, 'Wisp Costume'),
(24732, 0, 2, 0, 'Bat Costume');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(80, 0, 0, 21992, 0, -1, 0, 0, 27648, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Thunderfury'),
(90, 0, 0, 27648, 0, -1, 0, 0, 21992, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Thunderfury'),
(100, 0, 0, 0, 46, -1, 0, 0, 0, 46, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Atiesh aura and Moonkin Aura');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(118, 0, 0, 0, 'Polymorph (Ranks 1 to 4)'),
(133, 0, 0, 0, 'Fireball (Ranks 1 to 12)'),
(11366, 0, 0, 0, 'Pyroblast (Ranks 1 to 8)'),
(16454, 0, 0, 0, 'Searing Blast'),
(21159, 0, 0, 0, 'Fireball (item spell)'),
(21162, 0, 0, 0, 'Fireball (item spell)'),
(11103, 0, 0, 1, 'Impact (Ranks 1 to 5)'),
(11113, 0, 0, 1, 'Blast Wave (Ranks 1 to 5)'),
(12357, 0, 0, 1, 'Impact'),
(12358, 0, 0, 1, 'Impact'),
(12359, 0, 0, 1, 'Impact'),
(12360, 0, 0, 1, 'Impact'),
(16413, 0, 0, 1, 'Fireball (item spell)'),
(16415, 0, 0, 1, 'Fireball (item spell)'),
(28272, 0, 0, 1, 'Polymorph: Pig'),
(12579, 0, 0, 2, 'Winter''s Chill'),
(12654, 0, 0, 2, 'Ignite'),
(10, 0, 0, 3, 'Blizzard (Ranks 1 to 6)'),
(116, 0, 0, 3, 'Frostbolt (Ranks 1 to 11)'),
(120, 0, 0, 3, 'Cone of Cold (Ranks 1 to 5)'),
(122, 0, 0, 3, 'Frost Nova (Ranks 1 to 4)'),
(2120, 0, 0, 3, 'Flamestrike (Ranks 1 to 6)'),
(2855, 0, 0, 3, 'Detect Magic'),
(11071, 0, 0, 3, 'Frostbite (Ranks 1 to 3)'),
(12496, 0, 0, 3, 'Frostbite'),
(12497, 0, 0, 3, 'Frostbite'),
(22959, 0, 0, 3, 'Fire Vulnerability'),
(6136, 0, 0, 4, 'Chilled'),
(7321, 0, 0, 4, 'Chilled');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(90, 0, 3, 0, 0, 4325, 0, 0, 65535, 'Ice Block'),
(100, 12355, 0, 0, 0, 0, 2, 4879, 65535, 'Impact');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(260, 0, 3, 18820, 0, -1, 0, 0, 0, 125, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Arcane Intellect and Insight'),
(340, 3, 3, 0, 184, -1, 0, 0, 0, 185, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Pyrotechnic blast and Fireball'),
(350, 3, 3, 0, 185, -1, 0, 0, 0, 184, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Pyrotechnic blast and Fireball'),
(360, 3, 3, 0, 0, -1, 128, 0, 0, 0, -1, 1048576, 0, 0, 0, 0, 1, 0, 65535, 'Blizzard and Chilled'),
(370, 3, 3, 0, 0, -1, 1048576, 0, 0, 0, -1, 128, 0, 0, 0, 0, 1, 0, 65535, 'Blizzard and Chilled'),
(380, 3, 3, 0, 0, -1, 65536, 0, 0, 1499, 72, 0, 0, 0, 0, 0, 1, 0, 65535, 'Blink and Improved Blink'),
(390, 3, 3, 0, 1499, 72, 0, 0, 0, 0, -1, 65536, 0, 0, 0, 0, 1, 0, 65535, 'Blink and Improved Blink'),
(400, 3, 3, 0, 0, -1, 1, 0, 0, 0, -1, 4194304, 0, 0, 0, 0, 1, 0, 65535, 'Fireball and Pyroblast damage over time'),
(410, 3, 3, 0, 0, -1, 4194304, 0, 0, 0, -1, 1, 0, 0, 0, 0, 1, 0, 65535, 'Fireball and Pyroblast damage over time'),
(420, 3, 3, 0, 0, -1, 2048, 0, 0, 0, -1, 2048, 0, 0, 0, 0, 1, 0, 65535, 'Arcane Missiles'),
(430, 3, -1, 0, 209, 968, 0, 0, 132, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Detect Invisibility and Mana Shield'),
(440, 3, -1, 11129, 0, -1, 0, 0, 0, 33, 321, 0, 0, 0, 0, 0, 1, 0, 65535, 'Combustion and Fire Protection Aura'),
(450, 3, -1, 0, 125, -1, 0, 0, 18820, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Arcane Intellect and Insight');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(20066, 0, 0, 0, 'Repentance'),
(20184, 0, 0, 1, 'Judgement of Justice (Rank 1)'),
(23415, 0, 0, 2, 'Improved Blessing of Protection'),
(853, 0, 0, 3, 'Hammer of Justice (Ranks 1 to 4)'),
(20116, 0, 0, 3, 'Consecration (-1.8)'),
(20185, 0, 0, 3, 'Judgement of Light (Rank 1)'),
(20186, 0, 0, 3, 'Judgement of Wisdom (Rank 1)'),
(20188, 0, 0, 3, 'Judgement of the Crusader (Rank 2)'),
(20300, 0, 0, 3, 'Judgement of the Crusader (Rank 3)'),
(20301, 0, 0, 3, 'Judgement of the Crusader (Rank 4)'),
(20302, 0, 0, 3, 'Judgement of the Crusader (Rank 5)'),
(20303, 0, 0, 3, 'Judgement of the Crusader (Rank 6)'),
(20344, 0, 0, 3, 'Judgement of Light (Rank 2)'),
(20345, 0, 0, 3, 'Judgement of Light (Rank 3)'),
(20346, 0, 0, 3, 'Judgement of Light (Rank 4)'),
(20354, 0, 0, 3, 'Judgement of Wisdom (Rank 2)'),
(20355, 0, 0, 3, 'Judgement of Wisdom (Rank 3)'),
(21183, 0, 0, 3, 'Judgement of the Crusader (Rank 1)'),
(26573, 0, 0, 3, 'Consecration (1.9+) (Ranks 1 to 5)');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(330, 0, 10, 0, 502, 969, 0, 0, 0, 502, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Unstable Currents and Sanctity Aura'),
(900, 10, 10, 0, 1487, -1, 0, 0, 0, 1487, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Concentration Aura and its improvements'),
(910, 10, -1, 0, 33, 321, 0, 0, 11129, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Combustion and Fire Protection Aura'),
(920, 10, 0, 0, 502, -1, 0, 0, 0, 502, 969, 0, 0, 0, 0, 0, 1, 0, 65535, 'Sanctity Aura and Unstable Currents'),
(930, 10, -1, 0, 561, 7992, 0, 0, 35081, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Seal of Command and Band of the Eternal Champion');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(605, 0, 0, 0, 'Mind Control (Ranks 1 to 3)'),
(6788, 0, 0, 0, 'Weakened Soul'),
(8122, 0, 0, 0, 'Psychic Scream (Ranks 1 to 4)'),
(14914, 0, 0, 0, 'Holy Fire (Ranks 1 to 8)'),
(15487, 0, 0, 0, 'Silence'),
(453, 0, 0, 1, 'Mind Soothe (Ranks 1 to 3)'),
(2096, 0, 0, 1, 'Mind Vision (Ranks 1 to 2)'),
(589, 0, 0, 2, 'Shadow Word: Pain (Ranks 1 to 8)'),
(2943, 0, 0, 2, 'Touch of Weakness (Rank 1)'),
(2944, 0, 0, 2, 'Devouring Plague (Ranks 1 to 6)'),
(9035, 0, 0, 2, 'Hex of Weakness (Ranks 1 to 6)'),
(15258, 0, 0, 2, 'Shadow Vulnerability (Rank 1)'),
(19249, 0, 0, 2, 'Touch of Weakness (Rank 2)'),
(19251, 0, 0, 2, 'Touch of Weakness (Rank 3)'),
(19252, 0, 0, 2, 'Touch of Weakness (Rank 4)'),
(19253, 0, 0, 2, 'Touch of Weakness (Rank 5)'),
(19254, 0, 0, 2, 'Touch of Weakness (Rank 6)'),
(10797, 0, 0, 3, 'Starshards (Ranks 1 to 7)'),
(15268, 0, 0, 3, 'Blackout (Ranks 1 to 5)'),
(15286, 0, 0, 3, 'Vampiric Embrace'),
(15323, 0, 0, 3, 'Blackout'),
(15324, 0, 0, 3, 'Blackout'),
(15325, 0, 0, 3, 'Blackout'),
(15326, 0, 0, 3, 'Blackout'),
(15407, 0, 0, 3, 'Mind Flay (Ranks 1 to 6)');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(620, 6, 6, 22009, 0, -1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Greater Heal renew and Renew'),
(630, 6, 6, 0, 0, -1, 0, 0, 22009, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Greater Heal renew and Renew'),
(640, 6, 6, 15258, 0, -1, 0, 0, 0, 0, -1, 33554432, 1, 1, 0, 0, 1, 0, 65535, 'Shadow Vulnerability and Devouring Plague'),
(650, 6, 6, 0, 0, -1, 33554432, 1, 15258, 0, -1, 0, 0, 1, 0, 0, 1, 0, 65535, 'Shadow Vulnerability and Devouring Plague'),
(660, 6, 6, 0, 0, -1, 33554432, 0, 0, 0, -1, 34359738368, 0, 0, 0, 0, 1, 0, 65535, 'Devouring Plague and Shadow Vulnerability'),
(670, 6, 6, 0, 0, -1, 34359738368, 0, 0, 0, -1, 33554432, 0, 0, 0, 0, 1, 0, 65535, 'Devouring Plague and Shadow Vulnerability'),
(680, 6, 6, 0, 0, -1, 2097152, 0, 0, 0, -1, 32768, 0, 0, 0, 0, 1, 0, 65535, 'Starshards and Shadow Word: Pain'),
(690, 6, 6, 0, 0, -1, 32768, 0, 0, 0, -1, 2097152, 0, 0, 0, 0, 1, 0, 65535, 'Starshards and Shadow Word: Pain');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(0, 8, 8, 1, 'Rogue Gouge'),
(0, 8, 256, 2, 'Rogue Garrote'),
(0, 8, 1048576, 2, 'Rogue Rupture'),
(0, 8, 524288, 3, 'Rogue Expose Armor'),
(0, 8, 2097152, 3, 'Rogue Kidney Shot'),
(0, 8, 33554432, 3, 'Rogue Hemorrhage'),
(2070, 0, 0, 0, 'Sap'),
(2094, 0, 0, 0, 'Blind'),
(3409, 0, 0, 0, 'Crippling Poison (Rank 1)'),
(6770, 0, 0, 0, 'Sap (Ranks 1 to 3)'),
(11201, 0, 0, 0, 'Crippling Poison (Rank 2)'),
(11297, 0, 0, 0, 'Sap'),
(14251, 0, 0, 0, 'Riposte'),
(1833, 0, 0, 1, 'Cheap Shot'),
(18425, 0, 0, 1, 'Kick - Silenced'),
(18469, 0, 0, 1, 'Counterspell - Silenced'),
(18498, 0, 0, 1, 'Shield Bash - Silenced'),
(2818, 0, 0, 2, 'Deadly Poison (Ranks 1 to 5)'),
(5760, 0, 0, 3, 'Mind-numbing Poison (Rank 1)'),
(8692, 0, 0, 3, 'Mind-numbing Poison II (Rank 2)'),
(11398, 0, 0, 3, 'Mind-numbing Poison III (Rank 3)'),
(13218, 0, 0, 3, 'Wound Poison (Ranks 1 to 4)');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(10, 0, 8, 2097152, 0, 0, 9, 0, 65535, 'Kidney Shot'),
(20, 0, 8, 16777216, 0, 0, 0, 0, 65535, 'Blind');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(300, 0, 8, 0, 498, 0, 0, 0, 0, 498, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Garrote - Silence and Garrote'),
(740, 8, -1, 0, 498, -1, 0, 0, 0, 498, 0, 0, 0, 0, 0, 0, 1, 0, 65535, 'Garrote and Garrote - Silence'),
(960, -1, -1, 0, 516, -1, 0, 0, 0, 516, -1, 0, 0, 0, 0, 0, 3, 0, 65535, 'Improved Sprint');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(3600, 0, 0, 0, 'Earthbind'),
(8034, 0, 0, 0, 'Frostbrand Attack (Ranks 1 to 5)'),
(8056, 0, 0, 0, 'Frost Shock (Ranks 1 to 4)'),
(8050, 0, 0, 2, 'Flame Shock (Ranks 1 to 6)'),
(17364, 0, 0, 3, 'Stormstrike (Rank 1)'),
(45521, 0, 0, 3, 'Stormstrike (Rank 2)');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(80, 0, 11, 2147483648, 0, 0, 4, 4298, 65535, 'Frost Shock');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(23552, 4, 0, 0, 'Lightning Shield (set bonus)');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(940, 11, 11, 0, 220, -1, 0, 0, 0, 220, -1, 0, 0, 0, 1, 0, 1, 0, 65535, 'Windfury Weapon'),
(950, 11, -1, 2825, 0, -1, 0, 0, 0, 38, 0, 0, 0, 0, 0, 0, 1, 0, 65535, 'Bloodlust and Bloodthirst');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(1604, 0, 0, 0, 'Dazed'),
(4066, 0, 0, 0, 'Small Bronze Bomb'),
(4067, 0, 0, 0, 'Big Bronze Bomb'),
(4069, 0, 0, 0, 'Big Iron Bomb'),
(4507, 0, 0, 0, 'Target Dummy Spawn Effect'),
(5530, 0, 0, 0, 'Mace Stun Effect (Rank 1)'),
(9672, 0, 0, 0, 'Frostbolt (npc spell)'),
(12421, 0, 0, 0, 'Mithril Frag Bomb'),
(12562, 0, 0, 0, 'The Big One'),
(13237, 0, 0, 0, 'Goblin Mortar'),
(13318, 0, 0, 0, 'Rend (item spell)'),
(13327, 0, 0, 0, 'Reckless Charge'),
(13526, 0, 0, 0, 'Corrosive Poison'),
(13747, 0, 0, 0, 'Slow'),
(13752, 0, 0, 0, 'Faerie Fire (Rank 2) (item spell)'),
(13808, 0, 0, 0, 'M73 Frag Grenade'),
(15235, 0, 0, 0, 'Crystal Yield'),
(16406, 0, 0, 0, 'Rend (item spell)'),
(17153, 0, 0, 0, 'Rend (item spell)'),
(17196, 0, 0, 0, 'Seeping Willow'),
(17407, 0, 0, 0, 'Wound'),
(17483, 0, 0, 0, 'Shadow Bolt (item spell)'),
(17484, 0, 0, 0, 'Skullforge Brand'),
(17504, 0, 0, 0, 'Rend (item spell)'),
(17511, 0, 0, 0, 'Poison'),
(18075, 0, 0, 0, 'Rend (item spell)'),
(18093, 0, 0, 0, 'Pyroclasm'),
(18118, 0, 0, 0, 'Aftermath'),
(18202, 0, 0, 0, 'Rend (item spell)'),
(18798, 0, 0, 0, 'Freeze'),
(19229, 0, 0, 0, 'Improved Wing Clip'),
(19410, 0, 0, 0, 'Improved Concussive Shot'),
(19755, 0, 0, 0, 'Frightalon'),
(19784, 0, 0, 0, 'Dark Iron Bomb'),
(19872, 0, 0, 0, 'Calm Dragonkin'),
(20586, 0, 0, 0, 'Windreaper'),
(21151, 0, 0, 0, 'Gutgore Ripper'),
(24375, 0, 0, 0, 'War Stomp'),
(24388, 0, 0, 0, 'Brain Damage'),
(24394, 0, 0, 0, 'Intimidation'),
(5917, 0, 0, 1, 'Fumble (Rank 1)'),
(9658, 0, 0, 1, 'Flame Buffet'),
(10578, 0, 0, 1, 'Fireball (item spell)'),
(17330, 0, 0, 1, 'Poison'),
(17506, 0, 0, 1, 'Soul Breaker'),
(17639, 0, 0, 1, 'Wail of the Banshee'),
(18289, 0, 0, 1, 'Creeping Mold'),
(19821, 0, 0, 1, 'Arcane Bomb'),
(22639, 0, 0, 1, 'Eskhandar''s Rake'),
(23023, 0, 0, 1, 'Conflagration'),
(67, 0, 0, 2, 'Vindication (Rank 1)'),
(11374, 0, 0, 2, 'Gift of Arthas'),
(12766, 0, 0, 2, 'Poison Cloud'),
(13003, 0, 0, 2, 'Shrink Ray'),
(16528, 0, 0, 2, 'Numbing Pain'),
(17315, 0, 0, 2, 'Puncture Armor'),
(21992, 0, 0, 2, 'Thunderfury'),
(23577, 0, 0, 2, 'Expose Weakness'),
(26017, 0, 0, 2, 'Vindication (Rank 2)'),
(26018, 0, 0, 2, 'Vindication (Rank 3)'),
(4068, 0, 0, 3, 'Iron Grenade'),
(12543, 0, 0, 3, 'Hi-Explosive Bomb'),
(12798, 0, 0, 3, 'Revenge Stun (Rank 1)'),
(16922, 0, 0, 3, 'Starfire Stun'),
(16928, 0, 0, 3, 'Armor Shatter'),
(17794, 0, 0, 3, 'Shadow Vulnerability (Ranks 1 to 5)'),
(17797, 0, 0, 3, 'Shadow Vulnerability'),
(17798, 0, 0, 3, 'Shadow Vulnerability'),
(17799, 0, 0, 3, 'Shadow Vulnerability'),
(17800, 0, 0, 3, 'Shadow Vulnerability'),
(18656, 0, 0, 3, 'Corruption (item spell)'),
(19185, 0, 0, 3, 'Entrapment'),
(19769, 0, 0, 3, 'Thorium Grenade'),
(20006, 0, 0, 3, 'Unholy Curse'),
(20253, 0, 0, 3, 'Intercept Stun (Rank 1)'),
(20549, 0, 0, 3, 'War Stomp (Racial)'),
(20614, 0, 0, 3, 'Intercept Stun (Rank 2)'),
(20615, 0, 0, 3, 'Intercept Stun (Rank 3)'),
(21152, 0, 0, 3, 'Earthshaker'),
(23454, 0, 0, 3, 'Stun'),
(23694, 0, 0, 3, 'Improved Hamstring'),
(16597, 0, 0, 4, 'Curse of Shahram'),
(20005, 0, 0, 4, 'Chilled'),
(24322, 0, 0, 4, 'Hakkar''s Blood Siphon'),
(24323, 0, 0, 4, 'Hakkar''s Blood Siphon'),
(25177, 0, 0, 4, 'Ossirian Fire Weakness'),
(25178, 0, 0, 4, 'Ossirian Frost Weakness'),
(25180, 0, 0, 4, 'Ossirian Nature Weakness'),
(25181, 0, 0, 4, 'Ossirian Arcane Weakness'),
(25183, 0, 0, 4, 'Ossirian Shadow Weakness'),
(27648, 0, 0, 4, 'Thunderfury'),
(28732, 0, 0, 4, 'Faerlina Widow''s Embrace');

-- id is a gameobject_template entry, or with id_is_display = 1 a display id.
INSERT IGNORE INTO `gameobject_trait` (`id`, `id_is_display`, `trap_radius`, `uses_summon_target`, `custom_anim`, `comment`) VALUES
(2570, 1, 0, 0, 1, 'eternal flame');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(2584, 8, 0, 0, 'Waiting to Resurrect');

-- Spells with a fixed place; spell_area is not asked for them. map_id 0: usable anywhere.
INSERT IGNORE INTO `spell_location` (`spell_id`, `map_id`, `battleground_started`, `required_area`, `build_min`, `comment`) VALUES
(2584, 0, 0, 0, 4450, 'Waiting to Resurrect'),
(22011, 0, 0, 0, 4450, 'Spirit Heal Channel'),
(22012, 0, 0, 0, 4450, 'Spirit Heal'),
(24171, 0, 0, 0, 4450, 'Resurrection Impact Visual'),
(22563, 30, 1, 2597, 0, 'Recall (Horde)'),
(22564, 30, 1, 2597, 0, 'Recall (Alliance)'),
(23538, 30, 1, 2597, 0, 'Battle Standard (Horde)'),
(23539, 30, 1, 2597, 0, 'Battle Standard (Alliance)'),
(23333, 489, 0, 3277, 0, 'Warsong Flag'),
(23335, 489, 0, 3277, 0, 'Silverwing Flag');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(50, -1, -1, 15007, 0, -1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Resurrection sickness'),
(60, -1, -1, 0, 0, -1, 0, 0, 15007, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Resurrection sickness'),
(70, 0, 0, 0, 30, 1508, 0, 0, 0, 30, 1508, 0, 0, 0, 0, 0, 1, 0, 65535, 'Lightning Speed and Haste'),
(150, 0, 0, 0, 2606, -1, 0, 0, 0, 2606, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Personalized Weather'),
(180, 0, 0, 8326, 0, -1, 0, 0, 20584, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Ghost and night elf ghost'),
(190, 0, 0, 20584, 0, -1, 0, 0, 8326, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Ghost and night elf ghost'),
(970, -1, -1, 0, 1595, 7042, 0, 0, 0, 1595, 7042, 0, 0, 0, 0, 0, 3, 0, 4695, 'Sayge''s fortunes stay together, before 1.8');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(710, 0, 0, 0, 'Banish (Ranks 1 to 2)'),
(5484, 0, 0, 0, 'Howl of Terror (Ranks 1 to 2)'),
(6358, 0, 0, 0, 'Seduction'),
(18223, 0, 0, 0, 'Curse of Exhaustion'),
(1714, 0, 0, 1, 'Curse of Tongues (Ranks 1 to 2)'),
(172, 0, 0, 2, 'Corruption (Ranks 1 to 7)'),
(348, 0, 0, 2, 'Immolate (Ranks 1 to 8)'),
(702, 0, 0, 2, 'Curse of Weakness (Ranks 1 to 6)'),
(980, 0, 0, 2, 'Curse of Agony (Ranks 1 to 6)'),
(17877, 0, 0, 2, 'Shadowburn (Ranks 1 to 6)'),
(18265, 0, 0, 2, 'Siphon Life (Ranks 1 to 4)'),
(603, 0, 0, 3, 'Curse of Doom'),
(689, 0, 0, 3, 'Drain Life (Ranks 1 to 6)'),
(704, 0, 0, 3, 'Curse of Recklessness (Ranks 1 to 4)'),
(1120, 0, 0, 3, 'Drain Soul (Ranks 1 to 4)'),
(1490, 0, 0, 3, 'Curse of the Elements (Ranks 1 to 3)'),
(5138, 0, 0, 3, 'Drain Mana (Ranks 1 to 4)'),
(5740, 0, 0, 3, 'Rain of Fire (Ranks 1 to 4)'),
(5782, 0, 0, 3, 'Fear (Ranks 1 to 3)'),
(6789, 0, 0, 3, 'Death Coil (Ranks 1 to 3)'),
(17862, 0, 0, 3, 'Curse of Shadow (Ranks 1 to 2)');

-- What the core does differently for these creatures (columns: core struct CreatureTrait).
INSERT IGNORE INTO `creature_trait` (`entry`, `killed_at_zero_health`, `pet_no_melee`, `pet_attack_power_per_strength`, `pet_summon_text`, `pet_summon_text_build_max`, `pet_aggro_text_chance`, `pet_aggro_texts`, `comment`) VALUES
(416, 0, 1, 1, 0, 0, 5, '746 747 749 750 751 752 753 754', 'Imp'),
(12922, 0, 0, 0, 0, 0, 5, '746 747 749 750 751 752 753 754', 'Imp Minion');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(40, 0, 5, 2147483648, 5, 0, 11, 0, 65535, 'Fear'),
(50, 6358, 5, 0, 0, 0, 11, 4298, 65535, 'Seduction'),
(60, 0, 5, 2147483648, 0, 0, 17, 0, 65535, 'Curses'),
(110, 18093, 0, 0, 0, 0, 2, 4879, 65535, 'Pyroclasm');

-- id is a gameobject_template entry, or with id_is_display = 1 a display id.
INSERT IGNORE INTO `gameobject_trait` (`id`, `id_is_display`, `trap_radius`, `uses_summon_target`, `custom_anim`, `comment`) VALUES
(36727, 0, 0, 1, 0, 'Summoning Portal');

-- What the core has to know about these spells and their data does not say (flags: enum SpellExtraFlags).
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(18788, 2, 0, 0, 'Demonic Sacrifice');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(110, 0, 0, 0, 92, 99, 0, 0, 0, 92, 0, 0, 0, 0, 0, 0, 1, 0, 65535, 'Soulstone Resurrection and Twisting Nether'),
(120, 0, 0, 0, 92, 0, 0, 0, 0, 92, 99, 0, 0, 0, 0, 0, 1, 0, 65535, 'Soulstone Resurrection and Twisting Nether'),
(200, 0, 0, 0, 89, 130, 0, 0, 0, 276, 196, 0, 0, 0, 0, 0, 2, 0, 4544, 'Demon Armor and Scrolls of Protection, before 1.7'),
(210, 0, 0, 0, 276, 196, 0, 0, 0, 89, 130, 0, 0, 0, 0, 0, 2, 0, 4544, 'Demon Armor and Scrolls of Protection, before 1.7'),
(460, 5, 5, 0, 152, -1, 0, 0, 0, 546, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Siphon Life and Drain Life'),
(470, 5, 5, 0, 546, -1, 0, 0, 0, 152, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Siphon Life and Drain Life'),
(480, 5, 5, 0, 313, -1, 0, 0, 0, 544, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Corruption and Curse of Agony'),
(490, 5, 5, 0, 544, -1, 0, 0, 0, 313, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Corruption and Curse of Agony'),
(500, 5, 5, 0, 313, -1, 0, 0, 0, 91, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Corruption and Curse of Doom'),
(510, 5, 5, 0, 91, -1, 0, 0, 0, 313, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Corruption and Curse of Doom'),
(520, 5, -1, 132, 0, -1, 0, 0, 0, 209, 968, 0, 0, 0, 0, 0, 1, 0, 65535, 'Detect Invisibility and Mana Shield');

-- Ranking of these auras when the target's visible debuff slots are full (score 0 is pushed off first).
-- spell_id names the first rank; spell_id 0 matches every spell of spell_family with a bit of family_mask.
INSERT IGNORE INTO `spell_debuff_limit` (`spell_id`, `spell_family`, `family_mask`, `score`, `comment`) VALUES
(0, 4, 32, 2, 'Warrior Rend'),
(0, 4, 2, 3, 'Warrior Hamstring'),
(0, 4, 128, 3, 'Warrior Thunder Clap'),
(0, 4, 16384, 3, 'Warrior Sunder Armor'),
(0, 4, 33554432, 3, 'Warrior Mortal Strike'),
(0, 4, 134217728, 3, 'Warrior Mocking Blow'),
(0, 4, 131072, 4, 'Warrior Demoralizing Shout'),
(5246, 0, 0, 0, 'Intimidating Shout'),
(12328, 0, 0, 0, 'Death Wish'),
(12721, 0, 0, 0, 'Deep Wound'),
(7922, 0, 0, 1, 'Charge Stun'),
(20511, 0, 0, 1, 'Intimidating Shout'),
(23605, 0, 0, 2, 'Spell Vulnerability'),
(355, 0, 0, 3, 'Taunt'),
(676, 0, 0, 3, 'Disarm'),
(1161, 0, 0, 3, 'Challenging Shout'),
(12323, 0, 0, 3, 'Piercing Howl'),
(12809, 0, 0, 3, 'Concussion Blow');

-- Diminishing returns groups these spells have regardless of their mechanic (first rule by priority wins; dr_group: enum DiminishingGroup).
INSERT IGNORE INTO `spell_diminishing_rule` (`priority`, `spell_id`, `spell_family`, `family_mask`, `mechanic`, `spell_visual`, `dr_group`, `build_min`, `build_max`, `comment`) VALUES
(70, 0, 4, 2, 0, 0, 17, 0, 65535, 'Hamstring'),
(130, 7922, -1, 0, 0, 0, 1, 0, 65535, 'Charge Stun'),
(140, 20253, -1, 0, 0, 0, 1, 0, 65535, 'Intercept Stun (Rank 1)'),
(150, 20614, -1, 0, 0, 0, 1, 0, 65535, 'Intercept Stun (Rank 2)'),
(160, 20615, -1, 0, 0, 0, 1, 0, 65535, 'Intercept Stun (Rank 3)');

-- Aura pairs with their own stacking answer (first matching row by priority; result: enum SpellStackRuleResult).
INSERT IGNORE INTO `spell_stack_rule` (`priority`, `family_1`, `family_2`, `spell_1`, `icon_1`, `visual_1`, `mask_1`, `mask_1_exact`, `spell_2`, `icon_2`, `visual_2`, `mask_2`, `mask_2_exact`, `same_icon`, `disjoint_masks`, `periodic_damage`, `result`, `build_min`, `build_max`, `comment`) VALUES
(270, 0, 4, 0, 276, 196, 0, 0, 71, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Scroll of Protection and Defensive Stance'),
(280, 0, 4, 23694, 0, -1, 0, 0, 0, 0, -1, 2, 0, 0, 0, 0, 1, 0, 65535, 'Improved Hamstring and Hamstring'),
(530, 4, 4, 0, 243, -1, 0, 0, 0, 245, -1, 0, 0, 0, 0, 1, 1, 0, 65535, 'Rend and Deep Wound'),
(540, 4, 4, 0, 245, -1, 0, 0, 0, 243, -1, 0, 0, 0, 0, 1, 1, 0, 65535, 'Rend and Deep Wound'),
(550, 4, 4, 0, 456, -1, 0, 0, 0, 2006, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Battle Shout and Rampage'),
(560, 4, 4, 0, 2006, -1, 0, 0, 0, 456, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Battle Shout and Rampage'),
(570, 4, 4, 0, 0, 210, 0, 0, 0, 0, 246, 0, 0, 0, 0, 0, 1, 0, 65535, 'Demoralizing Shout and Battle Shout'),
(580, 4, 4, 0, 0, 246, 0, 0, 0, 0, 210, 0, 0, 0, 0, 0, 1, 0, 65535, 'Demoralizing Shout and Battle Shout'),
(590, 4, -1, 0, 0, -1, 2, 0, 23694, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Hamstring and Improved Hamstring'),
(600, 4, -1, 71, 0, -1, 0, 0, 0, 276, 196, 0, 0, 0, 0, 0, 1, 0, 65535, 'Defensive Stance and Scroll of Protection'),
(610, 4, -1, 0, 38, 0, 0, 0, 2825, 0, -1, 0, 0, 0, 0, 0, 1, 0, 65535, 'Bloodlust and Bloodthirst');

-- Seal of Command damage proc.
INSERT IGNORE INTO `spell_fixed_coefficient` (`spell_id`, `done_coefficient`, `taken_coefficient`, `comment`) VALUES
(20424, 0.2, 0.29, 'Seal of Command');

-- Grovel: what the loser of a duel casts.
INSERT IGNORE INTO `spell_extra_flag` (`spell_id`, `flags`, `positive_effects`, `negative_effects`, `comment`) VALUES
(7267, 512, 0, 0, 'Grovel: duel surrender');

-- Big mounts may be cast anywhere else, whatever spell_area says.
INSERT IGNORE INTO `spell_location` (`spell_id`, `map_id`, `battleground_started`, `required_area`, `build_min`, `comment`) VALUES
(46211, 0, 0, 0, 0, 'big mount'),
(46212, 0, 0, 0, 0, 'big mount'),
(46504, 0, 0, 0, 0, 'big mount'),
(46505, 0, 0, 0, 0, 'big mount'),
(46506, 0, 0, 0, 0, 'big mount'),
(46507, 0, 0, 0, 0, 'big mount'),
(46508, 0, 0, 0, 0, 'big mount'),
(46509, 0, 0, 0, 0, 'big mount'),
(46510, 0, 0, 0, 0, 'big mount'),
(46511, 0, 0, 0, 0, 'big mount'),
(46512, 0, 0, 0, 0, 'big mount'),
(46513, 0, 0, 0, 0, 'big mount');

-- Where a spell is refused (result: 1 unavailable, 2 only battlegrounds, 3 no mounts allowed, 4 fizzle).
INSERT IGNORE INTO `spell_cast_refusal` (`spell_id`, `spell_effect`, `map_id`, `area_id`, `caster_min_map`, `team_only`, `result`, `comment`) VALUES
(22563, 0, -1, 0, 0, 1, 1, 'Recall (Horde): not for the other team'),
(22564, 0, -1, 0, 0, 0, 1, 'Recall (Alliance): not for the other team'),
(0, 113, 26, 0, 0, -1, 2, 'arena: no resurrection in combat'),
(633, 0, 26, 0, 0, -1, 2, 'arena: Lay on Hands 1'),
(2800, 0, 26, 0, 0, -1, 2, 'arena: Lay on Hands 2'),
(10310, 0, 26, 0, 0, -1, 2, 'arena: Lay on Hands 3'),
(1719, 0, 26, 0, 0, -1, 2, 'arena: Recklessness'),
(13180, 0, 26, 0, 0, -1, 2, 'arena: Gnomish Mind Control Cap'),
(22641, 0, 26, 0, 0, -1, 2, 'arena: Reckless Charge'),
(5666, 0, 26, 0, 0, -1, 2, 'arena: Summon Timberling'),
(6084, 0, 26, 0, 0, -1, 2, 'arena: Summon Ghost Saber'),
(7278, 0, 26, 0, 0, -1, 2, 'arena: Summon Harvester Swarm'),
(9515, 0, 26, 0, 0, -1, 2, 'arena: Summon Tracking Hound'),
(17490, 0, 26, 0, 0, -1, 2, 'arena: Summon Skeleton'),
(18307, 0, 26, 0, 0, -1, 2, 'arena: Death by Peasant (Horde)'),
(18308, 0, 26, 0, 0, -1, 2, 'arena: Death by Peasant (Alliance)'),
(19363, 0, 26, 0, 0, -1, 2, 'arena: Summon Mechanical Yeti'),
(23074, 0, 26, 0, 0, -1, 2, 'arena: Arcanite Dragonling'),
(23075, 0, 26, 0, 0, -1, 2, 'arena: Mithril Mechanical Dragonling'),
(23076, 0, 26, 0, 0, -1, 2, 'arena: Mechanical Dragonling'),
(26067, 0, 26, 0, 0, -1, 2, 'arena: Summon Mechanical Greench'),
(26391, 0, 26, 0, 0, -1, 2, 'arena: Tentacle Call'),
(29305, 0, 26, 0, 0, -1, 2, 'arena: Summon Cinder Elemental'),
(56523, 0, 26, 0, 0, -1, 2, 'arena: Decoy Dragonling'),
(46211, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46211, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46211, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46211, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46211, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46211, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46212, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46504, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46505, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46506, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46507, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46508, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46509, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46510, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46511, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46512, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1497, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1519, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1537, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1637, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1638, 0, -1, 3, 'big mount in a capital'),
(46513, 0, -1, 1657, 0, -1, 3, 'big mount in a capital'),
(46038, 0, -1, 0, 2, -1, 4, 'Little Winter Veil Tree: not in instances');

-- End of migration.
END IF;
END??
DELIMITER ;
CALL add_migration();
DROP PROCEDURE IF EXISTS add_migration;
