-- Written into this card's folder by aq_cards.py: the APPLY part is this file, the RESTORE part is aq-twins-berserk-rows.restore.sql,
-- the precondition SELECT is `check`/`expect` of the card's [[env.sql]]. Edit aq_cards.py, never this copy.
-- SCALED, LAB ONLY (DECISIONS A39, skill scaled-constant-testing; SHEET row TE-U1, rows side). Never into database_updates/, never into a d6 branch.
-- Apply to the LAB rows world only (mod-temple-of-ahnqiraj not loaded: w1), after the final temple_of_ahnqiraj_as_rows.sql.
-- scaled = what: Twins Berserk clock (rows), final: 3600000 / 300000, test: 108000 / 9000 (x0.03, as the C++ conf Twins.BerserkScale = 0.03), where: db
--   creature_ai_events 1527541 (Vek'nilash 15275) and 1527641 (Vek'lor 15276): params 1-2 the first Berserk (60 minutes), params 3-4 the repeat (5 minutes).
-- Not scaled: anything else of the Twins.
-- THE WORLD CACHES THE EVENTS: after the apply AND after the restore the world must `reload creature_ai_events` (console), and only creatures
-- that spawn afterwards take the rows. The card's Setup sends the reload before it hops into a fresh instance.

-- APPLY (before the run; idempotent), then the precondition SELECT, quoted in the verdict:
UPDATE `creature_ai_events` SET `event_param1` = 108000, `event_param2` = 108000, `event_param3` = 9000, `event_param4` = 9000 WHERE `id` = 1527541 AND `creature_id` = 15275;
UPDATE `creature_ai_events` SET `event_param1` = 108000, `event_param2` = 108000, `event_param3` = 9000, `event_param4` = 9000 WHERE `id` = 1527641 AND `creature_id` = 15276;

-- the lab overlay mark (trt B330): `.trace state` lists it in "overlays" until the RESTORE deletes it
CREATE TABLE IF NOT EXISTS `lab_overlay` (`name` VARCHAR(64) NOT NULL PRIMARY KEY, `applied` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP);
REPLACE INTO `lab_overlay` (`name`) VALUES ('aq-twins-berserk-rows');
