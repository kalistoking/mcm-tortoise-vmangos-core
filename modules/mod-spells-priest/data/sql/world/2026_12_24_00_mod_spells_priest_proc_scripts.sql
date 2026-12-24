-- Binds the spells to the proc scripts of this module.
-- Fear Ward
UPDATE `spell_template` SET `script_name` = 'spell_priest_fear_ward' WHERE `entry` IN (6346);
-- Inner Fire
UPDATE `spell_template` SET `script_name` = 'spell_priest_inner_fire' WHERE `entry` IN (588, 602, 1006, 7128, 10951, 10952);
