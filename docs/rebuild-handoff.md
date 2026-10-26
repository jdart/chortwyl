# Fresh-session handoff: controlled shell rebuild

Prepared 26 October 2026. This is an internal working handoff for continuing the Chortwyl keyboard enclosure, not a request to send files to a contractor.

## Start here

The owner likes the keyboard's general shape and layout but wants smoother, more organic integration of the keywells, thumb surrounds, palm surrounds and outer case. Local patching has produced awkward ridges, converging wedges, thin joins and a complicated surface network. Several Fiverr designers were contacted, but no agreement has been reached.

The agreed next direction is a **controlled rebuild of the surrounding shell**, preserving established functional geometry. Do not restart the entire keyboard layout or immediately replace the complete enclosure. First demonstrate the approach on **one thumb–palm–outer-wall junction**, then assess whether to extend it around the shell.

Read, in order:

1. `AGENTS.md` and `README.md`.
2. This handoff and `docs/design-status.md` (later entries supersede earlier historical descriptions).
3. `docs/requirements/Requirements.txt` and `docs/photos/Photo_index.txt`.
4. The actual current native model, `cad/Keyboard.FCStd`.

A suitable opening instruction for the new session is:

> Read AGENTS.md, README.md, docs/rebuild-handoff.md and docs/design-status.md. Begin the controlled rebuild described in the handoff. Inspect the current native model and make a separate, editable prototype of one left thumb–palm–outer-wall junction, preserving the fixed functional geometry and the current production case. Show the proposed surface approach and validate clearances and thickness before extending the rebuild. Provide individual files; do not create ZIPs.

## Repository and authoritative files

The local repository is the existing `chortwyl` workspace, backed by the private repository https://github.com/jdart/chortwyl. Do not create another repository. At preparation, HEAD is `125f421`; the current geometry was last changed in `3864f69`, and `125f421` adds the MCU fit-test set. Later commits may contain this handoff or subsequent work: inspect Git status/log before editing.

| Path | Role |
| --- | --- |
| `cad/Keyboard.FCStd` | Current editing master; complete assembly coordinates and hidden source history |
| `cad/current-manifest.json` | Current native/reference/production STL hashes |
| `baseline-manifest.json` | Frozen original r176 import; intentionally differs from current geometry |
| `cad/reference/Clearance-reference-bodies-NOT-PRINT.FCStd` | Separate modeled clearance guides; not manufacturing parts |
| `print/stl/case/` | Left/right shells, bottom covers and center keypad insert |
| `print/stl/holders/` | MCU cradle, USB clamp, end keeper and battery carrier |
| `print/tests/` and `cad/tests/` | Separate experiments and fit-test assemblies |
| `docs/requirements/` | Original CAD designer brief, Word and plain text |
| `docs/photos/` | Nine original prototype photographs and caption index |
| `cad/changes/` | Definitions/audits for accepted local geometry changes |
| `scripts/` | Current portable checks, local modifications and test generators |
| `local-archive/` | Ignored local fallbacks and legacy workspace; not a build dependency to assume exists on a fresh clone |
| `dist/` | Ignored generated artifacts; old ZIPs may still exist but do not generate new ones without request |

The original GitHub release `baseline-r176` and the Fiverr handoff prepared on 24 October are **older snapshots**. They do not include the later flush palm undersides or production 0.5 mm palm slits. Do not take their full-history model or STEP files as the current master.

Firmware is an independent repository, https://github.com/jdart/chortwyl-zmk-config, in sibling `../chortwyl-zmk-config/`. Unrelated modeling projects are in sibling `../modeling/`. Do not modify either as a side effect of this rebuild.

## Current production design

The current model is r176 plus these accepted changes:

- MCU assembly shifted **10 mm outward into the right half**, with matching anchors and USB opening.
- Center keypad pitch **20 mm in both directions**, physically confirmed by the owner.
- Tested seam arrangement with recessed, through-hole M3 insert seats.
- Existing accepted thumb connection repairs, mirrored where appropriate.
- Both palm undersides filled by **1 mm**, flush with the surrounding native bed-contact plane at **Z=-2 mm**. Upper palm seating and bottom covers were preserved.
- One **0.5 mm vertical relief slit** at the outer/front arc of each palm wall, mirrored across the centerline, stopping **1.2 mm above the bed plane**. Each cut extends slightly into the adjoining floor edge and also cuts the overlapping outer-case-to-palm surface, so that surface cannot close the slot.

Keep the flush underside and intentional slits in the baseline. They are intentional geometry, not accidental holes to repair. Their success in the full current case is not physically established.

The center keypad is currently **horizontal**, not tilted forward. The keywell perimeter chamfer is also not yet implemented. The owner's requests for those remain future work, described below.

## Fixed functional geometry

Preserve these during the first rebuild prototype:

- Main keywell positions, angles, switch mounting openings, retention details and plate thickness where functionally relevant.
- Thumb-switch positions and angles, switch mounting and full keycap travel.
- Palm-rest positions, opening and seating surfaces, including the actual removable palm insert fit.
- Center keypad's current location, 20 mm pitch and removable mounting interface. A future forward tilt is an explicit exception to keeping its current angle, not permission to move the main keywells.
- Bottom-cover seating/locating features, mounting bosses and screw access.
- Case split, mating clearances, seam fastener axes and locating features unless a coordinated change is reviewed.
- Current MCU anchor/USB interface, holder placement and battery interface. The newer MCU assembly still needs its physical coupon test; preserve it while rebuilding unrelated surfaces.
- PCB, keycap, connector and cable envelopes, plus generous room for actual wires, solder, hands, tools and removal paths.

The owner is open to design suggestions, provided keywell/thumb-key/palm positions stay fixed and there is generous interior working space. Changes that go beyond the agreed surface rebuild should be presented for review.

**Do not smooth the shell by moving switches or by filling the usable electronics cavity.** Previously, adding material on the switch/keycap side caused interference. Structural stock belongs outside the reserved working surfaces, cut back to those surfaces where appropriate.

## What the rebuilt shell should improve

Use fewer, deliberately connected surfaces to establish broad shape before small fillets. Aim for cohesive transitions rather than a chain of individually softened patches. Tangent continuity is a useful target where it helps; do not impose higher continuity at the expense of thickness, clearance or printability. Intentional crisp boundaries may remain.

Specific owner requests:

- Blend palm-surround fillets into neighboring flatter areas without abrupt ridges or kinks.
- Remove stray fins, bumps and unintended protrusions.
- Replace pinched valleys and wedges where thumb surround, center-keypad slope, palm rim and outer wall converge.
- Make thumb-surround walls, particularly behind the thumb keys, **less vertical by sloping away from the keycaps**. Preserve switch positions and check full keycap travel and PCB/solder clearance.
- Add a chamfer around the main keywell perimeter, especially the tall, square transition below the bottom row. Width is not specified; propose it for review. This is a different feature from the palm coupon's bottom-edge bevel.
- Eventually give the center 3x3 panel a **slight forward slope**, front edge lower toward the user. Exact angle is not chosen. Keep 20 mm pitch and coordinate changes to supports, removable mounting and adjoining surfaces.
- Close genuine unintended voids and give wall intersections real printable thickness. Do not mistake cosmetic edge suppression for a structural join.
- Simplify underside pockets/overhangs that trap supports against permanent geometry. Preserve soldering access, wire bends, PCB removal and tool clearance. Avoid supports trapped between permanent walls.
- Deliver an editable FreeCAD construction with meaningful names and useful sketches/features for reworked geometry, not merely imported STEP bodies saved as FCStd.

No numerical wall-thickness target or final surface radii have been agreed for the rebuild. Measure the baseline and propose targets based on the local function and intended print setup; do not silently thin critical roots to achieve a fair surface.

## Photo guide

These are photographs of an **earlier physical prototype**. They identify the owner's aesthetic and printability concerns; they do not prove every pictured hole still exists in today's CAD. The original images are unmarked. Captions in `docs/photos/Photo_index.txt` record the explanations given with the owner's marked-up chat images.

| Reference | What to inspect |
| --- | --- |
| P01 | Short underside wall not joining the roof; wall/cover-lip overhang; palm underside (the recess has since been filled in current CAD) |
| P02 | Broad internal overhang and two unintended fins near thumb PCB space |
| P03 | Palm rim fillet-to-flat transition |
| P04 | Unwanted bump and clunky thumb/keypad/outer-shell convergence |
| P05 | Abrupt rear thumb-wall wedge into adjacent keywell |
| P06 | Literal palm-rim hole and awkward neighboring blend; inspect current geometry before claiming it remains |
| P07 | Thumb/palm/outer-wall valley; locally lowering the outer wall was an option to explore |
| P08 | Another view of P06, not a separate defect |
| P09 | Rear thumb-wall slope and clearance; owner accepted the later thumb coupon's slicer preview, so do not reopen a presumed unfixed thumb-void repair solely from this old image |

Start with P04/P05/P07 for the first region. Read P01/P02 to avoid making the underside worse while improving the visible skin.

## First rebuild task and review gates

1. **Freeze the baseline.** Check Git status and run `python3 scripts/check_current.py`. Record the starting commit. Work on a branch, keeping production `cad/Keyboard.FCStd` and `print/stl/` unchanged during the prototype.
2. **Inspect and extract.** Map the current solids/surfaces around the left thumb–palm–outer-wall junction. Separate fixed interface/reference geometry from replaceable skin. Record attachment boundaries, minimum thickness, cap travel and interior service space. Do not infer production parts from visibility alone: the document includes hidden history and guides.
3. **Make a separate prototype**, for example `cad/rebuild/ThumbPalmPrototype.FCStd` (a proposed new file, not one that already exists). Preserve the original assembly coordinate system. Bring in fixed references explicitly and organize them separately from printable geometry.
4. **Establish broad surfaces first.** Use a small, understandable network of profiles/rails or other suitable FreeCAD features. Avoid reproducing every legacy seam. Choose useful boundary continuity, then build the thickness and structural roots deliberately. Native thickness/offset tools may fail on concave geometry; choose a controlled alternative instead of accepting self-intersections or microscopic slivers.
5. **Make it reviewable.** Show before/after from the same views, including underside and section views. Explain feature editing and any remaining opaque imported references. Make the new shape visibly cohesive without moving fixed interfaces.
6. **Validate locally.** Check closed printable geometry, absence of self-intersections, material continuity, local thickness, switch/keycap travel and PCB/wire/connector clearances. Use sections at the junctions. Check how supports would be generated and removed.
7. **Export a targeted coupon only when useful.** Keep a meaningful amount of neighboring structure, preserve orientation, and label artificial cut boundaries. Inspect actual OrcaSlicer or comparable toolpaths before saying slicing passed. Do not equate a closed mesh or screenshot with printability.
8. **Review this region before expanding.** The owner authorized trying this controlled rebuild; proceed with a concrete local prototype rather than another speculative full-shell overhaul. Present tradeoffs affecting the fixed constraints. Once the approach is accepted, extend the shell and mirror geometric improvements while preserving right-side electronics asymmetry.
9. **Promote only an accepted result.** Update the native master, matching production exports, `cad/current-manifest.json` and `docs/design-status.md` together. Keep old Git commits recoverable. Do not silently replace release assets or reuse an old STL filename with an unexplained geometry change.

The first deliverable is an editable regional prototype and a clear comparison/validation record, **not a claim that the complete keyboard is rebuilt**.

## Physical evidence and open tests

| Item | Status at this handoff |
| --- | --- |
| 20 mm center keypad pitch | Owner physically confirmed fit |
| Revised seam coupon | Owner reported good fit; whole current case fit is not thereby established |
| Thumb junction coupon | Slicer preview accepted; no physical success claim recorded |
| Original flat-bottom tray, shortened with a slicer negative part | Owner physically printed it and reported lifting |
| Same original tray with one 1.2 mm slit and 1.2 mm bottom bridge | Owner reports the slit appears to have stopped the observed lifting |
| Original tray with 0.3 mm slit | Geometry supplied; no print result recorded |
| Full current case with 0.5 mm slits | Applied by explicit owner instruction; slicing/physical lifting result pending |
| Flat palm underside fill | Applied to both full shells; no isolated physical benefit established |
| 0.5 mm x 45-degree bottom-bevel coupon | Supplied, no physical result recorded; not applied to the full case |
| Full-footprint silhouette extrusion | Supplied; owner sliced with Support Cubic; no physical result recorded |
| Newer offset MCU assembly/coupon | Supplied and modeled clearances checked; actual wired-board fit/retention/strength pending |

The original flat-bottom tray also lifting weakens the idea that the recessed underside caused the problem by itself. Wall contraction and adhesion/cooling remain plausible contributors. The successful slit is encouraging evidence from one setup, not a universal cure. Actual printer/material/profile and negative-crop parameters were not supplied in sufficient detail to reproduce the tests independently.

The owner wants to save time and plastic. Use focused tests and stop failed prints once the relevant result is clear. Scaling geometry, reducing walls or cropping changes the mechanical/thermal behavior. A small coupon that stays flat does not validate the complete shell. Keep variables consistent for comparisons.

Do not claim the video or Markforged proves a bottom bevel prevents warping. The discussion distinguished rounding corners in the XY footprint from beveling the bed perimeter. Markforged's cited guide associates vertical-corner fillets with reduced warping, and bed-edge chamfers with removal/first-layer edge bulging. The 0.5 mm bottom bevel is our experiment. No shared full-case/bottom-cover bevel has been implemented.

## MCU mount context

Do not spend this shell-rebuild session reinforcing the old original-case hooks again unless the owner asks. The owner explicitly chose to test the newer mount next.

Current native parts: `MCUCradle`, `SuperMiniUSBClamp`, `MCUEndKeeper`. The newer design removes the small capture hooks/USB-corner fingers and uses two removable screw-on keepers. Fit the PCB with both keepers removed; do not force a snap engagement. Current files and detailed steps are in `print/tests/mcu-mount/README.md`; separate native fit assembly: `cad/tests/MCU-mount-fit-test.FCStd`.

The case coupon is about 72 x 64.5 x 34 mm. It includes the current anchors, USB opening and nearby rail but truncates the upper case and excludes the opposite half and cover. It is easier to access than the complete enclosure. The three holder test STLs are exact production copies, not another reinforcement iteration.

Useful native coordinates, in millimeters:

- MCU PCB envelope: X26.19..44.11, Y36.9..70.05, Z16.76..18.5.
- MCU USB center: X35.15, reflecting the 10 mm outward shift.
- Case mounting screw axes: X21.1 and 49.2, Y73.5.
- USB clamp screw axes: X16.1 and 54.2, Y64.
- End keeper screw axes: X16.1 and 54.2, Y34.9.
- Cradle bounds: X13.1..57.2, Y33.2..77, Z10..24.5.
- Nearest right center rail ends around X10.1; modeled nominal outboard-holder clearance is about 3 mm.

Modeled board/component/USB/wire-guide overlaps with the current coupon and holders were zero. These guides omit some actual solder and wire behavior. Original fixed-capture parts broke during support removal and handling; do not treat stronger nominal dimensions as physical proof. Test the wired board and actual screws/cable before redesigning around assumptions.

## Hardware interfaces

| Assembly | Current hardware |
| --- | --- |
| Each bottom cover | Six M3 x 8 countersunk self-tapping screws |
| Center keypad | Four M2 x 6 countersunk self-tapping screws |
| Battery carrier | Two M2 x 6 countersunk self-tapping screws |
| New MCU assembly | Six M2 x 6 countersunk self-tapping screws: two case, two USB clamp, two end keeper |
| Case seam | Two M3 x 10 machine screws into LEFT M3 heat-set inserts, 5 mm OD x 4 mm long |

The seam insert seats are recessed 0.5 mm below the mating face with 3.4 mm screw-tip through passages. Locators are integral to the right shell. Earlier inserts interfered with locating tabs; this drove the tested revised seam arrangement. Do not casually return them to the old relationship.

## Geometry and tooling cautions

- Units are millimeters. Native coordinates define assembly alignment. Individual production STLs have different print-placement translations/orientations; do not assemble them by their raw STL coordinates.
- The current source is **not a clean parametric tree**. It contains hidden history, overlapping construction solids and many separately repaired surface/solid features. Some named features are static shape snapshots, not live dependencies. Inspect actual properties before expecting parameter changes to propagate.
- Helpful source names include `BaseShellLeft/Right`, `Left/RightKeywellFilled`, `Left/RightThumbPlate`, `OuterCaseToPalmSurfaceThickened` and its right counterpart, `ThumbToPalmSurfaceThickened`, `Outside*168` and `ThumbWebRoot169`. Guides such as `LeftPalmRestReference` and `MCUBoardEnvelope` are not print parts.
- Production feature selections and STL component boundaries are recorded in `cad/changes/palm-wall-slits-definition.json` and `cad/changes/palm-wall-slits-mesh-audit.json`. Treat them as an existing-baseline map, not a prescription for the rebuilt feature tree.
- Native global booleans have been unreliable on the legacy assembly. A seemingly valid operation can change reported volume unexpectedly. Recent local cuts were checked with spatial differences, not raw mass subtraction alone. Check both additions and removals outside the intended region; reject unexplained geometry changes.
- Loose NURBS bounds can report minima below the actual printed bed plane. Do not decide print placement from one bounding box alone. Cross-check the real faces/sections and production mesh.
- Mesh closure of individual components does not prove a globally united, printable or strong assembly. Inspect sliced junctions, floating regions, duplicate internal perimeters and support access.
- Newer local edits used FreeCAD's bundled Python for native geometry and numpy/Manifold for local STL operations. FreeCAD MCP was not required. Use whichever interface is reliable, while keeping the native model authoritative. Discover current tool availability rather than assuming MCP is connected.
- The scripts' FreeCAD fallback references the installed application bundle on this Mac. The earlier temporary numpy/Manifold runtime is not a portable environment; prepare a suitable interpreter if regenerating scripts. Do not restore hundreds of old dependencies as a prerequisite for the new surface prototype.
- Earlier palm/silhouette controls intentionally pin their source to Git revision `e88dac3` (pre-production-slit). Their generators may retrieve it from Git history. Do not silently regenerate them from the latest shell and erase the control distinction.

## Workflow and owner preferences

- **Do not create ZIP files unless explicitly asked.** Provide individual files or folder links. Existing packaging scripts/old ZIPs are historical conveniences, not standing instructions to run them.
- Use concise progress updates and carry out authorized reversible work without repeated confirmations. Ask when a necessary dimension/interface decision cannot be safely inferred.
- Keep experiments separate and named clearly. Git commits replace numbered full-workspace checkpoint copies. The owner's disk is small; do not repopulate deleted geometry history or create many redundant full assemblies.
- Use relative paths in repository documentation and portable scripts. In chat, provide clickable absolute local file links.
- Do not modify firmware during hardware work. Do not send contractor messages or upload to third parties without explicit authorization.
- Keep the current case as the fallback until the rebuilt region is reviewed. The new prototype should have useful editable construction and a concise description of what to change later.
- No new chat has been created automatically by this handoff; the owner intends to begin a fresh session using this document.

## Recovery and remaining local material

Most old bulky geometry snapshots were removed at the owner's direction. Do not assume old scripts can rebuild the case end-to-end: many intermediate files are gone, and historical scripts contain obsolete absolute paths.

Two small local fallbacks remain in ignored `local-archive/`: `Keyboard-before-MCU-relocation-r172.zip` and `Original-printed-case-MCU-repair.zip`. They are recovery files, not the current baseline. r172 predates the 20 mm keypad/offset MCU baseline; the original-case repair belongs to the older printed case. Preserve them, but do not substitute them for current design inputs.

`local-archive/legacy-workspace/` contains old keyboard references, scripts, configuration, layout sources and notes. This is where `dartyl_mx.ml`, the older root FreeCAD file and former `exports/reference/handoff/src/config/tools` were grouped. Fresh clones do not contain this ignored archive. Extract needed small references deliberately, with provenance, rather than version-controlling the whole archive.

The immediate next step is to inspect and prototype one coherent left thumb–palm–outer-wall region, with the functional geometry locked and the accepted current case left intact.
