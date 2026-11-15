"""Seeded simulation of DeepLense-style strong-lensing images (P2, decision D-024).

- deeplense_like : a re-implementation of DeepLenseSim's Model I recipe, where every setting
                   (and every documented quirk of the original code) is an explicit, named switch.

lenstronomy and astropy are needed only when images are drawn (install the `sim` extra);
the settings, seeding and sampling helpers import without them.
"""
