-- Script names of this module's C++ AI: applied only where that C++ is on.
UPDATE `gameobject_template` SET `script_name` = 'go_mausoleum_door' WHERE `script_name` = '' AND `entry` IN (176594);
UPDATE `gameobject_template` SET `script_name` = 'go_mausoleum_trigger' WHERE `script_name` = '' AND `entry` IN (104593);
