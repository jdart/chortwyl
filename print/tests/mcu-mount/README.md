# Newer MCU mount: case-interface fit test

This tests the **current 10 mm outward-offset mount**, not a repair for the original printed case. The newer cradle removes the small rear hooks and USB-corner capture fingers; the PCB is retained by two removable screw-on keepers. No further mount redesign or reinforcement has been made for this test.

## Print these four files

1. `Right-case-MCU-coupon.stl` — approximately **72 x 64.5 x 34 mm**, including the actual case anchors, complete USB opening, nearby center rail and right seam locating geometry.
2. `SuperMini-Cradle.stl` — exact current production cradle.
3. `SuperMini-USBClamp.stl` — exact current production USB clamp.
4. `MCU-EndKeeper.stl` — exact current production PCB end keeper.

All are already positioned for printing; import the case coupon as **one object**, preserving its overlapping source components. The cradle is backing-face down; the keepers are flat screw-head-face down. The STLs are separate print placements, not an assembled layout. Inspect support generation and ensure supports can be removed without levering against small features. Use your intended production material/profile so this is a meaningful fit and handling test.

The case coupon is an exact crop of current mesh components, not the old r162 fixture reconstructed from history. Native crop: X=-7..66, Y=25..96, Z=-2..32 mm. The upper shell is truncated to save time; there is no new reinforcement or floor. Cropped edges and top are artificial test boundaries. This retains the mounting interface and nearby rail but cannot reproduce the complete enclosure, opposing half, bottom cover or every wiring obstruction.

## Hardware

Use **six M2 x 6 mm countersunk self-tapping screws**, with nominal 4 mm heads (length includes head):

- Two cradle-to-case screws.
- Two USB-clamp screws.
- Two end-keeper screws.

No heat-set inserts or nuts are required for these mount parts. Screw type/head fit and printed pilots still need checking. Do not force mismatched screws or overtighten the plastic posts.

## Fit-test sequence

1. Remove supports and inspect the cradle posts, mounting ears, pilots and keeper contact lands. Record any damage before assembly.
2. With the holder outside the case coupon and both keepers removed, lower the actual PCB into the backing seat. There is no snap-hook engagement step: do not bend small features to force it in.
3. Install the PCB end keeper and USB clamp against their seating stops. The USB pad bears on the connector shell; keepers should not press on solder or components. Confirm the PCB is retained without excessive force and can be removed after loosening the keepers.
4. Fit the wired assembly to the case coupon. With the external USB cable unplugged, start approximately 8 mm forward of the installed Y position, lift into place, then slide rearward onto the two anchor seats and fasten it. Check screwdriver access, the center rail and wire routing. The truncated coupon gives more access than the complete shell.
5. Check cable insertion/removal and confirm the board, connector and mount do not shift or flex excessively. Check the magnetic/USB cable hardware actually used, if applicable. Remove and refit the assembly to confirm serviceability.

Record whether any failure happens during support removal, PCB insertion, screw tightening, mounting to the case or cable handling. Identify the exact feature and show both halves of any break if possible. This will guide targeted reinforcement rather than adding bulk blindly.

## Native inspection and verification

`cad/tests/MCU-mount-fit-test.FCStd` holds the coupon, all three mount parts and hidden modeled PCB/USB/wire reference bodies in **native assembly coordinates**. Those reference bodies are not print parts. Their envelopes do not represent every actual solder joint or wire bundle.

Component closure was verified after STL float32 export. All three holder STLs are byte-identical to production. Native inspection found no overlap of holder parts with the coupon or the supplied modeled board/component/USB/wire guides. Slicer validation, actual screw retention, support removal, wired-board fit and physical strength remain **pending**. Full production geometry is unchanged.

Regenerate with `python3 scripts/make_mcu_mount_coupon.py` (numpy/manifold3d). Generate the native assembly with FreeCAD Python running `scripts/make_mcu_fit_assembly.py`. Source checksums deliberately prevent rebuilding against an unreviewed changed case.
