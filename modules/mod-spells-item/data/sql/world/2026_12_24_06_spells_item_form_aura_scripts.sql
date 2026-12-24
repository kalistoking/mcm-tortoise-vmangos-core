-- Binds the display, form and stealth scripts of mod-spells-item. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_item_orb_of_deception' WHERE `entry` IN (16739);
UPDATE `spell_template` SET `script_name` = 'spell_item_gift_of_life' WHERE `entry` IN (23782);
