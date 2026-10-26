# Palm bed-lift test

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
