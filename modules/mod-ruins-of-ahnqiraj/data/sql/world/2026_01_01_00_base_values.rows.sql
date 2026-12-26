-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `spell_template` SET `maxAffectedTargets`=12 WHERE `entry`=26457;
UPDATE `spell_template` SET `maxAffectedTargets`=12 WHERE `entry`=26559;
