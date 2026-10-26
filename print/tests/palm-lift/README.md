# Left palm bed-lift test

## Trimmed version

Use `Palm-lift-test-left-trimmed.stl` for the palm-only version requested after slicer review. It removes the raised rear slope and switch-opening remnants, retaining the complete recess, original floor and rounded outer edge. Approximately 123.17 x 113.98 x 30.00 mm. The crop follows the native palm outline with a 9 mm margin and removes rear stock above native Z28. This produces an artificial flat cut on the rear collar. No new floor or reinforcement was added; print orientation and bed plane are unchanged. Import as one object.

Regenerate with `python3 scripts/make_palm_lift_test.py --trim-rear`. `palm-outline.json` records the sampled native reference outline. The untrimmed file remains available for comparison. Removing more adjoining stock further changes contraction loads; neither version is guaranteed to reproduce full-shell lifting. Trimmed component mesh checks pass; slicing and physical print remain pending.

## Original larger crop

Print `Palm-lift-test-left.stl` in the orientation supplied. Dimensions are approximately 130.93 x 136.74 x 50.01 mm. This is a cropped copy of the current left shell, retaining the complete palm opening/surround, full-height outer wall and adjacent shell. No floor, reinforcement or anti-warp feature was added. The original bed plane is retained; the mesh was translated in X/Y only.

Import as **one object**. Do not split and rearrange its overlapping source components. Inspect the slice and provide accessible supports where required, as for the full shell. The cut edges and partial key openings are artificial test boundaries, not new case features.

## First print: establish a baseline

Use the material, plate, preparation, orientation relative to the printer, layer/wall/infill settings, temperatures, cooling, supports and brim settings from the shell that lifted, as closely as you can reproduce them. Record any differences. Do not introduce several anti-warp changes in this first test.

Watch the outer/front palm edge identified in the owner's photograph. Record whether it starts lifting during printing or only after cooling, and the approximate layer/time. After cooling, photograph the side against a flat reference and measure the largest gap if practical. Use the same inspection method for later tests.

A reduced part changes cooling, adhesion footprint and contraction loads. If it stays flat, that does **not** prove the full shell will stay flat. This is a screening test, not a validated substitute for a full-shell print. The current baseline may also differ from the originally printed shell.

For comparisons, change one factor per test and retain the same crop. Record printer, material, slicer/profile and observed result. A saved slicer project is useful for reproducing the baseline.

## Generation and validation

Run `python3 scripts/make_palm_lift_test.py` from the repository with `numpy` and `manifold3d` installed. The generator checks the source STL checksum, clips each original closed component independently and verifies each float32 exported component. It does not globally merge the shell. `crop-definition.json` records the crop and original component boundaries; `audit.json` records dimensions and checksums. These checks do not establish successful slicing or physical behavior.

Slicer validation: pending. Physical print: pending.
