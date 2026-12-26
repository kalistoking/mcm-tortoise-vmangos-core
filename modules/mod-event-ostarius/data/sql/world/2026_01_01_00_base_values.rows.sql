-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `creature_template` SET `ai_name`='EventAI' WHERE `entry`=80970;
UPDATE `gameobject_template` SET `flags`=0, `data3`=5503801 WHERE `entry`=142343;
UPDATE `quest_template` SET `StartScript`=40107 WHERE `entry`=40115;
