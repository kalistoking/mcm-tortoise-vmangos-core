-- Binds the periodic trigger scripts of mod-event-darkmoon-faire. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_darkmoon_cannon_prep' WHERE `entry` IN (24743, 24832);
UPDATE `spell_template` SET `script_name` = 'spell_darkmoon_tonk_nitrous' WHERE `entry` IN (27746);
UPDATE `spell_template` SET `script_name` = 'spell_darkmoon_tonk_passive' WHERE `entry` IN (27747);
