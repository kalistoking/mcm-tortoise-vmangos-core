-- Binds the apply and remove scripts of mod-spells-item. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_item_arcane_shroud' WHERE `entry` IN (26400);
UPDATE `spell_template` SET `script_name` = 'spell_item_eye_of_diminution' WHERE `entry` IN (28862);
