import json
import unittest
from pathlib import Path

import numpy as np

from segment import SIDE, TOP, cleanup, compare, region, require_mask, solve


class MaskChecks(unittest.TestCase):
    def test_window(self):
        self.assertEqual((TOP, SIDE), (46, 12))
        self.assertEqual(region().sum(), 210 * 232)
        self.assertFalse(region()[0].any())
        self.assertTrue(region()[-1, 12:244].all())

    def test_row_rejected(self):
        with self.assertRaises(ValueError):
            cleanup(region()[0])

    def test_tuple_rejected(self):
        with self.assertRaises(ValueError):
            require_mask((region(),))

    def test_wrong_dtype(self):
        with self.assertRaises(ValueError):
            require_mask(region().astype(np.uint8))

    def test_window_cleanup(self):
        self.assertTrue(np.array_equal(cleanup(region()), region()))

    def test_original_indexing_with_excluded_row(self):
        mask = region()
        self.assertFalse(cleanup(np.broadcast_to(mask[0], mask.shape)).any())

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            compare([])
        with self.assertRaises(ValueError):
            solve(None)

    def test_counts(self):
        data = json.loads(Path(__file__).with_name("recorded.json").read_text())
        self.assertEqual(data["panels"], 6)
        self.assertEqual(data["roi_pixels"], 6 * int(region().sum()))
        self.assertEqual(data["first_row"]["foreground_pixels"], 0)
        self.assertEqual(data["full_mask"]["foreground_pixels"], 119419)
        for key in ("first_row", "full_mask"):
            row = data[key]
            self.assertTrue(0 <= row["nonempty"] <= 6)
            self.assertTrue(0 <= row["identical_roi_rows"] <= 6)
            self.assertLessEqual(row["foreground_pixels"], row["nonempty"] * 210 * 232)
