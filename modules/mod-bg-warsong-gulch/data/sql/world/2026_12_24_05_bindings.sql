-- Script bindings of this module that every installation needs.
UPDATE `gameobject_template` SET `script_name` = 'go_wsg_flag' WHERE `script_name` = '' AND `entry` IN (179830, 179831);
