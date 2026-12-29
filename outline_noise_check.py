#!/usr/bin/env python3
"""How steady is a label-free cell outline when the image gets noisier?
Public data: scikit-image's bundled 'cell' image, a quantitative phase image of one cell floating in saline,
made with a digital holographic microscope (no stain, no fluorescent label). Pixel size 0.107 micrometres.
Needs python3, numpy, scipy, scikit-image."""
import numpy as np
from scipy import ndimage as ndi
from skimage import data, filters, measure, morphology

img = data.cell().astype(float)
PX = 0.107  # micrometres per pixel, from the scikit-image documentation
print(f"Image: {img.shape[0]} x {img.shape[1]} pixels, one cell, no label")

def outline(im, smooth):
    if smooth:
        im = filters.gaussian(im, smooth, preserve_range=True)
    t = filters.threshold_otsu(im)
    mask = morphology.remove_small_objects(im > t, max_size=49)
    lab = measure.label(mask)
    props = measure.regionprops(lab)
    if not props:
        return 0.0, 0
    big = max(props, key=lambda p: p.area)
    return big.area * PX * PX, len(props)

# background noise level: spread of pixels away from the cell
mask0 = filters.gaussian(img, 2, preserve_range=True) > filters.threshold_otsu(filters.gaussian(img, 2, preserve_range=True))
far = ~ndi.binary_dilation(mask0, morphology.disk(40))
bg_sd = img[far].std()
print(f"Background pixel spread (sd): {bg_sd:.1f} grey levels; cell-to-background step: {img[mask0].mean()-img[far].mean():.0f} grey levels")

a0_raw, _ = outline(img, 0)
a0_sm, _ = outline(img, 2)
print(f"\nCell area on the clean image: {a0_raw:.1f} um2 (no smoothing), {a0_sm:.1f} um2 (Gaussian smoothing sigma 2)")
print(f"Equivalent diameter on the clean image (smoothed): {2*np.sqrt(a0_sm/np.pi):.1f} um")

rng = np.random.default_rng(0)
print("\nAdd Gaussian noise (multiples of the background spread), 200 noisy copies per level.")
print("Area error = change in measured cell area versus the same method on the clean image.")
print(f"{'noise':>8s}  {'raw: median error':>18s} {'worst 5%':>9s} {'extra objects':>14s}   {'smoothed: median error':>23s} {'worst 5%':>9s} {'extra objects':>14s}")
out = {}
for mult in (1, 2, 4, 8, 16):
    res = {}
    for name, sm in (("raw", 0), ("smooth", 2)):
        err, extra = [], []
        for _ in range(200):
            noisy = img + rng.normal(0, mult * bg_sd, img.shape)
            a, k = outline(noisy, sm)
            err.append(abs(a - (a0_raw if sm == 0 else a0_sm)) / (a0_raw if sm == 0 else a0_sm) * 100)
            extra.append(k - 1)
        err = np.array(err)
        res[name] = (np.median(err), np.percentile(err, 95), np.mean(np.array(extra) > 0) * 100)
    out[mult] = res
    r, s = res["raw"], res["smooth"]
    print(f"{mult:>6d}x  {r[0]:>16.1f}% {r[1]:>8.1f}% {r[2]:>12.0f}%   {s[0]:>21.1f}% {s[1]:>8.1f}% {s[2]:>12.0f}%")
print("\nextra objects = share of noisy copies where the outline found more than one object (false specks).")
