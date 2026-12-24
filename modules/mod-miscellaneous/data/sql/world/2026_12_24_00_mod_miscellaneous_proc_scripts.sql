-- Binds the spells to the proc scripts of this module.
-- Illusion Passive
UPDATE `spell_template` SET `script_name` = 'spell_illusion_passive' WHERE `entry` IN (7131);
-- Curse of Mending
UPDATE `spell_template` SET `script_name` = 'spell_curse_of_mending' WHERE `entry` IN (7098);
