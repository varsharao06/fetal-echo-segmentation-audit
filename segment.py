"""Audit the first-row indexing error in a Chan–Vese ultrasound experiment."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from skimage.segmentation import chan_vese

SIZE = 256
TOP = int(SIZE * 0.18)
SIDE = int(SIZE * 0.05)
MIN_PIXELS = 60


def region():
    keep = np.zeros((SIZE, SIZE), dtype=bool)
    keep[TOP:, SIDE : SIZE - SIDE] = True
    return keep


def solve(frame):
    """Resize, black out the scanner margins and return the full 2D result."""
    if (
        not isinstance(frame, np.ndarray)
        or frame.ndim != 2
        or frame.dtype != np.uint8
        or not frame.size
    ):
        raise ValueError("Expected a nonempty grayscale uint8 image")
    image = cv2.resize(frame, (SIZE, SIZE))
    image[~region()] = 0
    output = chan_vese(
        image.astype(np.float32) / 255.0,
        mu=0.01,
        lambda1=1.0,
        lambda2=1.2,
        tol=1e-4,
        max_num_iter=200,
        dt=0.5,
        init_level_set="checkerboard",
        extended_output=False,
    )
    require_mask(output)
    return output


def require_mask(mask):
    if (
        not isinstance(mask, np.ndarray)
        or mask.shape != (SIZE, SIZE)
        or mask.dtype != np.bool_
    ):
        raise ValueError("Expected a full 256 by 256 boolean mask")


def cleanup(mask):
    """Clip to the analysis window and retain connected regions of 60+ pixels."""
    require_mask(mask)
    clipped = (mask & region()).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(clipped, connectivity=8)
    accepted = stats[:, cv2.CC_STAT_AREA] >= MIN_PIXELS
    accepted[0] = False
    return accepted[labels]


def segment(frame):
    return cleanup(solve(frame))


def compare(frames):
    """Use the same solver result for each pair. Return no images or filenames."""
    roi = region()
    counts = {
        key: {"nonempty": 0, "foreground_pixels": 0, "identical_roi_rows": 0}
        for key in ("first_row", "full_mask")
    }
    n = 0
    for frame in frames:
        raw = solve(frame)
        # Reproduce accidental broadcasting explicitly for the audit only.
        legacy = np.broadcast_to(raw[0], raw.shape)
        for key, mask in (("first_row", legacy), ("full_mask", raw)):
            final = cleanup(mask)
            cropped = final[TOP:, SIDE : SIZE - SIDE]
            counts[key]["nonempty"] += int(final.any())
            counts[key]["foreground_pixels"] += int(np.count_nonzero(final))
            counts[key]["identical_roi_rows"] += int(np.all(cropped == cropped[0]))
        n += 1
    if not n:
        raise ValueError("No supported input images")
    return {"panels": n, "roi_pixels": n * int(roi.sum()), **counts}


def read_images(folder):
    if not folder.is_dir():
        raise ValueError("Folder required")
    for path in sorted(folder.iterdir()):
        if (
            not path.is_symlink()
            and path.is_file()
            and path.suffix.lower() in {".jpg", ".png", ".jpeg", ".bmp"}
        ):
            yield cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    cv2.setLogLevel(0)
    try:
        print(json.dumps(compare(read_images(args.folder)), indent=2))
    except (ValueError, OSError, cv2.error):
        parser.exit(1, "Check input folder and image format. No report generated.\n")
