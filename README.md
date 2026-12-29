# Fetal echo segmentation audit

**Team project by Varsha S Rao and collaborators**

An ultrasound segmentation notebook returned a mask with the expected dimensions even after the code discarded every row except the first. This audit reproduces the error, checks the corrected result against a one-line change in the original function and adds a shape check before applying the analysis window.

## Why the output looked valid

The Chan–Vese call in this notebook returns a two-dimensional boolean mask. Indexing that result with `[0]` selects a single row. NumPy then repeats the row when combining it with the two-dimensional region of interest (ROI). The final array has the expected shape, so checking dimensions after this operation misses the problem.

The corrected path retains the entire mask and rejects any unexpected shape or type immediately after segmentation. Only the comparison function deliberately repeats the first row to reproduce the original behavior.

## What the comparison showed

| Measure | First row repeated | Full mask |
|---|---:|---:|
| Nonempty masks | 0 of 6 | 6 of 6 |
| Masks with identical rows across the ROI | 6 of 6 | 0 of 6 |
| Foreground pixels | 0 | 119,419 |
| Share of 292,320 ROI pixels | 0% | 40.85% |

A new software check used six original-image panels from a saved ultrasound preview figure. The panels are rendered copies, not original-resolution scans. The segmentation notebook's own saved mask panel was uniform. These six reruns do not reconstruct that exact case.

The two implementations matched their respective references pixel for pixel after cleanup. The first reference ran the source function as written. The second removed only the final row selection from the solver call. Each reference received the same grayscale inputs as the adapted code.

**No reference annotations were available for these panels.** A nonempty mask only establishes that the method retained foreground pixels. The foreground fraction measures coverage. Anatomical accuracy, chamber identity and clinical performance remain unknown.

## Processing details

1. Resize grayscale input to 256 × 256. Set the first 46 rows and the outer 12 columns on each side to zero. The remaining window is 210 × 232 pixels.
2. Scale by 255 and run Chan–Vese with a checkerboard initialization, a time step of 0.5, tolerance of 0.0001 and a maximum of 200 iterations. Use μ = 0.01, λ₁ = 1 and λ₂ = 1.2. The source figure caption lists μ = 0.02. This audit follows the executable function.
3. Intersect each mask with the same window, then remove connected components smaller than 60 pixels using eight-way connectivity.
4. Count foreground pixels and masks with all ROI rows identical. Exclude the zeroed margins from the coverage denominator.

The source notebook displayed an enhanced image alongside its mask, but the segmentation function separately read the grayscale input. This audit follows that path. A fixed mask over the margins cannot guarantee de-identification.

## Run locally

Use Python 3.12. Install the pinned packages, run the tests and optionally compare your own authorized, de-identified images. Keep input files outside the repository.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python segment.py /path/to/images
```

The command reads PNG, JPEG and BMP files from one directory and prints aggregate counts. It skips symbolic links and subfolders. The function `segment(frame)` returns the corrected boolean mask in memory. No masks or individual measurements are written.

The eight tests check geometry, shape and type validation, handling of the original indexing error, invalid inputs and aggregate totals. The repository excludes scans, masks, notebook exports, identifiers and per-image results. The source panels stay private, so a new run on other inputs will yield different numbers.
