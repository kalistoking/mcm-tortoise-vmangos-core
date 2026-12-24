-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_naxx_arcane_cloaking' WHERE `script_name` = '' AND `entry` IN (28006);
UPDATE `spell_template` SET `script_name` = 'spell_thaddius_tesla_effect' WHERE `script_name` = '' AND `entry` IN (28098, 28110);
UPDATE `spell_template` SET `script_name` = 'spell_kelthuzad_chains' WHERE `script_name` = '' AND `entry` IN (28408);
UPDATE `spell_template` SET `script_name` = 'spell_sapphiron_summon_blizzard' WHERE `script_name` = '' AND `entry` IN (28560);
UPDATE `spell_template` SET `script_name` = 'spell_faerlina_widows_embrace_kill' WHERE `script_name` = '' AND `entry` IN (28732);
UPDATE `spell_template` SET `script_name` = 'spell_sapphiron_despawn_ice_block' WHERE `script_name` = '' AND `entry` IN (30132);
UPDATE `spell_template` SET `script_name` = 'spell_sapphiron_ice_block' WHERE `script_name` = '' AND `entry` IN (28535);
