-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_epl_tower_capture_test' WHERE `script_name` = '' AND `entry` IN (30882);
UPDATE `spell_template` SET `script_name` = 'spell_epl_tower_capture' WHERE `script_name` = '' AND `entry` IN (31929);
UPDATE `spell_template` SET `script_name` = 'spell_epl_tower_kill_credit' WHERE `script_name` = '' AND `entry` IN (32061);
