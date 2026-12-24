-- Binds the spells to the proc scripts of this module.
-- Ruthlessness, Seal Fate
UPDATE `spell_template` SET `script_name` = 'spell_rogue_combo_after_finisher' WHERE `entry` IN (14156, 14160, 14161, 14186, 14190, 14193, 14194, 14195);
-- Relentless Strikes
UPDATE `spell_template` SET `script_name` = 'spell_rogue_relentless_strikes' WHERE `entry` IN (14179);
