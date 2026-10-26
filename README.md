# Chortwyl keyboard hardware

A custom unibody keyboard enclosure, maintained in FreeCAD. This repository starts from the current **r176 geometry** on 25 October 2026. Legacy scripts, references and notes are grouped under ignored `local-archive/legacy-workspace/`; obsolete geometry snapshots were removed during disk cleanup.

## Controlled shell rebuild

For a fresh session continuing the organic shell redesign, read [the rebuild handoff](docs/rebuild-handoff.md). Start with a separate thumb–palm–outer-wall regional prototype; preserve the current case as the baseline. Provide individual files; do not create ZIP archives unless requested.

## Start here

| Path | Purpose |
| --- | --- |
| `cad/Keyboard.FCStd` | Authoritative editable assembly; useful source history remains inside the file |
| `cad/reference/` | Modeled clearance guides, **not manufacturing parts** |
| `print/stl/` | Nine current printable parts, separately placed for printing, in millimeters |
| `print/tests/` | Separate test pieces, including the left palm bed-lift test |
| `docs/requirements/` | CAD designer brief in Word and plain text |
| `docs/photos/` | Nine reference photographs and their index |
| `docs/design-status.md` | Baseline, pending changes and validation limits |
| `docs/assembly.md` | Hardware and print notes |
| `docs/workflow.md` | How to edit, validate, commit and publish |
| `baseline-manifest.json` | Checksums identifying the imported CAD/STL baseline |

Both palm undersides are flush with the bed-contact plane, and both palm walls have a 0.5 mm relief slit with a 1.2 mm bottom bridge. **Other requested improvements in the brief are not yet modeled**, including the keywell chamfer and slight forward center-keypad slope. The current center panel is horizontal.

Firmware is checked out separately at sibling `../chortwyl-zmk-config/` and has its own repository: [chortwyl-zmk-config](https://github.com/jdart/chortwyl-zmk-config). It is not duplicated here.

## Downloads

Use GitHub Releases for the STEP exchange files and complete CAD-designer handoff bundle. Use the native FreeCAD model for continued editing; STL is manufacturing output. Released snapshots remain fixed as development continues.

## Quick checks

```sh
python3 scripts/check_current.py
```

This checks current CAD/STL hashes, not CAD validity. The frozen r176 import hashes remain in `baseline-manifest.json`. This check does not require FreeCAD. Packaging scripts are available for explicit archive requests but should not be run by default. See `docs/workflow.md` for geometry checks.

No license is granted by this initial private import. Review third-party design provenance before publishing or selecting a license.

## Local folders outside version control

- `dist/`: generated print/STEP bundles and the current Fiverr handoff ZIP.
- `local-archive/`: two MCU recovery ZIPs, cleanup logs and `legacy-workspace/` for old references, layouts and experimental scripts.
- The sibling `../modeling/` folder contains unrelated modeling projects.

There are no active `exports/`, `reference/`, `src/`, `config/`, `tools/`, `handoff/` or `firmware/` folders at this repository root. Their former contents were either archived or moved to the separate firmware checkout.
