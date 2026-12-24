-- Binds the dummy aura scripts of mod-zone-azshara. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_azuregos_mark_of_frost' WHERE `entry` IN (23183);
