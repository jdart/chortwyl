# V4 native source rules

Read `docs/v4-handoff.md` and `scripts/v4/AGENTS.md` from the repository root.
Their append-only revision, dependency retention, validation and cleanup rules
apply here too. Only generated `build/<run-id>` contents may be disposable;
prove regeneration and dependency protection before pruning them. Inputs,
recipes and acceptance records are versioned source history, not caches.
