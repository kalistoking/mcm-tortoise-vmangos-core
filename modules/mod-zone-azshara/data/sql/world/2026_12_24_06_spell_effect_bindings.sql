-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_azuregos_arcane_vacuum' WHERE `script_name` = '' AND `entry` IN (21147);
UPDATE `spell_template` SET `script_name` = 'spell_azuregos_aura_of_frost' WHERE `script_name` = '' AND `entry` IN (23185);
