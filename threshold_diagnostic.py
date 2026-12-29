#!/usr/bin/env python3
"""Why the plain outline drifts under noise.

Noise widens the grey-level histogram, which pulls the automatic (Otsu) threshold down,
so the plain outline grows into the bright halo around the cell. At higher noise, dark
holes appear inside the cell and partly offset that growth. This prints the threshold and
the cell area, with and without holes filled, for one noisy copy at 4, 8 and 16 times the
background noise. Same image and settings as outline_noise_check.py."""
import numpy as np
from scipy import ndimage as ndi
from skimage import data, filters, measure, morphology

img = data.cell().astype(float)
PX = 0.107  # micrometres per pixel

sm = filters.gaussian(img, 2, preserve_range=True)
mask0 = sm > filters.threshold_otsu(sm)
far = ~ndi.binary_dilation(mask0, morphology.disk(40))
bg_sd = img[far].std()

t0 = filters.threshold_otsu(img)
m0 = morphology.remove_small_objects(img > t0, max_size=49)
p0 = max(measure.regionprops(measure.label(m0)), key=lambda p: p.area)
print(f"clean image: threshold {t0:.1f}, cell area {p0.area*PX*PX:.1f} um2 (holes filled {p0.area_filled*PX*PX:.1f})")

rng = np.random.default_rng(5)
for k in (4, 8, 16):
    noisy = img + rng.normal(0, k * bg_sd, img.shape)
    t = filters.threshold_otsu(noisy)
    m = morphology.remove_small_objects(noisy > t, max_size=49)
    lab = measure.label(m)
    p = max(measure.regionprops(lab), key=lambda p: p.area)
    print(f"{k:>2d}x noise: threshold {t:.1f}, cell area {p.area*PX*PX:.1f} um2 "
          f"(holes filled {p.area_filled*PX*PX:.1f}), objects found {lab.max()}")
