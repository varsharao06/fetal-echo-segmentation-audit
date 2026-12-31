# Fetal echo segmentation · Why the first-row masks were empty

**Team project by Varsha S Rao and collaborators**

## The cleanup filter could not have erased a repeated column

The original indexing error repeated one row down the image. Inside the analysis window, every active pixel in that row would produce a connected vertical strip at least **210 pixels** in area. The cleanup step keeps connected regions of **60 pixels or more**.

All six repeated-row masks ended empty. Therefore, none of the retained horizontal positions in the copied row was active before the component-size filter ran. The saved totals cannot tell us what was in the excluded side margins.

| Check | Result |
|---|---:|
| Analysis window per panel | 210 × 232 pixels |
| Window pixels across six panels | 292,320 |
| Repeated-row foreground pixels | 0 |
| Full-mask foreground pixels | 119,419 |

## A second check using only the total

Each complete column adds 210 pixels. If every output consisted entirely of repeated rows within the window, the combined foreground count would be a multiple of 210.

| Complete columns across panels | Pixels | Difference from 119,419 |
|---|---:|---:|
| 568 | 119,280 | 139 fewer |
| 569 | 119,490 | 71 more |

The full-mask total falls between those counts. **At least 71 pixel labels would have to change** to make all panels row-identical within their windows. This is a necessary lower bound from the count alone. The spatial arrangement could require many more changes. A divisible total alone would never prove that rows were repeated.

## How the check works

The current [segmentation code](segment.py) uses a 256 × 256 grid. It removes the first 46 rows and 12 columns on either side. The old path copies the first row before clipping. Within the rectangular window each surviving run of width w produces a connected region of 210 × w pixels. Even a single column survives the filter.

The audit uses the [saved summary](recorded.json) from six rendered preview panels. It checks the recorded window area, panel counts, foreground totals and repeated-row geometry. These checks explain a software error. They do not assess anatomy or segmentation accuracy. The script assumes the saved run's geometry and threshold. Recheck these settings if the segmentation code changes.

## Reproduce the audit

From the existing repository root with Python 3.12, run the following commands.

```sh
python strip_audit.py
python -m unittest -v test_strip_audit
```

Only the standard library is needed. The tests cover all 232 possible positive strip widths and all 1,393 possible totals of complete columns. The audit does not access images or masks or rerun segmentation.
