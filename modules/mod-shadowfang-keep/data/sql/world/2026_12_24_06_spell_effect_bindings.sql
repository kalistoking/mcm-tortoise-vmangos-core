-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_arugal_dimensional_portal' WHERE `script_name` = '' AND `entry` IN (6700);
