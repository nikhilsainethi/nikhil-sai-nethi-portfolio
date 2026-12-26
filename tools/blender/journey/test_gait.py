"""python3 -m unittest test_gait   (from this folder)"""
import math
import unittest

import gait

FRAMES = [i / 4 for i in range(0, 97)]  # quarter frames over one whole cycle


def distance(a, b):
    return math.dist(a, b)


class Gait(unittest.TestCase):
    def test_the_cycle_repeats(self):
        for hold in gait.HOLDS:
            for frame in (0, 5, 11.5):
                a, b = gait.pose(frame, hold), gait.pose(frame + gait.CYCLE, hold)
                for joint in a:
                    self.assertLess(distance(a[joint], b[joint]), 1e-9, joint)

    def test_the_second_step_mirrors_the_first(self):
        a, b = gait.pose(3, "plain"), gait.pose(3 + gait.CYCLE / 2, "plain")
        for joint in ("hip", "knee", "ankle", "ball", "heel"):
            left, right = a[f"{joint}_l"], b[f"{joint}_r"]
            self.assertLess(distance((-left[0], left[1], left[2]), right), 1e-6, joint)

    def test_a_planted_foot_does_not_slide(self):
        """Whatever touches the ground moves back at walking speed, so it stands still in the world."""
        speed = gait.STEP / gait.STEP_FRAMES
        for side in "lr":
            for frame in FRAMES:
                before, after = gait.pose(frame, "plain"), gait.pose(frame + 0.25, "plain")
                for part in gait.planted(frame, side) & gait.planted(frame + 0.25, side):
                    p, q = before[f"{part}_{side}"], after[f"{part}_{side}"]
                    self.assertLess(abs(q[1] - p[1] + speed * 0.25), 0.001, (side, part, frame))
                    self.assertLess(abs(q[0] - p[0]), 0.001, (side, part, frame))

    def test_both_feet_are_down_at_every_step(self):
        for frame in (0, 12, 24):
            pose = gait.pose(frame, "plain")
            for side in "lr":
                self.assertTrue(gait.planted(frame, side), (frame, side))
                lowest = min(pose[f"heel_{side}"][2], pose[f"ball_{side}"][2])
                self.assertLess(abs(lowest), 0.002, (frame, side))

    def test_there_is_always_a_foot_down_and_none_below_ground(self):
        for frame in FRAMES:
            pose = gait.pose(frame, "plain")
            self.assertTrue(gait.planted(frame, "l") or gait.planted(frame, "r"), frame)
            for side in "lr":
                for part in ("heel", "ball", "toe"):
                    self.assertGreater(pose[f"{part}_{side}"][2], -0.002, (frame, side, part))

    def test_bones_keep_their_length(self):
        for hold in gait.HOLDS:
            for frame in FRAMES:
                pose = gait.pose(frame, hold)
                for side in "lr":
                    for a, b, length in (("hip", "knee", gait.THIGH), ("knee", "ankle", gait.SHIN),
                                         ("shoulder", "elbow", gait.UPPER_ARM), ("elbow", "wrist", gait.FOREARM)):
                        self.assertLess(abs(distance(pose[f"{a}_{side}"], pose[f"{b}_{side}"]) - length), 0.001, (hold, frame, a, side))

    def test_knees_bend_forward_and_nothing_jumps(self):
        for hold in gait.HOLDS:
            for frame in FRAMES:
                pose, following = gait.pose(frame, hold), gait.pose(frame + 0.25, hold)
                for side in "lr":
                    hip, knee, ankle = (pose[f"{j}_{side}"] for j in ("hip", "knee", "ankle"))
                    t = (hip[2] - knee[2]) / (hip[2] - ankle[2])
                    self.assertGreater(knee[1], hip[1] + (ankle[1] - hip[1]) * t - 0.002, (frame, side))
                for joint in pose:
                    self.assertLess(distance(pose[joint], following[joint]), 0.045, (hold, frame, joint))


if __name__ == "__main__":
    unittest.main()
