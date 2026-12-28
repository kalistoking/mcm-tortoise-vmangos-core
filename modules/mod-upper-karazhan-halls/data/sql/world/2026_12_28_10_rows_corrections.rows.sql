-- Kruul keeps what is left of two waits over his enrage (SET_EVENT_TIMER modes 1 and 2 in script 5999104): map 814 needs
-- the instance store's slots 0 and 1. Runs after the base values and again without harm.
CREATE TABLE IF NOT EXISTS `instance_data_slot` (
  `map` smallint unsigned NOT NULL COMMENT 'map_template.entry, a dungeon or raid',
  `slot` tinyint unsigned NOT NULL COMMENT 'the generic store''s slot, 0-63',
  `flags` int unsigned NOT NULL DEFAULT 0 COMMENT '0x1 IN_PROGRESS back to 0 on load, 0x2 an encounter',
  `name` varchar(100) NOT NULL DEFAULT '' COMMENT 'for the tools',
  PRIMARY KEY (`map`, `slot`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8 COMMENT='the generic instance store''s slots';
DELETE FROM `instance_data_slot` WHERE `map` = 814 AND `slot` = 0;
DELETE FROM `instance_data_slot` WHERE `map` = 814 AND `slot` = 1;
INSERT INTO `instance_data_slot`
(`map`, `slot`, `flags`, `name`)
VALUES
(814, 0, 0, 'Kruul: what is left of the Mark of the Highlord wait'),
(814, 1, 0, 'Kruul: what is left of the Call from the Twisting Nether wait');
