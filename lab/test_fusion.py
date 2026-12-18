"""Synthetic contract tests, independent of model weights and real images."""
import unittest
from fusion import combine


class FusionTests(unittest.TestCase):
    def check(self, scenes, tags, scene, expected):
        before = (scenes.copy(), tags.copy())
        result = combine(scenes, tags)
        self.assertEqual(result["scene"], scene)
        self.assertIsInstance(result["tags"], list)
        self.assertCountEqual(result["tags"], expected)
        self.assertIs(result["review"], scene is None or not expected)
        self.assertEqual((scenes, tags), before)

    def test_mixed_beach(self):
        self.check({"street": .1, "beach": .7, "pier": .2},
                   {"bird": .65, "person": .99, "boat": .2},
                   "beach", ["person", "bird"])

    def test_thresholds_inclusive(self):
        self.check({"highway": .3, "bridge": .29999},
                   {"car": .6, "bus": .59999, "road": 1.0, "plane": 0.0},
                   "highway", ["car", "road"])

    def test_weak_scene_preserves_tags(self):
        self.check({"forest": .29999}, {"animal": .96}, None, ["animal"])

    def test_weak_tags_preserve_scene(self):
        self.check({"park": 1.0}, {"dog": .59}, "park", [])

    def test_no_scores(self):
        self.check({}, {}, None, [])
        self.check({}, {"person": .9}, None, ["person"])
        self.check({"river": .97}, {}, "river", [])

    def test_same_label_independent_scores(self):
        self.check({"bridge": .9}, {"bridge": .5, "boat": .8}, "bridge", ["boat"])
        self.check({"bridge": .2, "city": .8}, {"bridge": .8}, "city", ["bridge"])

    def test_invalid_even_if_other_label_wins(self):
        for bad in (-.01, 1.01, float("inf"), float("-inf"), float("nan"), "0.7", None, True):
            for channel in (0, 1):
                with self.subTest(bad=bad, channel=channel):
                    args = [{"beach": .9}, {"boat": .9}]
                    args[channel]["other"] = bad
                    with self.assertRaises(ValueError):
                        combine(*args)


if __name__ == "__main__":
    unittest.main()
