-- Gothik's entry gate on a fresh instance: shut until Razuvious is done (condition 230040: his slot 6 is done), as the C++
-- sets it when the gate is created and as Tortoise's rows have it. It was open unless Razuvious was in progress.
UPDATE `gameobject_spawn_state` SET `condition_id`=230040, `comment`='Gothik\'s entry: open once Razuvious is done' WHERE `guid`=533006 AND `ord`=0;
