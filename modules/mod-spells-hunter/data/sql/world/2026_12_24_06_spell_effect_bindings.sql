-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_hunter_tame_beast_channel' WHERE `script_name` = '' AND `entry` IN (13535);
UPDATE `spell_template` SET `script_name` = 'spell_hunter_tame_despawn_caster' WHERE `script_name` = '' AND `entry` IN (19614);
