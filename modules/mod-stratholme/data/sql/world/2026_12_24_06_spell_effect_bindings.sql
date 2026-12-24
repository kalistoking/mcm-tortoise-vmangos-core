-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_atiesh_breath_of_sargeras' WHERE `script_name` = '' AND `entry` IN (28352);
