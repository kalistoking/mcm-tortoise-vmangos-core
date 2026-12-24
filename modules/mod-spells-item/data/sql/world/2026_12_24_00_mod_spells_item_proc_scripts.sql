-- Binds the spells to the proc scripts of this module.
-- Zandalarian Hero Charm, the charge counter
UPDATE `spell_template` SET `script_name` = 'spell_item_unstable_power_charm' WHERE `entry` IN (24658);
-- Restless Strength
UPDATE `spell_template` SET `script_name` = 'spell_item_restless_strength_charm' WHERE `entry` IN (24661);
-- Zandalarian Hero Charm, Unstable Power
UPDATE `spell_template` SET `script_name` = 'spell_item_zandalarian_unstable_power' WHERE `entry` IN (24659);
-- Obsidian Armor
UPDATE `spell_template` SET `script_name` = 'spell_item_obsidian_armor' WHERE `entry` IN (27539);
-- Adaptive Warding
UPDATE `spell_template` SET `script_name` = 'spell_item_adaptive_warding' WHERE `entry` IN (28764);
-- Mana Drain Trigger
UPDATE `spell_template` SET `script_name` = 'spell_item_mana_drain_trigger' WHERE `entry` IN (27522);
-- Deadly Swiftness
UPDATE `spell_template` SET `script_name` = 'spell_item_deadly_swiftness' WHERE `entry` IN (31255);
-- Talisman of Ascendance
UPDATE `spell_template` SET `script_name` = 'spell_item_talisman_of_ascendance' WHERE `entry` IN (28200);
-- Wolfshead Helm
UPDATE `spell_template` SET `script_name` = 'spell_item_wolfshead_helm' WHERE `entry` IN (17768);
-- Frosty Zap
UPDATE `spell_template` SET `script_name` = 'spell_item_frosty_zap' WHERE `entry` IN (24392);
-- Wrath of Cenarius
UPDATE `spell_template` SET `script_name` = 'spell_item_wrath_of_cenarius' WHERE `entry` IN (25906);
