-- Damian the Ripper's Backstab 46320 ignores armor: the rows cast the spell itself, where the C++ cast a copy with
-- SPELL_CUSTOM_IGNORE_ARMOR (32). Without it armor cuts the hit below the health share its base points name.
-- Runs after the base values and again without harm.
UPDATE `spell_template` SET `customFlags` = `customFlags` | 32 WHERE `entry` = 46320 AND `build` = 5875;
