-- Binds the apply and remove scripts of mod-spells-hunter. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_hunter_wyvern_sting_sleep' WHERE `entry` IN (19386, 24132, 24133);
