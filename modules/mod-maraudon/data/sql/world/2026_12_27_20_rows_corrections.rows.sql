-- Celebras the Redeemed: the escort ends at waypoint 13 of the C++'s path (654.188, 85.7842). The rows had the position of
-- waypoint 14, which the C++ never reaches, 3.6 yd further.
UPDATE `creature_movement_template` SET `position_x`=654.188, `position_y`=85.7842, `position_z`=-86.8483 WHERE `entry`=13716 AND `point`=14;
