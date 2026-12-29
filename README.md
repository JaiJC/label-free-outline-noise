# Label-free cell outline under noise

A small check on one public label-free cell image. Cells imaged without stains or fluorescent labels give low-contrast pictures, and every later measurement (size, shape, movement) starts from the outline. This measures how much the measured cell area moves when noise is added to the image, with and without a light smoothing step before the outline is drawn.

## Data

scikit-image's bundled sample image `data.cell()`: a quantitative phase image of one cell floating in saline, taken with a digital holographic microscope, no label. 660 x 550 pixels at 0.107 micrometres per pixel. It ships inside the scikit-image package, so nothing is downloaded and no other data is used.

## How to run

    python3 -m pip install -r requirements.txt
    python3 outline_noise_check.py        # main result, about 35 s on one CPU core
    python3 threshold_diagnostic.py       # why the plain outline drifts
    python3 make_figure.py                # writes figure_outlines.png

The noise uses a fixed random seed, so the output should match `results.txt` and `threshold_diagnostic.txt` exactly. I last ran it with Python 3.13, numpy 2.5.3, scipy 1.18.1, scikit-image 0.26.0 and matplotlib 3.11.2.

## Method

1. Outline the cell with an Otsu threshold (an automatic cut-off between background and cell), drop objects under 50 pixels and keep the largest object. Two versions: plain, and with Gaussian smoothing (sigma 2 pixels) first.
2. Measure the background noise as the standard deviation of pixels more than 40 pixels from the cell (6.7 grey levels).
3. Add Gaussian noise at 1, 2, 4, 8 and 16 times that level, 200 noisy copies per level.
4. Report the median and 95th percentile of the absolute change in measured area against the same method on the clean image, and how often the outline finds more than one object (false specks).

## Result

At 4 times the background noise the plain outline is off by a median 9.9% and finds false specks in every copy. The smoothed outline is off by 0.2% (worst 5% of copies: 0.5%) and finds none. At 16 times the noise the smoothed outline is still within about 1%. The full table is in `results.txt`.

The plain outline overestimates the area because the noise pulls the Otsu threshold down from 122 to about 72 grey levels, so the outline grows into the bright halo around the cell. At 8 and 16 times the noise, holes inside the cell partly cancel that growth, which is why the plain error is smaller there than at 4 times (`threshold_diagnostic.txt`).

## Limits

- One image of one cell. It says nothing about any company's own images or tracking method.
- The noise is simulated Gaussian noise, not real camera noise, phase wrapping or focus drift.
- This cell stands out strongly from the background (a step of 114 grey levels against 6.7 of background spread), which is easier than many label-free scenes.
- Only a single frame is tested, not tracking over time.

## Files

- `outline_noise_check.py`: the main check
- `threshold_diagnostic.py`: threshold and area for one noisy copy per level
- `make_figure.py`: the three-panel figure
- `results.txt`, `threshold_diagnostic.txt`, `figure_outlines.png`: outputs from my last run
