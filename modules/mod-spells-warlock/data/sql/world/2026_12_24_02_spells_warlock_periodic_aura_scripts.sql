-- Binds the periodic trigger scripts of mod-spells-warlock. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_warlock_firestone' WHERE `entry` IN (758, 17945, 17947, 17949);
