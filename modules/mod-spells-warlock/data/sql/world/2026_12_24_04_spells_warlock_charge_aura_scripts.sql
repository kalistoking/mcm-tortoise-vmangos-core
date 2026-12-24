-- Binds the charge, boost and gossip scripts of mod-spells-warlock. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_warlock_shadow_trance' WHERE `entry` IN (17941);
