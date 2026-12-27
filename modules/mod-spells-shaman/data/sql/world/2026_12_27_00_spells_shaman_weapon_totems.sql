-- Windfury Totem Effect: each pulse hands the shaman's Improved Weapon Totems to the party members.
UPDATE `spell_template` SET `script_name` = 'spell_shaman_weapon_totem_effect' WHERE `script_name` = '' AND `entry` IN (8514, 10607, 10611);
