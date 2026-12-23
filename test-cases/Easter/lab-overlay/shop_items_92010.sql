-- Lab overlay, applied once per lab world (world DB): the shop row that lets a player buy the Holiday Cache 92010 through the
-- shop addon (the SHEET's DECISIONS 2 default: price 300, region 0). The line has no 92010 row in shop_items, so without it
-- "Buy:92010" answers "BuyResult:itemnotinshop" and eg-death cannot buy its two eggs.
-- Columns are those of `sql/base/tw_world_shop_items.sql` on fork/1181dev. id 9201000 is far above the table's 456 rows; category 1 is
-- the token category; the pool weights of the module read only the 56 pool items, so this row changes no roll.
-- The server reads shop_items at start or on `.reload shop` (world-wide: not while other cards play). Undo: shop_items_92010_undo.sql.
DELETE FROM `shop_items` WHERE `id` = 9201000 OR `item` = 92010;
INSERT INTO `shop_items` (`id`, `category`, `item`, `model_id`, `item_id`, `description`, `description_loc4`, `price`, `region_locked`,
                          `position_x`, `position_y`, `position_z`, `rotation`, `scale`)
VALUES (9201000, 1, 92010, 0, 0, 'Holiday Cache', 'Holiday Cache', 300, 0, 0, 0, 0, 0, 1);
