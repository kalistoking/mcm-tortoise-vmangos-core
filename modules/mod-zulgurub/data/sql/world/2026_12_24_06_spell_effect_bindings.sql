-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_hakkar_blood_siphon' WHERE `script_name` = '' AND `entry` IN (24324);
UPDATE `spell_template` SET `script_name` = 'spell_hakkar_power_down' WHERE `script_name` = '' AND `entry` IN (24693);
