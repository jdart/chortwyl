# V4 case and cover rebuild handoff

Start with the [current print set](../print/README.md).

| Native FreeCAD file | Contents |
| --- | --- |
| [CasePair.FCStd](../cad/v4/reviews/mcu-external-r003/CasePair.FCStd) | Reviewed paired case assembly |
| [Left case](../cad/v4/build/mcu-external-r003-cold-01/ramp-left/Case.FCStd) | Left case with its battery bay |
| [Right case](../cad/v4/build/mcu-external-r003-cold-01/mcu-right/Case.FCStd) | Right case with rear-entry MCU screw seats |
| [Holder.FCStd](../cad/v4/build/mcu-external-r003-cold-01/mcu-right/Holder.FCStd) | MCU holder with blind pilots |
| [BottomCovers.FCStd](../cad/v4/build/cover-chamfer-r003-cold-01/covers/BottomCovers.FCStd) | Three exterior-only chamfered covers |
| [FitmentCoupons.FCStd](../cad/v4/build/cover-chamfer-kit-r003-cold-01/coupons/FitmentCoupons.FCStd) | Fitment kit in native assembly positions |

`cad/Keyboard.FCStd` remains the original r176 assembly for the baseline
checks in this repository. The V4 files are separate.

Run the paired case rebuild from the repository root with FreeCAD 1.1.

```powershell
scripts/v4/rebuild-standalone-cases.ps1 -RunId <fresh-id>
```

The [case recipe](../cad/v4/recipes/mcu-external-case-r003/recipe.json)
declares the input files and their hashes. For the
[cover](../cad/v4/recipes/cover-chamfer-r003/recipe.json) and
[fitment kit](../cad/v4/recipes/cover-chamfer-kit-r003/recipe.json) recipes,
run the following with the matching FreeCAD Python executable and the
FreeCAD `bin` and `lib` directories on `PYTHONPATH`.

```text
python -X utf8 scripts/v4/runner/r002/run.py --recipe cad/v4/recipes/cover-chamfer-r003/recipe.json --run-id <fresh-cover-id>
python -X utf8 scripts/v4/runner/r002/run.py --recipe cad/v4/recipes/cover-chamfer-kit-r003/recipe.json --run-id <fresh-kit-id>
```

The recipes use retained native surfaces, construction tools and evaluated
inputs. Read the [generator rules](../scripts/v4/AGENTS.md) before editing.
The [design status](design-status.md) records the validation and its limits.
