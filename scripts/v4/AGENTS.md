# V4 generator rules

Read `docs/v4-handoff.md` from the repository root before implementation.
These rules also govern V4 helpers implemented elsewhere in the repository.

- Build history is append-only. Add a new recipe/stage revision for a change;
  never overwrite an accepted revision or a helper it depends on. Native cuts
  are allowed; mutable upstream dependencies are not.
- Each recipe declares its entire transitive file/code/parameter dependency
  closure. No hidden reads from GUI documents, temporary folders, old outputs,
  production state or a global helper that can change under an accepted recipe.
- Version required native inputs and retain provenance, hashes, units and
  placements. Label imported seeds honestly. Never classify required inputs as
  disposable caches just because a script originally generated them.
- Implement and prove the isolated runner before building the full keyboard.
  It must support cold builds, stage targets, inspection, descendant replay,
  atomic success publication and failure on missing/changed/ambiguous inputs.
- Write only into a new run directory. Do not modify parent artifacts,
  accepted snapshots or production files. Keep diagnostic failures distinct.
- Use named features/shared construction boundaries. Geometric selectors must
  assert an unambiguous match. Do not carry numbered-face maps across revisions.
- Preserve fixed interfaces and validate both halves. Flare cuts begin at actual
  frame undersides; verify full-thickness attachment at every end and return.
  Fix the responsible stage rather than adding repair wedges to a final case.
- Keep the editable source native. Do not silently change tolerances, remove
  detached bodies, use mesh repairs or accept overlapping solids as one body.
- Save/reopen and validate each stage. Acceptance requires an empty-directory
  build of the exact declared revision, full source retention and recorded
  geometry review. Hash checks and cache-based success do not prove rebuilds.
- Cleanup must first check dependencies of active and retained accepted recipes.
  Keep unknown files. Remove generated caches only after verified regeneration;
  preserve accepted source history. Report source-loss conflicts before acting.
- Use portable repository-relative paths in manifests/docs and discover paths
  from script locations. Record the actual CAD/Python/kernel environment.
