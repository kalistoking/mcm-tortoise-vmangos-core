-- Binds the periodic trigger scripts of mod-miscellaneous. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_thaumaturgy_channel' WHERE `entry` IN (9712);
UPDATE `spell_template` SET `script_name` = 'spell_restoration_tick' WHERE `entry` IN (23493);
UPDATE `spell_template` SET `script_name` = 'spell_forsaken_skills' WHERE `entry` IN (7054);
