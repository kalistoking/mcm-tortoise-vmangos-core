-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_buru_egg_explosion' WHERE `script_name` = '' AND `entry` IN (19593);
UPDATE `spell_template` SET `script_name` = 'spell_obsidian_drain_mana_back' WHERE `script_name` = '' AND `entry` IN (25671, 25755);
-- A stock vmangos world names 26457 and 26559 'spell_aq40_drain_mana', which no source here registers.
UPDATE `spell_template` SET `script_name` = 'spell_obsidian_nullifier_drain_mana' WHERE `script_name` IN ('', 'spell_aq40_drain_mana') AND `entry` IN (26559);
UPDATE `spell_template` SET `script_name` = 'spell_obsidian_eradicator_drain_mana' WHERE `script_name` IN ('', 'spell_aq40_drain_mana') AND `entry` IN (26457);
