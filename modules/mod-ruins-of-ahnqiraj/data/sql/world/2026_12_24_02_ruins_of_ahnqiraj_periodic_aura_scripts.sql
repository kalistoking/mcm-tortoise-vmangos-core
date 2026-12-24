-- Binds the periodic trigger scripts of mod-ruins-of-ahnqiraj. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_consume_damage' WHERE `entry` IN (25371);
