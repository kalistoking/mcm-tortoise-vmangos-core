-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_feralas_capture_spirit' WHERE `script_name` = '' AND `entry` IN (11885, 11886, 11887, 11888, 11889, 12699);
UPDATE `spell_template` SET `script_name` = 'spell_feralas_gordunni_trap' WHERE `script_name` = '' AND `entry` IN (19395);
