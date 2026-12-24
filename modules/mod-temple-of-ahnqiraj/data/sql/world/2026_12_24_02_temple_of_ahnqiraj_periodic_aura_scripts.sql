-- Binds the periodic trigger scripts of mod-temple-of-ahnqiraj. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_anubisath_mortal_strike' WHERE `entry` IN (9347);
UPDATE `spell_template` SET `script_name` = 'spell_cthun_rotate' WHERE `entry` IN (26009, 26136);
