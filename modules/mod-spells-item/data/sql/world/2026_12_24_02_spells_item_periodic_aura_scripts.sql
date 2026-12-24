-- Binds the periodic trigger scripts of mod-spells-item. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_item_rocket_boots' WHERE `entry` IN (8892, 13141);
