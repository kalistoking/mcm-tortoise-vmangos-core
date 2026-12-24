-- Binds the dummy aura scripts of mod-miscellaneous. Applied with the module's C++ on and off.
UPDATE `spell_template` SET `script_name` = 'spell_waiting_to_resurrect' WHERE `entry` IN (2584);
UPDATE `spell_template` SET `script_name` = 'spell_party_fever' WHERE `entry` IN (6758);
UPDATE `spell_template` SET `script_name` = 'spell_party_time' WHERE `entry` IN (8067);
UPDATE `spell_template` SET `script_name` = 'spell_sleep_until_cancelled' WHERE `entry` IN (6606);
UPDATE `spell_template` SET `script_name` = 'spell_stoned' WHERE `entry` IN (10255);
UPDATE `spell_template` SET `script_name` = 'spell_suppression_phase' WHERE `entry` IN (12623);
UPDATE `spell_template` SET `script_name` = 'spell_undying_soul' WHERE `entry` IN (20939);
UPDATE `spell_template` SET `script_name` = 'spell_love_is_in_the_air_scent' WHERE `entry` IN (26681, 26682);
UPDATE `spell_template` SET `script_name` = 'spell_permanent_feign_death' WHERE `entry` IN (29266);
UPDATE `spell_template` SET `script_name` = 'spell_battle_ram_follow' WHERE `entry` IN (21827, 21863);
UPDATE `spell_template` SET `script_name` = 'spell_intoxicating_venom' WHERE `entry` IN (24596);
UPDATE `spell_template` SET `script_name` = 'spell_midsummer_ribbon_pole' WHERE `entry` IN (29705, 29726, 29727);
