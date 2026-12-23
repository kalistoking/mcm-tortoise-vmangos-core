-- Undo of shop_items_92010.sql: takes the lab row of the Holiday Cache out of the shop again.
-- Read in by a restart or `.reload shop` (world-wide).
DELETE FROM `shop_items` WHERE `id` = 9201000 AND `item` = 92010;
