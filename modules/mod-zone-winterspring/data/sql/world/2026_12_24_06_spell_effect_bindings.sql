-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_ranshalla_traps' WHERE `script_name` = '' AND `entry` IN (18955, 18993);
UPDATE `spell_template` SET `script_name` = 'spell_ranshalla_despawn' WHERE `script_name` = '' AND `entry` IN (18954);
