-- Binds the periodic trigger scripts of mod-spells-druid. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_druid_cat_form_tick' WHERE `entry` IN (768);
