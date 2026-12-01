# Link Edition development

- Start with [the documentation index](docs/README.md) and [the current handoff](docs/claude-handoff.md). Use the existing sleepy branch unless the owner directs otherwise. Check HEAD and the working tree before editing.
- Target original Game Boy Color hardware. Preserve content, progression, existing saves, multiplayer, and validated playtest artifacts. Keep version scope and release fallbacks explicit.
- Treat the owner's explicit instructions and recorded decisions as authoritative. Label AI suggestions as proposals. Obtain owner approval before cutting content, changing approved scope or making significant creative or technical compromises.
- Reuse [existing tools](qa/README.md), assets, and engine paths. Read the relevant sections first and keep changes small and independently reviewable. Commit incremental checkpoints with focused evidence.
- Validate what changed. Record commit, ROM hash, emulator and model, fixture provenance, inputs and relevant ROM/RAM/OAM/scanline/frame limits. Keep observed behavior, source findings, hypotheses, skips and physical validation separate. Report open risks and regressions plainly.
- Keep context and usage bounded. Use a focused reproduction and the smallest relevant tests before expanding coverage. Leave broad suites for justified checkpoints. Update the authoritative document and link supporting evidence instead of duplicating it.
