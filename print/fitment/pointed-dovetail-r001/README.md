# Peaked dovetail coupon

`PeakedDovetailCoupon.3mf` was saved in OrcaSlicer with the owner's current
defaults: D - Voron Trident 300 / 0.4 mm, Polymaker terra green PLA,
0.20mm Standard Ellis. Both parts were arranged separately, retaining Z-up.
Orca completed slicing: 70 layers, approximately 12m01s and 3.23 g.
Upload and Print was submitted; the Trident device dashboard reported Printing
at 0%, running its start sequence. Print completion and physical fit are not
yet verified. The existing default process was used without overrides.

Print both `MaleCoupon.stl` and `SocketCoupon.stl` at 100% scale in their
supplied orientations, with the flat bases on the bed. Keep the socket upright:
its internal ceiling has 45-degree slopes and a point at the top. Disable
supports for this coupon to test that ceiling. Use the filament, layer height
and extrusion settings intended for the case; inspect the sliced preview.

The male is 12.5 x 15.5 x 14 mm and the socket is 8.75 x 15.5 x 14 mm.
Allow space between the two pieces on the bed. No brim or support should remain
on the mating surfaces when testing fit.

Slide the male tongue into the socket from below, bringing their flat bottoms
level. The male grip and socket housing meet at their seam. Check that it seats
without forcing and inspect the printed roof for sagging or roughness. Report
whether it seats fully and whether the fit is loose, snug, or too tight.

This isolates the reviewed front dovetail profile with the proposed peaked roof
and 0.25 mm clearance normal to its slopes. The tools are translated, not scaled.
The housing/grip are simplified; this does not test clamps, case alignment,
surrounding roof stiffness or full-length joint friction. Production cases and
the existing coupon kit are unchanged.

Both saved STLs are single closed components with no nonmanifold edges,
orientation defects or detected self-intersections. Native solids saved and
reopened valid, with zero assembled overlap. Slicing has completed in Orca;
physical fit has not been verified.

Native source: [PeakedDovetailCoupon.FCStd](../../../cad/v4/build/pointed-dovetail-coupon-r001-cold-01/PeakedDovetailCoupon.FCStd).
Declared inputs/parameters: [recipe.json](../../../cad/v4/recipes/pointed-dovetail-coupon-r001/recipe.json).
Generator: `scripts/v4/dovetail_coupon/r001/build.py --out <new-output-directory>`
using the FreeCAD 1.1 Python runtime and its `bin`/`lib` paths on `PYTHONPATH`.
The output directory must not already exist.
