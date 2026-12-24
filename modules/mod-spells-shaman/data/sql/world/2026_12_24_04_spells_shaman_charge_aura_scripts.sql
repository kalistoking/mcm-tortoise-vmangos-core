-- Binds the charge, boost and gossip scripts of mod-spells-shaman. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_shaman_ghost_wolf' WHERE `entry` IN (2645);
