-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_viscidus_explode' WHERE `script_name` = '' AND `entry` IN (25938);
UPDATE `spell_template` SET `script_name` = 'spell_viscidus_suicide' WHERE `script_name` = '' AND `entry` IN (26003);
UPDATE `spell_template` SET `script_name` = 'spell_cthun_rotate_trigger' WHERE `script_name` = '' AND `entry` IN (26137);
UPDATE `spell_template` SET `script_name` = 'spell_cthun_despawn_tentacles' WHERE `script_name` = '' AND `entry` IN (26399);
UPDATE `spell_template` SET `script_name` = 'spell_aq40_teleport_twin_emperors' WHERE `script_name` = '' AND `entry` IN (29182);
UPDATE `spell_template` SET `script_name` = 'spell_aq40_teleport_final_chamber' WHERE `script_name` = '' AND `entry` IN (29188);
