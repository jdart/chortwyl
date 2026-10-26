# Version-control workflow

## Sources and outputs

Edit `cad/Keyboard.FCStd`, not a dated checkpoint or an STL. The reference file is for clearance inspection. Update requirements in Word and synchronize `Requirements.txt` when scope changes. Photos belong in `docs/photos/`; avoid duplicate copies of the same evidence.

The requirements brief describes the downloadable handoff bundle's numbered folders. In this repository the equivalent files live under `cad/`, `print/stl/` and `docs/`; the release bundle retains the brief's folder names.

Current STLs are tracked for convenient access. After a geometry change, export the affected parts and commit them with the CAD change once checked. STEP and large handoff/ZIP snapshots belong in GitHub Releases, not every commit. Preserve native assembly coordinates for STEP and document each STL's print orientation.

The initial baseline was copied exactly from the former `exports/keyboard-current` production set. Legacy keyboard scripts, references, layout source/configuration and handoff notes are now grouped in ignored `local-archive/legacy-workspace/`. Unrelated modeling projects are in sibling `../modeling/`; the separate firmware checkout is at `../chortwyl-zmk-config/`. On 25 October 2026, obsolete keyboard geometry, slicer projects and large mesh data files were removed at the owner's request to recover disk space. Two verified recovery bundles remain in ignored `local-archive/`: `Keyboard-before-MCU-relocation-r172.zip` and `Original-printed-case-MCU-repair.zip`. The former is the complete matched pre-relocation case; its keypad predates the current 20 mm insert. These are fallbacks, not the current production source. The removal log is retained beside them. The root ignore rules are an explicit allowlist; deliberately add a new top-level directory before expecting Git to track it.

## Each accepted change

1. Create a branch for a coherent change, such as `thumb-wall-blend`.
2. Edit native geometry; preserve required interfaces and modeled clearances.
3. Check affected manufactured solids, fit, assembly/removal paths and mirrored counterparts.
4. Export affected STLs and inspect critical layers and support access in the slicer. Record what was actually tested in `design-status.md`.
5. Commit the model, affected print files and explanatory documentation together. A Git commit replaces incrementing checkpoint filenames.
6. Tag milestones and publish requested individual STEP/STL/native deliverables. Create ZIP bundles only when explicitly requested. Never replace an old release's files silently.

Keep trials in an ignored local directory or a disposable branch. Merge useful results; abandoned trials need not enter the main branch. Native FreeCAD files are binary: compare screenshots/measurements and document changes because ordinary text diffs cannot explain shape changes. No LFS is configured for this small initial baseline; reassess storage as binary history grows.

## Checks and packaging

`python3 scripts/check_current.py` checks the accepted files against `cad/current-manifest.json`; update that manifest deliberately with accepted CAD/STL changes.

`python3 scripts/check_baseline.py` verifies the frozen r176 import hashes. After intentional changes it will report differences; do not overwrite baseline hashes to make a changed model appear unchanged.

Only on an explicit ZIP request, `python3 scripts/package_print_set.py` packages the current nine STLs with checksums into ignored `dist/`. It does not regenerate meshes or validate CAD. The historical export scripts depend on intermediate geometry and local paths; they have not been presented as a portable build system. Future export automation must explicitly select production objects and preserve print transforms.

## Firmware

Develop firmware in the separate sibling checkout `../chortwyl-zmk-config/`, backed by https://github.com/jdart/chortwyl-zmk-config. Record a specific firmware commit in build notes when needed; do not vendor its build caches into this hardware repository.
