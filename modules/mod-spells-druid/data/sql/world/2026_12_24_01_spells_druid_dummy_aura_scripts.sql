-- Binds the dummy aura scripts of mod-spells-druid. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_druid_predatory_strikes' WHERE `entry` IN (16972, 16974, 16975);
