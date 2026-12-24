-- Binds the dummy aura scripts of mod-spells-shaman. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_shaman_sentry_totem' WHERE `entry` IN (6495);
