-- The first move of an escort comes 2.5 s after its start (npc_escortAI, m_uiDelayBeforeTheFirstWaypoint). Grimstone and
-- Private Rocknot set off at once in the rows; every other escort's rows have the delay.
-- Grimstone (blackrock_depths.cpp, npc_grimstoneAI phase 0): his line and the gate at 1 s, the first step 2.5 s later.
UPDATE `generic_scripts` SET `datalong3`=2500 WHERE `id`=2300123 AND `command`=60;
-- Private Rocknot, the third ale (npc_rocknotAI): the line or the cheer at 1.5 s, the first step 2.5 s after the line.
-- Data flag 0x200: the delay is in ms.
UPDATE `quest_end_scripts` SET `delay`=1500, `data_flags`=`data_flags`|512 WHERE `id`=4295 AND `delay`=2 AND `command` IN (0,1);
UPDATE `quest_end_scripts` SET `delay`=4000, `data_flags`=`data_flags`|512 WHERE `id`=4295 AND `delay`=2 AND `command`=3;
-- Private Rocknot, Nagmara's potion: cast at 9 s, his first step 2.5 s later.
UPDATE `generic_scripts` SET `delay`=11500, `data_flags`=`data_flags`|512 WHERE `id`=2300037 AND `delay`=9 AND `command`=3;
