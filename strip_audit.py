"""Check the saved totals against the repeated-row geometry in segment.py."""

import json
from pathlib import Path

REPORT = Path(__file__).with_name("recorded.json")
# Reference settings for this saved run. No image libraries are needed.
SIZE = 256
HEIGHT = SIZE - int(SIZE * 0.18)
WIDTH = SIZE - 2 * int(SIZE * 0.05)
MIN_PIXELS = 60


def check_path(row, panels):
    total = row["foreground_pixels"]
    nonempty = row["nonempty"]
    repeated = row["identical_roi_rows"]
    if any(type(x) is not int for x in (total, nonempty, repeated)):
        raise ValueError("Expected integer counts")
    if not 0 <= nonempty <= panels or not panels - nonempty <= repeated <= panels:
        raise ValueError("Inconsistent panel counts")
    if not nonempty * MIN_PIXELS <= total <= nonempty * HEIGHT * WIDTH:
        raise ValueError("Inconsistent foreground area")
    return total


def audit(record):
    panels = record["panels"]
    if type(panels) is not int or panels < 1:
        raise ValueError("Expected a positive panel count")
    if panels * HEIGHT * WIDTH != record["roi_pixels"]:
        raise ValueError("Unexpected window geometry")
    if MIN_PIXELS > HEIGHT:
        raise ValueError("A single column could be filtered out")
    legacy = record["first_row"]
    old = check_path(legacy, panels)
    full = check_path(record["full_mask"], panels)
    if legacy["identical_roi_rows"] != panels or old % HEIGHT:
        raise ValueError("Inconsistent repeated-row geometry")
    if old < legacy["nonempty"] * HEIGHT:
        raise ValueError("Missing complete columns")
    remainder = full % HEIGHT
    return {
        "panels": panels,
        "height": HEIGHT,
        "width": WIDTH,
        "minimum_kept_area": MIN_PIXELS,
        "legacy_active_columns_across_panels": old // HEIGHT,
        "full_foreground": full,
        "full_remainder": remainder,
        "minimum_pixel_changes_to_repeated_rows": min(remainder, HEIGHT - remainder),
    }


if __name__ == "__main__":
    print(json.dumps(audit(json.loads(REPORT.read_text(encoding="utf-8"))), indent=2))
