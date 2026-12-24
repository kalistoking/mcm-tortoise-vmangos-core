-- Script bindings of this module that every installation needs.
UPDATE `spell_template` SET `script_name` = 'spell_nefarian_corrupted_totems' WHERE `script_name` = '' AND `entry` IN (23424);
UPDATE `spell_template` SET `script_name` = 'spell_nefarian_mage_call' WHERE `script_name` = '' AND `entry` IN (23603);
UPDATE `spell_template` SET `script_name` = 'spell_nefarian_warrior_call' WHERE `script_name` = '' AND `entry` IN (23397);
UPDATE `spell_template` SET `script_name` = 'spell_nefarian_wild_magic' WHERE `script_name` = '' AND `entry` IN (23410);
UPDATE `spell_template` SET `script_name` = 'spell_shadow_flame_script' WHERE `script_name` = '' AND `entry` IN (22539, 22972, 22975, 22976, 22977, 22978, 22979, 22980, 22981, 22982, 22983, 22984, 22985);
