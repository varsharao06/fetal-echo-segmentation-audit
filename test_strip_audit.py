"""Checks on saved counts and the fixed geometry of the reported experiment."""

import json
import unittest

from strip_audit import HEIGHT, MIN_PIXELS, REPORT, WIDTH, audit


class StripTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(REPORT.read_text(encoding="utf-8"))
        self.result = audit(self.record)

    def test_window(self):
        self.assertEqual((HEIGHT, WIDTH), (210, 232))
        self.assertEqual(HEIGHT * WIDTH * self.result["panels"], 292320)

    def test_every_strip_width_survives(self):
        for width in range(1, WIDTH + 1):
            self.assertGreaterEqual(width * HEIGHT, MIN_PIXELS)

    def test_legacy(self):
        self.assertEqual(self.result["legacy_active_columns_across_panels"], 0)
        self.assertEqual(self.record["first_row"]["identical_roi_rows"], 6)

    def test_full_area(self):
        self.assertEqual(self.result["full_foreground"], 119419)
        self.assertEqual(self.result["full_remainder"], 139)

    def test_nearest_possible_total(self):
        distances = [
            abs(self.result["full_foreground"] - n * HEIGHT)
            for n in range(WIDTH * self.result["panels"] + 1)
        ]
        self.assertEqual(min(distances), 71)
        self.assertEqual(self.result["minimum_pixel_changes_to_repeated_rows"], 71)

    def test_wrong_window(self):
        self.record["roi_pixels"] -= 1
        with self.assertRaisesRegex(ValueError, "geometry"):
            audit(self.record)

    def test_invalid_panel_count(self):
        self.record["panels"] = False
        with self.assertRaises(ValueError):
            audit(self.record)

    def test_bad_legacy_area(self):
        self.record["first_row"].update(nonempty=1, foreground_pixels=HEIGHT - 1)
        with self.assertRaisesRegex(ValueError, "repeated-row"):
            audit(self.record)

    def test_inconsistent_full_count(self):
        self.record["full_mask"]["nonempty"] = 0
        with self.assertRaisesRegex(ValueError, "panel"):
            audit(self.record)


if __name__ == "__main__":
    unittest.main()
