-- Binds the periodic trigger scripts of mod-blackwing-lair. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_brood_affliction_bronze' WHERE `entry` IN (23170);
