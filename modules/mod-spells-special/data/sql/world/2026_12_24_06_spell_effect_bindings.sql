-- Script bindings of the spell effects this module took over from the core; every installation needs them.
UPDATE `spell_template` SET `script_name` = 'spell_racial_berserking' WHERE `script_name` = '' AND `entry` IN (20554, 26296, 26297);
UPDATE `spell_template` SET `script_name` = 'spell_racial_blood_fury' WHERE `script_name` = '' AND `entry` IN (20572);
UPDATE `spell_template` SET `script_name` = 'spell_creature_hate_to_zero' WHERE `script_name` = '' AND `entry` IN (9204);
UPDATE `spell_template` SET `script_name` = 'spell_creature_knock_away' WHERE `script_name` = '' AND `entry` IN (10101);
UPDATE `spell_template` SET `script_name` = 'spell_creature_mana_burn_area' WHERE `script_name` = '' AND `entry` IN (26626);
UPDATE `spell_template` SET `script_name` = 'spell_spirit_healer_res' WHERE `script_name` = '' AND `entry` IN (17251);
UPDATE `spell_template` SET `script_name` = 'spell_holiday_cheer_mistletoe' WHERE `script_name` = '' AND `entry` IN (26218);
UPDATE `spell_template` SET `script_name` = 'spell_winter_wondervolt_trap' WHERE `script_name` = '' AND `entry` IN (26275);
UPDATE `spell_template` SET `script_name` = 'spell_force_target_bow' WHERE `script_name` = '' AND `entry` IN (6655);
UPDATE `spell_template` SET `script_name` = 'spell_force_self_bow' WHERE `script_name` = '' AND `entry` IN (25716);
UPDATE `spell_template` SET `script_name` = 'spell_ribbon_pole_channel' WHERE `script_name` = '' AND `entry` IN (29710);
UPDATE `spell_template` SET `script_name` = 'spell_love_air_guard' WHERE `script_name` = '' AND `entry` IN (26923);
UPDATE `spell_template` SET `script_name` = 'spell_love_air_citizen' WHERE `script_name` = '' AND `entry` IN (26663, 27541, 27547, 27548, 27549, 27550);
UPDATE `spell_template` SET `script_name` = 'spell_love_air_amorous_timer' WHERE `script_name` = '' AND `entry` IN (27654, 26870);
UPDATE `spell_template` SET `script_name` = 'spell_love_air_end_check' WHERE `script_name` = '' AND `entry` IN (27657);
UPDATE `spell_template` SET `script_name` = 'spell_love_air_remove_amorous' WHERE `script_name` = '' AND `entry` IN (26879);
