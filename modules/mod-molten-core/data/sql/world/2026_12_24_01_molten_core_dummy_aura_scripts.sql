-- Binds the dummy aura scripts of mod-molten-core. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_ragnaros_submerge_visual' WHERE `entry` IN (26234);
