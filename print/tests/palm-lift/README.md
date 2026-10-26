# Palm bed-lift test

## Full case-half silhouette

`Case-half-silhouette-20mm.stl` is the full left case half's outer top-view outline, filled across all internal openings and extruded vertically 20 mm. Dimensions: approximately 220.83 x 203.74 x 20 mm. It has a flat bottom, straight vertical sides, no slits and no chamfer. The footprint remains at 100% scale and the original XY orientation is retained.

The separate native file `cad/tests/Case-half-silhouette.FCStd` has an editable `SilhouetteExtrusion.LengthFwd`. This is a solid model: actual material consumption depends on slicer walls, top/bottom layers and infill. It is not a preconfigured low-material wall-only print. Preview the estimated time and filament before printing and record the chosen settings. Its uniform walls/floor differ from the case, so failure or success does not directly validate the complete shell.

Regenerate the mesh with `python3 scripts/make_case_silhouette_test.py` (numpy/manifold3d), then the native file with FreeCAD's Python running `scripts/make_case_silhouette_freecad.py`. Native solid/volume and exported mesh closure checks pass; slicing and physical results are pending. Production geometry is unchanged.

## Bottom chamfer experiment

`Palm-lift-test-left-flat-bottom-chamfer-0p5.stl` is a separate flat-bottom coupon with a nominal 0.5 mm x 45-degree chamfer on the outer bottom perimeter and **no slits**. Print in the supplied orientation as one object. Compare against `Palm-lift-test-left-flat-bottom.stl` with identical settings. It retains the same overall dimensions, recess and floor. The bevel removes stock only in the bottom 0.5 mm and slightly reduces first-layer contact; it has not been proven to reduce lifting.

Regenerate with `python3 scripts/make_palm_lift_test.py --trim-rear --bottom-chamfer`. This is a coupon-only change. The full case and bottom covers are unchanged; a continuous assembled case/cover chamfer has not been implemented. Inspect the first few sliced layers to confirm the bevel is represented and record physical results. Component closure checks pass; slicing and physical results are pending.

## Two-slit wall experiment

`Palm-lift-test-left-flat-bottom-two-slits.stl` adds two 1.2 mm-wide vertical slits on the outer/front arc where lifting was reported. The cuts pass through the wall, extend slightly into the adjoining floor edge, and stop 1.2 mm above the original bed plane, leaving bottom bridges. They are open at the top. The first-layer contact area matches the flat-bottom version without slits. Overall dimensions remain approximately 123 x 114 x 30 mm.

Compare this against `Palm-lift-test-left-flat-bottom.stl` using identical print settings. Inspect that the slicer leaves both slots open above the bridges; do not add support inside them. Record lifting as described below. These are only test-piece cuts; the native case and production shells have not received slits. Neither reduced lifting nor strength is established yet.

Regenerate with `python3 scripts/make_palm_lift_test.py --trim-rear --wall-slits`.

## Files

- **Palm-lift-test-left-flat-bottom.stl**: current smaller test, approximately 123.17 x 113.98 x 30 mm. Raised rear stock and switch remnants removed; original palm recess, floor and rounded outer edge retained, with the underside recess filled flush. This matches the updated production shell.
- **Palm-lift-test-left-trimmed.stl**: the earlier recessed-underside control, same overall footprint and height. Keep for a direct comparison.
- **Palm-lift-test-left.stl**: larger crop of the updated filled shell with adjoining rear geometry, approximately 131 x 137 x 50 mm.

Print in the supplied orientation as **one object**. Do not split and rearrange overlapping source components. No crop rotates the model or changes the original bed plane. The smaller versions follow the native palm outline with a 9 mm margin and have an artificial rear collar cut at native Z28.

## Test procedure

Inspect the slice and provide accessible supports where required. To compare the recessed control and flat-bottom variant, keep printer, material, plate preparation, temperatures, cooling, layer/wall/infill settings, supports and brim settings the same. Record any differences from the original full-shell print. The flat-bottom version deliberately increases first-layer contact area by about 6445 mm2.

Watch the outer/front palm edge identified in the owner's photograph. Record whether lifting starts during printing or only after cooling, and the approximate layer/time. After cooling, photograph it against a flat reference and measure the largest gap if practical. Use the same inspection method each time. Save the slicer project/profile. Change one factor at a time in subsequent tests.

The reduced parts change cooling, adhesion footprint and contraction loads. Staying flat does **not** prove the complete shell will stay flat. These are screening tests, not validated substitutes for a full-shell print.

## Generation and validation

Requires `numpy` and `manifold3d`. Run `python3 scripts/make_palm_lift_test.py --trim-rear` for the flat-bottom smaller test, or omit the flag for the larger crop. The recessed control is retained from the earlier Git revision and is not regenerated from the updated shell.

The generator verifies the source checksum, clips original closed components independently, preserves orientation and verifies the exported float32 components. It does not globally unite the shell. `crop-definition.json` and `palm-outline.json` record the boundaries; audits record hashes, dimensions and bed-contact area. Those checks do not establish successful slicing or physical behavior.

Slicer validation: pending. Physical print and lifting result: pending.

## Pinned source for these controls

The earlier palm and silhouette variants use the flat-bottom, pre-production-slit shell at Git revision `e88dac3`. The generators retrieve that pinned source from Git history when it differs from the current production STL. Keep repository history available to regenerate these controls. Production shells now have separate mirrored 0.5 mm wall slits; existing controls do not automatically inherit them.
