# Current case fitment coupons

For the accepted rear-entry MCU screws, use the separate
[two-piece wall/holder test](mcu-exterior/README.md), with two M2x8 countersunk
screws. Its [3MF](mcu-exterior/MCUMountCoupons.3mf) is oriented, with supports off.
The production right case and holder now use this geometry.

The general kit below has refreshed cover mates **10 and 12** cropped from the
current exterior-only 40-degree, 2 mm deep chamfered cover. The other eleven meshes are unchanged. For a quick
rim test, [CoverChamferCoupon.3mf](cover-chamfer/CoverChamferCoupon.3mf) contains
just piece 10, placed on the bed with supports off; print one or the other.
The [earlier peaked dovetail test](pointed-dovetail-r001/README.md) passed owner
print/fit testing. Full-cover fit, strength and new slicing remain unverified.

![Numbered plate layout](PlateLayout.png)

Open `FitmentCoupons.3mf` as a project in OrcaSlicer. The kit contains 13
separate numbered objects on one 300 mm bed, using the retained owner
Ellis/Voron 0.4 mm / PLA process. You can disable objects to print one test
at a time. Individual numbered STLs are in `stl/`.

Use 100% scale and the filament/process intended for the full case. Keep the
case samples in the supplied orientations: they retain the full case's world-Z
direction. The two panel samples are turned top-face down for flat printing,
with their original locating pegs pointing upward. No part is dimensionally
resized. Remove support and brim before judging the fit; avoid sanding or
drilling the fitting surfaces on the first test, so the result is informative.

| Pieces | What to test | What a useful pass looks like |
| --- | --- | --- |
| 01 + 02 | Front center-panel mount, locating peg, M2 screw and driver access | Peg seats fully; plate meets the mount; screw enters the actual 1.7 mm panel pilot and clamps against the case bearing web without splitting it. |
| 03 + 04 | Rear panel mount and repaired roof/plate edge | Same mounting fit, plus no roof interference preventing the plate from seating. |
| 05 + 06 | Front left/right integral dovetail and retaining clamp | Assemble vertically; joint seats without forcing; retaining screw clamps the bearing lands. |
| 07 + 08 | Rear left/right integral dovetail and retaining clamp | Same check at the rear geometry; screw and driver remain accessible. |
| 09 + 10 | Bottom-cover screw seat and blind pilot | Cover seats flat; intended M3 x 8 countersunk tapping screw seats without bottoming out or splitting the pilot. |
| 11 + 12 | Actual outer-cover locating tab and matching slot | Tab enters fully without forcing; cover reaches its seating surface without rocking. |
| 13 | Actual C4 middle switch opening and sloped frame | Use your intended switch: it seats fully, retains on its clips and can be removed normally. |

The seam-clamp reference hardware is M3 x 10 with a 5 mm OD x 4 mm heat-set
insert in the left piece. Install the insert before judging the clamp fit.
Panel coupons retain 4.5 mm panel pegs, 5.1 mm case locating recesses, 2.2 mm
case screw passages and the actual panel pilots. Use the intended M2 mounting
hardware; do not assume all M2 head styles have the same driver clearance.
Cover coupons retain 3.3 mm cover clearances and 2.5 mm blind case pilots.

Suggested order: panel pairs 01-04 first (new mounts and roof connection),
switch sample 13, cover pairs 09-12, then seam pairs 05-08. Report the piece
numbers, hardware used, and whether the fit is loose, snug, or cannot seat.
Any fit correction should be made in a new source parameter revision.

The 3MF has no support blockers. Downward faces on the two panel-mount case
coupons are support-enforced; their mounts and bores are not blocked. Other
surfaces use the retained automatic-support settings. Inspect the sliced
preview for support/brim inside fit surfaces before printing. Slicer opening
and generated toolpaths have not been verified here.

The current native kit is
`cad/v4/build/cover-chamfer-kit-r003-cold-01/coupons/FitmentCoupons.FCStd`,
relative to repository root. It retains original assembly poses for inspection;
the 3MF contains the bed layout. Native outputs reopen as valid single solids.
The refreshed and retained STLs have their topology/intersection/section checks;
the current 3MF mesh/coordinate roundtrip passes. Slicing remains unverified.

Current recipe: `cad/v4/recipes/cover-chamfer-kit-r003/recipe.json`.
Current release mapping: `cad/v4/releases/cover-chamfer-r003/manifest.json`.
Use the standard V4 runner with this recipe and a fresh run ID to rebuild it.
Its declared inputs retain the accepted native crops and meshes; this is not
primitive reconstruction of every crop or the keyboard.

These coupons do not establish whole-case warping, global panel/cover spacing,
strength, full keycap travel or electronics fit. MCU screw fit has its separate
test above; battery fit is outside the core kit.
