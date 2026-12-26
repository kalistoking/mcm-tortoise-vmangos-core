-- Rows of this module: values the base database held before it took Tortoise's values back. Runs before the
-- module's other rows files, and again without harm.
DELETE FROM `creature_ai_events` WHERE `id`=952401;
DELETE FROM `creature_ai_events` WHERE `id`=952403;
DELETE FROM `creature_ai_scripts` WHERE `id`=952401;
DELETE FROM `creature_ai_scripts` WHERE `id`=952403;
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=3457;
UPDATE `creature_template` SET `spell_list_id`=0 WHERE `entry`=9524;
UPDATE `gossip_menu_option` SET `action_menu_id`=0, `action_script_id`=5500602 WHERE `menu_id`=1882 AND `id`=0;
DELETE FROM `gossip_scripts` WHERE `id`=1882;
