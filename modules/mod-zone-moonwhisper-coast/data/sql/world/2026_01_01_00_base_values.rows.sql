-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `quest_template` SET `SpecialFlags`=2 WHERE `entry`=42085;
