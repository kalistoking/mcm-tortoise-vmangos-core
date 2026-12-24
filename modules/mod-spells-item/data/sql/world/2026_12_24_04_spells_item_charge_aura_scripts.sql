-- Binds the charge, boost and gossip scripts of mod-spells-item. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_item_netherwind_focus' WHERE `entry` IN (22008);
