-- Spell behaviour the core reads from spell_template.customFlags.
-- totem passives
UPDATE `spell_template` SET `customFlags` = `customFlags` | 0x8000000 WHERE `entry` IN (8145, 6474, 8179, 8172, 8167, 8515, 10609, 10612, 5728, 6397, 6398, 6399, 10425, 10426, 23792);
