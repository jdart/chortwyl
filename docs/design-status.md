# Design status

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
