-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_ras_frostwhisper_human_form' WHERE `script_name` = '' AND `entry` IN (17190);
UPDATE `spell_template` SET `script_name` = 'spell_gandling_shadow_portal' WHERE `script_name` = '' AND `entry` IN (17950);
UPDATE `spell_template` SET `script_name` = 'spell_scholo_summon_bone_minions' WHERE `script_name` = '' AND `entry` IN (27687);
UPDATE `spell_template` SET `script_name` = 'spell_scholo_summon_bone_mages' WHERE `script_name` = '' AND `entry` IN (27695);
