#!/usr/bin/env python3
"""Figure for the report: the cell outline on the clean image and on one noisy copy
at 4 times the background noise, without and with smoothing. Writes figure_outlines.png."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage as ndi
from skimage import data, filters, morphology

img = data.cell().astype(float)

def mask_of(im, smooth):
    if smooth:
        im = filters.gaussian(im, smooth, preserve_range=True)
    m = morphology.remove_small_objects(im > filters.threshold_otsu(im), max_size=49)
    return m

sm0 = filters.gaussian(img, 2, preserve_range=True)
mask0 = sm0 > filters.threshold_otsu(sm0)
far = ~ndi.binary_dilation(mask0, morphology.disk(40))
bg_sd = img[far].std()

rng = np.random.default_rng(1)
noisy = img + rng.normal(0, 4 * bg_sd, img.shape)

panels = [
    (img, mask_of(img, 2), "Clean image, smoothed outline"),
    (noisy, mask_of(noisy, 0), "4x noise, plain outline"),
    (noisy, mask_of(noisy, 2), "4x noise, smoothed outline"),
]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), dpi=200)
for ax, (im, m, title) in zip(axes, panels):
    ax.imshow(im, cmap="gray")
    ax.contour(m, levels=[0.5], colors="black", linewidths=0.8)
    ax.set_title(title, fontsize=9)
    ax.axis("off")
fig.tight_layout()
fig.savefig("figure_outlines.png", bbox_inches="tight")
print("wrote figure_outlines.png")
