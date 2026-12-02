# MCU exterior screw test

Two parts test **both** rear MCU screws together, including the actual curved
case wall, different wall thicknesses, countersinks and blind holder holes.
These are exact crops of the accepted exterior-mount geometry, not generic
hole-size samples. The production right case and holder now use this design.

Open **MCUMountCoupons.3mf** in Orca, or import both STLs. The project retains the
existing Voron Trident 300 printer/material profile at 0.2 mm layers, with supports
disabled. Both parts are already placed on the bed in the intended orientations.
The holder's flat backing faces down; do not auto-orient it onto its screw face.
`PrintOrientation.png` shows the two print orientations. Slicing is not yet verified.

1. Print `01-Case-wall.stl` and `02-Holder-receiver.stl` as provided.
2. After printing, turn the holder coupon over into its assembled orientation.
   Its two pilot entries meet the two raised inside seats of the case coupon.
   The curved outside face and countersinks face away from the holder.
3. Use **two M2×8 countersunk screws**, entering from the curved outside face.
   Align both holes, start both screws, then hand-tighten until the heads seat.
4. Check that both heads recess and the joint clamps before either screw bottoms
   out. The holder's blind ends should remain intact. This tests your actual
   screw heads, screw length and printed tapping fit.

The nominal pilots are 1.7 mm, case clearance bores 2.2 mm, and screw spacing
18.7 mm. Modeled seated engagement is 5.59 / 4.47 mm, with 0.41 / 1.53 mm before
the blind-hole floors. No helical threads, size variants or scaling are modeled.
This small crop does not test full-case warping, MCU/USB fit or holder strength.

Native source/proof (relative to the repository root):
`cad/v4/build/mcu-external-coupons-r003-cold-01/`.
Recipe: `cad/v4/recipes/mcu-external-coupons-r003/recipe.json`.
The native assembly document also contains reference screws; print only the
two supplied STL parts or the prepared 3MF.

Packaging correction: globally unique mesh IDs prevent Orca from loading the
holder twice. Actual Orca import/save verified one wall (1464 triangles) and one
holder (712 triangles), with unchanged mesh coordinates. Slicing remains unverified.
