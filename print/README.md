# Current print files

All three bottom covers have a **40-degree, 2 mm deep chamfer on the exposed
outer rim only**. The panel-to-panel joins are square and retain their full
2.5 mm thickness. The outer rim has a 0.5 mm straight upper edge and about
2.38 mm inset. Case seats, screw seats and tabs are preserved.
Try the [small rim coupon](fitment/cover-chamfer/CoverChamferCoupon.3mf) first;
its 3MF is bed-ready with supports off.

The right case and MCU holder use **two M2x8 countersunk screws from outside
the rear case**, threading into the holder's blind pilots. The left battery
case retains its previous geometry. Reviewed roofs/chamfers, PCB reliefs,
4 mm walls and 45-degree rear dovetail supports are retained.

| Folder | Contents | Open first |
| --- | --- | --- |
| [cases/](cases/) | Current case 3MFs and matching STLs | [RightCase.3mf](cases/RightCase.3mf), [LeftCase.3mf](cases/LeftCase.3mf) |
| [parts/](parts/) | Three bottom covers, center panel, battery carrier, MCU holder and cap | [Updated MCU holder](parts/InternalMCUHolder.stl) or the other required STL |
| [fitment/](fitment/) | Core interface coupons and test instructions | [FitmentCoupons.3mf](fitment/FitmentCoupons.3mf) |
| [Cover chamfer test](fitment/cover-chamfer/) | Small curved-rim/screw-seat coupon | [CoverChamferCoupon.3mf](fitment/cover-chamfer/CoverChamferCoupon.3mf) |
| [MCU screw test](fitment/mcu-exterior/) | Matching wall and holder coupons | [MCUMountCoupons.3mf](fitment/mcu-exterior/MCUMountCoupons.3mf) |

The MCU holder STL retains its assembly pose. Rotate it 180 degrees about X
and place its flat backing down when slicing. Its original cap is unchanged.
The two MCU test coupons are already oriented on the bed, with supports off.

Case 3MFs retain the owner printer/material/support settings. Panel mounts and
their bores have no support blockers; their undersides remain eligible/enforced
for support. The core coupon project contains 13 distinct meshes with corrected
object IDs. Other accessories are supplied as STLs.

Both case STLs and the new holder passed native reopen, watertightness, exact
self-intersection and section checks. Physical screw fit and new slicing remain
unverified; the owner requested integration assuming the MCU coupons will fit.

Current source/release mapping, relative to the repository root:
`cad/v4/releases/cover-chamfer-r003/manifest.json`. Base case release:
`cad/v4/releases/mcu-external-r003/manifest.json`. Native CAD, immutable recipes
and prior outputs remain outside `print/`. See [the testing guide](fitment/README.md).
