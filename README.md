# Chortwyl keyboard hardware

A custom keyboard enclosure maintained in FreeCAD.

## Current V4 case and print set

- [Print files](print/README.md) has the paired cases, covers, center panel, electronics holders and fitment coupons.
- [V4 source and rebuild guide](docs/v4-handoff.md) links to the native case and cover files and the retained recipe inputs.
- [Design status](docs/design-status.md) records the geometry checks and outstanding print and fit checks.

### V4 hardware bill of materials

Quantities are for one keyboard.

| Qty. | Part | Where it goes |
| ---: | --- | --- |
| 1 | SuperMini MCU board | The right-case holder is designed for this board. [MCU mount fit test](print/fitment/mcu-exterior/README.md) |
| 12 | M3 × 8 mm countersunk self-tapping screws | Four per bottom cover, including the center cover. [Cover fit test](print/fitment/cover-chamfer/README.md) |
| 2 | M3 machine screws, 10 mm or slightly longer | One at the front seam and one at the rear seam. Optional for a dry fit. [Seam fit tests](print/fitment/README.md) |
| 2 | Voron-style M3 brass heat-set inserts, 5 mm outer diameter × 4 mm long | One in the left case half at each seam. Optional for a dry fit. [Voron insert dimensions](https://www.vorondesign.com/voron_downdraft) |
| 2 | M2 × 8 mm countersunk screws | Secure the MCU holder through the rear wall from outside the right case. [MCU mount fit test](print/fitment/mcu-exterior/README.md) |
| 4 | M2 × 6 mm countersunk self-tapping screws | Center panel. The length and head style come from the [earlier assembly guide](docs/assembly.md). The [V4 fitment guide](print/fitment/README.md) specifies M2. |
| 2 | M2 × 6 mm countersunk self-tapping screws | Battery carrier. Size and quantity come from the [earlier assembly guide](docs/assembly.md). |

For the self-tapping screws, see this [countersunk screw assortment on Amazon Canada](https://www.amazon.ca/dp/B09CT54JJZ). The seam machine screws and heat-set inserts are separate items.

## Original r176 baseline

The original private import records the r176 geometry from 25 October 2026. Its native assembly and matching exports remain available for reference and for the original baseline checks.

## Controlled shell rebuild

For a fresh session continuing the organic shell redesign, read [the rebuild handoff](docs/rebuild-handoff.md). Start with a separate thumb–palm–outer-wall regional prototype; preserve the current case as the baseline. Provide individual files; do not create ZIP archives unless requested.

## r176 files

| Path | Purpose |
| --- | --- |
| `cad/Keyboard.FCStd` | Authoritative editable assembly; useful source history remains inside the file |
| `cad/reference/` | Modeled clearance guides, **not manufacturing parts** |
| `print/stl/` | Nine r176 printable parts, separately placed for printing, in millimeters |
| `print/tests/` | Separate test pieces, including the left palm bed-lift test |
| `docs/requirements/` | CAD designer brief in Word and plain text |
| `docs/design-status.md` | Baseline, pending changes and validation limits |
| `docs/assembly.md` | Hardware and print notes |
| `docs/workflow.md` | How to edit, validate, commit and publish |
| `baseline-manifest.json` | Checksums identifying the imported CAD/STL baseline |

Both palm undersides are flush with the bed-contact plane, and both palm walls have a 0.5 mm relief slit with a 1.2 mm bottom bridge. **Other requested improvements in the brief are not yet modeled**, including the keywell chamfer and slight forward center-keypad slope. The current center panel is horizontal.

Firmware is checked out separately at sibling `../chortwyl-zmk-config/` and has its own repository: [chortwyl-zmk-config](https://github.com/jdart/chortwyl-zmk-config). It is not duplicated here.

## Downloads

Use GitHub Releases for the STEP exchange files and complete CAD-designer handoff bundle. Use the native FreeCAD model for continued editing; STL is manufacturing output. Released snapshots remain fixed as development continues.

## r176 identity check

```sh
python3 scripts/check_current.py
```

This checks current CAD/STL hashes, not CAD validity. The frozen r176 import hashes remain in `baseline-manifest.json`. This check does not require FreeCAD. Packaging scripts are available for explicit archive requests but should not be run by default. See `docs/workflow.md` for geometry checks.

No license is granted by this initial private import. Review third-party design provenance before publishing or selecting a license.

## Local folders outside version control

- `dist/`: generated print and STEP bundles.
- `local-archive/`: two MCU recovery ZIPs, cleanup logs and `legacy-workspace/` for old references, layouts and experimental scripts.
- The sibling `../modeling/` folder contains unrelated modeling projects.

There are no active `exports/`, `reference/`, `src/`, `config/`, `tools/`, `handoff/` or `firmware/` folders at this repository root. Their former contents were either archived or moved to the separate firmware checkout.
