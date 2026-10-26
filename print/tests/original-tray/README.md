# Original tray: one-slit lifting test

The owner reported on 26 October 2026 that a cropped print of the original, flat-bottom tray lifted from the bed. This experiment changes that simpler tray rather than the current keyboard shell.

## Files

- `Original-tray-half-control.stl`: byte-identical copy of the original `beam-tray-half.stl`.
- `Original-tray-half-one-slit.stl`: same tray, with one 1.2 mm-wide vertical slit in the outer/front palm wall. The slit extends slightly inward into the floor edge and leaves a 1.2 mm bottom bridge. No other design feature is changed.

Coordinates, orientation and bounding dimensions are unchanged: approximately 245.51 x 207.70 x 18 mm. The native file's bed plane is Z=-3 mm; the modified model retains that plane, so apply the same bed placement/transform as the control in the slicer.

The screenshot does not define the negative part's exact dimensions or transform. That crop has **not** been recreated or guessed into this STL. Retain the same negative part and object placement from the successful baseline slicer project, replacing only the tray model. Verify the slot remains in the retained portion and appears open above its bottom bridge. Save a new slicer project to preserve the baseline.

Use identical printer, filament, plate preparation, wall/infill/top/bottom settings, cooling, temperatures, supports and brim for the comparison. Record when lifting starts, its location and the gap after cooling. The original flat bottom lifting indicates the current case's underside recess cannot by itself explain the observed behavior.

The slit model is one connected closed mesh after float32 STL export. Added volume is zero; approximately 96.72 mm3 is removed. First-layer contact area is unchanged. This is geometry verification, not proof of successful slicing or reduced lifting. Physical slit-test result is pending.

Regenerate with `python3 scripts/make_original_tray_slit_test.py` using numpy and manifold3d. The current production native model and print files are not affected.

## Physical result and narrower slit

The owner reports that the 1.2 mm slit appears to have stopped the observed lifting in this test. This is a reported successful trial, not proof across materials/profiles or the current shell.

`Original-tray-half-one-slit-0p3mm.stl` reduces only the slit width to 0.3 mm, keeping its centerline, radial reach, 1.2 mm bottom bridge, placement and first-layer footprint unchanged. Reuse the exact negative crop and print profile. Inspect the sliced toolpaths: if the gap is closed or the printed edges fuse, the intended stress break may no longer be present. Record whether the physical gap remains open and whether lifting recurs. Narrower test result is pending.

Regenerate with `python3 scripts/make_original_tray_slit_test.py --width 0.3`. The original 1.2 mm file is retained for comparison.
