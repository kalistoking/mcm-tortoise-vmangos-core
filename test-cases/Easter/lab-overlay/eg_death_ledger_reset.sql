-- Lab pre-step of eg-death, before EVERY run (characters DB of the world the card runs on), by the lab; the card cannot write a database.
-- 1. Stop the world: the server holds the egg loot ledger in memory and reads it only at start.
-- 2. Run this with @guid = the guid of the slot's One the card will play (`characters`.`guid`).
-- 3. Start the world. Then eg-death is the next egg card on that slot: an open by eg-open or eg-refund in between writes a record
--    the card's prediction does not count (N = 1, R = 0 at the death: the card's own open is the one record).
-- The restart is world-wide: no other card plays on that world while it happens.
-- No undo: live never removes ledger records, and the slot reset does not touch the table; the next run's pre-step clears again.
SET @guid = NULL;
DELETE FROM `character_egg_loot` WHERE `playerGuid` = @guid;
