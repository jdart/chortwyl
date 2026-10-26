# Working on Chortwyl

- Read README.md and docs/design-status.md first.
- The authoritative native CAD source is cad/Keyboard.FCStd. Do not edit old exports/checkpoints as the current model.
- Keep print/stl exports synchronized with accepted geometry changes and record validation limits in docs/design-status.md.
- docs/requirements describes requested work, not completed geometry. Preserve required switch/palm positions, travel and electronics/service clearance.
- Firmware is a separate repository; do not modify it as a side effect of hardware work.
- The remaining local workspace is an ignored historical archive and includes unrelated projects. Do not delete it or add it wholesale to Git.
- Do not claim a clean parametric rebuild, successful slicing or physical fit based only on checksums or closed individual solids.
- Use relative paths in repository documentation and portable scripts.
- Do not create ZIP archives unless explicitly asked; provide individual files or folder links.
- For the controlled outer-shell rebuild, read docs/rebuild-handoff.md and keep regional prototypes separate from the production master until accepted.
