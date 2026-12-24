-- Binds the spells to the proc scripts of this module.
-- Flurry
UPDATE `spell_template` SET `script_name` = 'spell_shaman_flurry' WHERE `entry` IN (16257, 16277, 16278, 16279, 16280, 17687);
