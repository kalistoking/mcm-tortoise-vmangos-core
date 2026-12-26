-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
UPDATE `gameobject` SET `spawntimesecsmin`=0, `spawntimesecsmax`=0 WHERE `guid`=32045;
