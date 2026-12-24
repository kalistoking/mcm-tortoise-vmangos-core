-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_ubrs_capture_worg_pup' WHERE `script_name` = '' AND `entry` IN (15998);
