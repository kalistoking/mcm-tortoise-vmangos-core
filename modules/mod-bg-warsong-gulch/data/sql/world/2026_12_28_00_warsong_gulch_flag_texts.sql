-- The flag messages as TortoiseWoW words them (its strings 605-615). Runs twice safely.
UPDATE `broadcast_text` SET `male_text` = '$n captured the Horde flag!' WHERE `entry` = 9801;
UPDATE `broadcast_text` SET `male_text` = '$n captured the Alliance flag!' WHERE `entry` = 9802;
UPDATE `broadcast_text` SET `male_text` = 'The Horde flag was dropped by $n!' WHERE `entry` = 9806;
UPDATE `broadcast_text` SET `male_text` = 'The Horde flag was picked up by $n!' WHERE `entry` = 9807;
UPDATE `broadcast_text` SET `male_text` = 'The Horde flag was returned to its base by $n!' WHERE `entry` = 9809;
UPDATE `broadcast_text` SET `male_text` = 'The Alliance flag is now placed at its base.' WHERE `entry` = 10022;
UPDATE `broadcast_text` SET `male_text` = 'The Horde flag is now placed at its base.' WHERE `entry` = 10023;
