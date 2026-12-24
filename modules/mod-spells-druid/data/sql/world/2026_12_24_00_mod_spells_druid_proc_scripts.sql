-- Binds the spells to the proc scripts of this module.
-- Blood Frenzy (haste)
UPDATE `spell_template` SET `script_name` = 'spell_druid_blood_frenzy_haste' WHERE `entry` IN (45729, 45730, 45738);
