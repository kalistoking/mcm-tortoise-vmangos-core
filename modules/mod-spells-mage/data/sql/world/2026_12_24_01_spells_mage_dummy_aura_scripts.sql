-- Binds the dummy aura scripts of mod-spells-mage. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_mage_frost_warding' WHERE `entry` IN (11189, 28332);
UPDATE `spell_template` SET `script_name` = 'spell_mage_improved_fire_ward' WHERE `entry` IN (11094, 13043);
