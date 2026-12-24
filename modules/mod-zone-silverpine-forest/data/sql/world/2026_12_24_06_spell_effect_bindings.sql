-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_pyrewood_transformation' WHERE `script_name` = '' AND `entry` IN (7671);
