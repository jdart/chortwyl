# 40-degree bottom-cover chamfer coupon

Open **CoverChamferCoupon.3mf** in Orca, or import **CoverChamferCoupon.stl**.
The project retains the owner Voron Trident 300 / 0.4 mm profile at 0.2 mm layers,
with supports disabled. It is centered and placed on the bed at 100% scale.
Keep the supplied orientation: it matches the full cover's original Z print
direction, with the outside/grid face toward the bed and case-seating face up.

This is an exact approximately 18 x 17 x 2.5 mm crop of the current right cover,
including the actual curved 40-degree rim bevel (2 mm deep, 2.38 mm inset),
0.5 mm straight upper rim
and one countersunk screw seat. It is also core kit piece 10; there is no need
to print both. Core kit piece 09 provides the matching case-side screw sample.

The bevel follows only the exposed keyboard perimeter; panel-to-panel joins
remain square and full thickness.

Check the chamfer's surface, first-layer contact and the remaining thin rim.
For the optional screw fit test, use the intended M3x8 countersunk cover screw
with piece 09. This small coupon does not establish full-cover flatness,
stiffness, global fit or screw strength. Physical fit and slicing are unverified.

Native source and checks, relative to repository root:
`cad/v4/build/cover-chamfer-kit-r003-cold-01/coupons/rim-coupon/`.
Recipe: `cad/v4/recipes/cover-chamfer-kit-r003/recipe.json`.
