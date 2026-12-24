-- Binds the dummy aura scripts of mod-spells-warlock. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_warlock_eye_of_kilrogg' WHERE `entry` IN (126);
