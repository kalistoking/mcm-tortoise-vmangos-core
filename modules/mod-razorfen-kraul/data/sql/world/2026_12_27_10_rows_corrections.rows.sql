-- Willix the Importer: the escort ends at waypoint 45 of the C++'s path (1948.35, 1571.35), where he says his last line
-- and stands. The rows had the position of waypoint 46, which the C++ never reaches, 5 yd further.
UPDATE `creature_movement_template` SET `position_x`=1948.35, `position_y`=1571.35, `position_z`=80.96 WHERE `entry`=4508 AND `point`=46;
