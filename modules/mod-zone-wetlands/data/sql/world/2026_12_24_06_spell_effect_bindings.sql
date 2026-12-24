-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_wetlands_curse_of_the_eye' WHERE `script_name` = '' AND `entry` IN (3360);
