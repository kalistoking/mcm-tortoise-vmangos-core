-- The respawn time of Sacred Fist Daelus, High Inquisitor Mariella and Brother Eric Vesper, as the C++ sets it when
-- each of them dies: a week for the two bosses (boss_daelus.cpp, boss_mariella.cpp), two hours for Eric Vesper
-- (trashbosses_scarlet_citadel.cpp), whose delay Grand Sorcerer Ardaeus' death raises to a week by script 4511605.
-- The spawn rows hold 25 seconds, so without the C++ the three came back at once. Safe to run twice.
UPDATE `creature` SET `spawntimesecsmin` = 604800, `spawntimesecsmax` = 604800 WHERE `guid` = 1300000 AND `id` = 2000000;
UPDATE `creature` SET `spawntimesecsmin` = 604800, `spawntimesecsmax` = 604800 WHERE `guid` = 1300002 AND `id` = 2000002;
UPDATE `creature` SET `spawntimesecsmin` = 7200, `spawntimesecsmax` = 7200 WHERE `guid` = 1300006 AND `id` = 2000004;
