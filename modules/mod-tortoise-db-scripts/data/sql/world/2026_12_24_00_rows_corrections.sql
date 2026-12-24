-- mod-tortoise-db-scripts: corrections of rows that the rows files of the database repository put back after its updates
-- have run (a fresh installation applies them in that order). The same statements as its update 20261224080000. Idempotent.
-- Trial rows of the script engine came into the world with the conversion. Tortoise has none of them: entering the
-- Deadmines gave Power Word: Fortitude, Mark of the Wild and Arcane Intellect, the Kobold Tunneler of Northshire rooted
-- itself on aggro, and the Deadmines' door lever was gone once Rhahk'Zor was dead.
DELETE FROM `areatrigger_generic_script` WHERE `trigger_id` = 3746 AND `script_id` = 3746;
DELETE FROM `generic_scripts` WHERE `id` = 3746 AND `comments` LIKE 'Deadmines entrance - AC8 prototype:%';
DELETE FROM `map_player_script` WHERE `map_id` = 36 AND `script_id` IN (3690001, 3690002);
DELETE FROM `generic_scripts` WHERE `id` IN (3690001, 3690002) AND `comments` LIKE 'Deadmines % - AC9 prototype:%';
DELETE FROM `generic_scripts` WHERE `id` = 3053301 AND `comments` LIKE 'Factory Door - AC3 whole:%';
DELETE FROM `gameobject_spawn_state` WHERE `guid` = 26188 AND `ord` = 0 AND `comment` LIKE 'Door Lever: not there once%';
DELETE FROM `creature_ai_events` WHERE `id` = 47502 AND `creature_id` = 475 AND `comment` LIKE 'Kobold Tunneler - AC1 whole:%';
DELETE FROM `creature_ai_scripts` WHERE `id` = 47502 AND `command` IN (74, 95) AND `comments` LIKE 'Kobold Tunneler - %';
