# Design status

## Current V4 case and print set

The current V4 case pair includes the continuous front roofs, PCB reliefs,
4 mm original-profile corner walls and 45-degree rear dovetail supports. The
right case and MCU holder use two M2×8 countersunk screws entering from the
rear exterior. The three bottom covers have a 40-degree, 2 mm deep chamfer
along the exposed outer rim. The internal cover seams stay square with a
2.5 mm wall. The fitment kit includes the corresponding cover mates and
separate cover-rim and MCU-mount coupons.

The recorded builds for the case pair and cover set ran in empty output
directories and passed native save/reopen and the documented mesh and
section checks. Current full-case slicing, physical fit, and cover-rim
strength remain unverified. This repository import checked the mesh and
recipe input hashes against the handoff records.

See the [print set](../print/README.md), the [V4 source and rebuild guide](v4-handoff.md),
and the [case](../cad/v4/releases/mcu-external-r003/manifest.json) and
[cover](../cad/v4/releases/cover-chamfer-r003/manifest.json) release records.

## Imported baseline: r176

- Current shells, covers, 20 mm pitch center keypad, battery carrier and three MCU retention parts.
- MCU mount is shifted 10 mm outward, with matching right-shell anchors and USB opening. Use this matched set; it does not fit the original shell's MCU interface.
- Recessed, through-hole seam inserts and accepted thumb-junction geometry are included on corresponding halves.
- The 20 mm center keypad fit is physically confirmed. A seam coupon fit was confirmed; the final complete assembly is not thereby validated.
- The thumb coupon's slicer preview was accepted. This is not a physical print result.
- The offset MCU mount and actual wired-board assembly still need physical fit testing.

## Requested work

The requirements in `requirements/` describe future refinement, not completed CAD. These include underside continuity and support access, removing unintended fins/protrusions, improving palm/outer-shell transitions, a keywell chamfer, less vertical thumb-surround walls, and a slight forward slope of the center keypad. Keep established main keywell/thumb-key/palm positions and generous service space.

## Geometry limits

The source contains hidden historical features and overlapping construction solids. This import preserves them; it is not a clean parametric rebuild. STL shells must remain single slicer objects containing their source components. Native coordinates describe assembly alignment; individual STL print placements differ. Clearance guides do not fully describe actual solder, wires or tools.

The baseline manifest proves file identity only. Check actual slicing and physical fit before committing to a complete print.

## Palm lifting test

`print/tests/palm-lift/Palm-lift-test-left.stl` is an unchanged-geometry crop retaining the complete left palm surround, outer wall height and some adjoining shell, in the original print orientation. Approximately 131 x 137 x 50 mm. Exported component closure checks pass; slicer validation and physical test are pending. The crop changes thermal/mechanical behavior, so a flat coupon does not establish that the complete shell will stay flat. See the test README for baseline recording.

After slicer review, a palm-only variant was added: `print/tests/palm-lift/Palm-lift-test-left-trimmed.stl`, approximately 123 x 114 x 30 mm. The rear slope and switch remnants are removed; the original recess/floor and rounded outer edge remain. It has an artificial rear collar cut and is a further-reduced thermal test. Component checks pass; slicing and physical results are pending. The main case is unchanged.

## Applied: flush palm undersides, 25 October 2026

Both palm underside pockets are filled by 1 mm down to native Z=-2 (the existing bed-contact plane). The upper palm seating surfaces and bottom covers are unchanged. Named extrusion profiles and fill features are retained inside the native source; the base shell includes the fill as an overlapping construction solid, consistent with existing source construction. Production STL base components were locally united with the fill; all other source mesh chunks are byte-identical. Added material is approximately 6444.73 mm3 per side. Native checks found no removed material or bottom-cover interference. Mesh closure checks passed for the altered base chunks. Slicing, physical fit and lifting behavior remain untested.

Use `print/tests/palm-lift/Palm-lift-test-left-flat-bottom.stl` for the smaller palm test with the rear stock removed and underside recess filled. The older `-trimmed.stl` remains the recessed control. The larger test file now follows the filled production shell. The frozen r176 baseline manifest intentionally differs from the current model and shell STLs; use `scripts/check_current.py` for current hashes. The original GitHub release/Fiverr ZIP remains the earlier snapshot and has not been silently replaced.

## Palm wall slit experiment

`print/tests/palm-lift/Palm-lift-test-left-flat-bottom-two-slits.stl` is a separate flat-bottom test with two 1.2 mm vertical slots at the outer/front palm arc, stopping 1.2 mm above the bed. Each cut reaches slightly into the adjoining floor edge. First-layer contact area matches the version without slots. Component closure checks pass; slicing, strength and lifting results are pending. Production case geometry is unchanged by this experiment.

## Palm bottom chamfer experiment

`print/tests/palm-lift/Palm-lift-test-left-flat-bottom-chamfer-0p5.stl` adds a nominal 0.5 mm x 45-degree outer bottom bevel to the flat-bottom coupon without slits. Cuts are confined to the bottom 0.5 mm; the original control is retained. Component closure checks pass; slicing and lifting behavior are pending. This does not change the native case, production shell STLs or bottom plates. A shared assembled shell/plate bevel is not yet implemented.

## Full-footprint silhouette test

`print/tests/palm-lift/Case-half-silhouette-20mm.stl` fills the complete left shell outer XY outline and extrudes it 20 mm vertically, approximately 220.83 x 203.74 x 20 mm overall. Editable extrusion: `cad/tests/Case-half-silhouette.FCStd`. No holes, chamfer or slits. Native and mesh checks pass; slicer and physical results are pending. Material savings depend on slicer settings; this solid extrusion does not reproduce the original wall distribution. Main production files are unchanged.

## Original tray lift reproduced, 26 October 2026

The owner physically printed the original flat-bottom tray with a slicer negative-part crop and reported lifting. This is evidence that the underside recess is not necessary for the problem. Exact material/profile/crop parameters have not been supplied. `print/tests/original-tray/Original-tray-half-one-slit.stl` adds one 1.2 mm vertical slit at the outer/front palm arc, retaining a 1.2 mm bottom bridge and unchanged coordinates/first-layer contact. An unchanged original control is included. The existing slicer crop must be reused; its shape was not inferred from the screenshot. Mesh closure/connectivity checks pass; modified slicing and physical lifting results are pending. Main production geometry is unchanged.

## Original tray slit result and 0.3 mm follow-up

The owner reports the original-tray 1.2 mm slit appears to have prevented lifting in the tested crop. A separate `print/tests/original-tray/Original-tray-half-one-slit-0p3mm.stl` narrows that same slit to 0.3 mm, retaining the centerline, 1.2 mm base bridge, coordinates and bed-contact area. Exported gap and connected-mesh checks pass. Slicing, gap remaining open during printing, and physical lifting behavior for the narrow version are pending. No production geometry change.

## Applied: matching 0.5 mm palm-wall slits, 26 October 2026

At the owner's direction, one 0.5 mm vertical relief slit is applied to the outer/front arc of each palm wall in `cad/Keyboard.FCStd` and both production shell STLs. Corresponding positions are mirrored across the case centerline. Both slots stop 1.2 mm above the existing bed plane and extend slightly into the floor edge. The matching overlapping outer-case-to-palm surface is cut too, so it does not close the gap. The earlier 1.2 mm original-tray trial reportedly stopped lifting; the 0.3 mm follow-up and this 0.5 mm full-case application have no reported print results.

Native spatial differences found no added material and no removal outside the slot regions. Bottom-cover interference is zero; covers and fasteners are unchanged. Altered mesh components are closed after float32 export, all untouched chunks are byte-identical, and first-layer contact area is unchanged. These checks are not full-shell slicing or a guarantee of reduced lifting. The legacy native shell's mass properties are unstable under boolean operations; validation used spatial differences instead of a raw before/after volume subtraction. The native model retains named slot tools and pre-cut feature snapshots; it remains a compound construction model.

Earlier palm and silhouette test generators stay pinned to the pre-slit source at Git revision `e88dac3`, retrieved from history if the current shell differs, so old controls do not silently inherit production changes. The existing GitHub baseline release/Fiverr handoff remains the older snapshot; `dist/chortwyl-print-set.zip` is regenerated from the current production STLs.

## Newer MCU mount fit coupon, 26 October 2026

The owner clarified that the next test should use the newer mount rather than reinforce the original printed-case holder again. `print/tests/mcu-mount/` contains a current-case anchor/USB/rail crop (approximately 72 x 64.5 x 34 mm) and exact copies of the current cradle, USB clamp and PCB end keeper. The newer design uses removable screw-on keepers instead of the former capture hooks. No additional mount geometry change was made. `cad/tests/MCU-mount-fit-test.FCStd` provides a separate native assembly and hidden clearance guides. Native modeled interference and mesh closure checks pass; actual support removal, wired-board fit, screws, strength and slicing remain pending. The truncated coupon is easier to access than the complete enclosure and does not include the opposite half or cover. Main CAD/STLs are unchanged.
